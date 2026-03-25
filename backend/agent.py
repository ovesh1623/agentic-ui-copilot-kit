"""
Core AG-UI agent logic.

Flow per request:
1. Emit RUN_STARTED
2. Detect or reuse form type from state
3. If new form type detected → emit STATE_SNAPSHOT with schema
4. Stream conversational LLM reply as TEXT_MESSAGE_CHUNK events
5. Run a second structured LLM call to extract filled field values as JSON
6. Emit STATE_DELTA to update only newly filled fields + progress
7. Emit RUN_FINISHED
"""

import json
import os
import uuid
from typing import AsyncGenerator

from ag_ui.core import (
    EventType,
    RunFinishedEvent,
    RunStartedEvent,
    StateDeltaEvent,
    StateSnapshotEvent,
    TextMessageChunkEvent,
    RunAgentInput,
)
from ag_ui.encoder import EventEncoder
from openai import AsyncOpenAI

from form_schemas import DUMMY_DATA, FORM_METADATA, FORM_SCHEMAS

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

client = AsyncOpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY", ""),
)

# ── Form type detection ────────────────────────────────────────────────────────

DETECT_SYSTEM = """You are a form-type detector. Given a user message, identify if it describes
a need to fill out one of these forms:
- "passport" → passport application
- "visa" → visa application
- "driving_license" → driving licence application
- null → none of the above or unclear

Reply with ONLY valid JSON in this exact shape: {"formType": "<type or null>"}
Do not include any other text."""


async def detect_form_type(user_message: str) -> str | None:
    response = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": DETECT_SYSTEM},
            {"role": "user", "content": user_message},
        ],
        temperature=0,
        max_tokens=30,
    )
    raw = response.choices[0].message.content or ""
    try:
        # Strip markdown code fences if any
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned).get("formType")
    except Exception:
        return None


# ── Conversational reply ───────────────────────────────────────────────────────

def build_chat_system(state: dict) -> str:
    form_type = state.get("formType")
    fields = state.get("fields", [])

    if not form_type:
        return (
            "You are a friendly form-filling assistant. "
            "Ask the user what type of form they need help with. "
            "Supported forms: passport application, visa application, driving licence application. "
            "Keep your reply short and welcoming."
        )

    unfilled = [f for f in fields if not f.get("filled")]
    filled_names = [f["label"] for f in fields if f.get("filled")]
    unfilled_names = [f["label"] for f in unfilled]

    return f"""You are a friendly form-filling assistant helping the user complete a {state.get("formTitle", form_type)}.

Already collected: {", ".join(filled_names) if filled_names else "nothing yet"}.
Still needed: {", ".join(unfilled_names) if unfilled_names else "all fields are filled!"}.

Rules:
- Ask for the NEXT unfilled required field naturally and conversationally (one or two fields at a time).
- When the user provides information, confirm it warmly.
- If all fields are filled, congratulate the user and summarise the form.
- Keep replies concise — 1-3 sentences.
- Never list all fields at once; guide step by step."""


# ── Field value extraction ─────────────────────────────────────────────────────

EXTRACT_SYSTEM = """You are a precise data extractor. Given a conversation and a list of form fields,
extract any values the user has provided in their latest message.

Return ONLY valid JSON as a flat object where keys are field `name` values and values are the extracted data.
Only include fields where you found a clear value. Use null for date fields if date is ambiguous.
For boolean fields return true or false. For date fields return ISO format YYYY-MM-DD.
Example: {"firstName": "Sarah", "dateOfBirth": "1988-04-12"}
Do not include any other text or markdown."""


async def extract_field_values(
    messages: list[dict], fields: list[dict]
) -> dict:
    fields_summary = json.dumps(
        [{"name": f["name"], "label": f["label"], "type": f["type"]} for f in fields],
        indent=2,
    )
    prompt = (
        f"Form fields to extract:\n{fields_summary}\n\n"
        "Extract any values the user provided in their latest message. "
        "Return only JSON with field name → value pairs."
    )
    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages + [{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=300,
    )
    raw = response.choices[0].message.content or "{}"
    try:
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except Exception:
        return {}


# ── State delta builder ────────────────────────────────────────────────────────

def build_patches(fields: list[dict], extracted: dict) -> tuple[list[dict], list[dict]]:
    """
    Returns (patches, updated_fields).
    patches: RFC 6902 JSON Patch operations for STATE_DELTA.
    updated_fields: The fields list with values applied (used to compute progress).
    """
    patches: list[dict] = []
    updated = [f.copy() for f in fields]

    for i, field in enumerate(updated):
        name = field["name"]
        if name in extracted and extracted[name] is not None:
            new_value = extracted[name]
            patches.append({"op": "replace", "path": f"/fields/{i}/value", "value": new_value})
            patches.append({"op": "replace", "path": f"/fields/{i}/filled", "value": True})
            field["value"] = new_value
            field["filled"] = True

    # Recalculate progress
    required_fields = [f for f in updated if f.get("required")]
    if required_fields:
        filled_required = sum(1 for f in required_fields if f.get("filled"))
        progress = round(filled_required / len(required_fields) * 100)
    else:
        progress = 0

    patches.append({"op": "replace", "path": "/progress", "value": progress})

    all_required_filled = all(f.get("filled") for f in updated if f.get("required"))
    patches.append({"op": "replace", "path": "/isComplete", "value": all_required_filled})

    return patches, updated


# ── Dummy fill ────────────────────────────────────────────────────────────────

def is_dummy_fill_request(message: str) -> bool:
    keywords = ["dummy", "sample", "fake", "test data", "fill it", "auto fill", "autofill", "demo"]
    return any(k in message.lower() for k in keywords)


def build_dummy_snapshot(form_type: str, current_state: dict) -> dict:
    dummy = DUMMY_DATA.get(form_type, {})
    fields = [f.copy() for f in current_state.get("fields", FORM_SCHEMAS.get(form_type, []))]
    for field in fields:
        name = field["name"]
        if name in dummy:
            field["value"] = dummy[name]
            field["filled"] = True

    required = [f for f in fields if f.get("required")]
    progress = round(sum(1 for f in required if f.get("filled")) / max(len(required), 1) * 100)

    return {
        **current_state,
        "fields": fields,
        "progress": progress,
        "isComplete": all(f.get("filled") for f in fields if f.get("required")),
    }


# ── Main agent entry point ────────────────────────────────────────────────────

async def run_agent(
    input_data: RunAgentInput, encoder: EventEncoder
) -> AsyncGenerator[str, None]:

    thread_id = input_data.thread_id
    run_id = input_data.run_id
    state: dict = input_data.state or {}

    yield encoder.encode(
        RunStartedEvent(type=EventType.RUN_STARTED, thread_id=thread_id, run_id=run_id)
    )

    # Build conversation history for the LLM
    messages: list[dict] = []
    for msg in input_data.messages:
        role = getattr(msg, "role", None)
        content = getattr(msg, "content", None)
        if role and content:
            messages.append({"role": role, "content": content})

    last_user_message = next(
        (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
    )

    # ── Detect form type if not yet set ──────────────────────────────────────
    form_type: str | None = state.get("formType")

    if not form_type:
        form_type = await detect_form_type(last_user_message)

        if form_type and form_type in FORM_SCHEMAS:
            meta = FORM_METADATA[form_type]
            snapshot = {
                "formType": form_type,
                "formTitle": meta["formTitle"],
                "formDescription": meta["formDescription"],
                "fields": [f.copy() for f in FORM_SCHEMAS[form_type]],
                "progress": 0,
                "isComplete": False,
            }
            yield encoder.encode(
                StateSnapshotEvent(type=EventType.STATE_SNAPSHOT, snapshot=snapshot)
            )
            state = snapshot  # update local state

    # ── Handle dummy fill shortcut ────────────────────────────────────────────
    if form_type and is_dummy_fill_request(last_user_message):
        dummy_snapshot = build_dummy_snapshot(form_type, state)
        yield encoder.encode(
            StateSnapshotEvent(type=EventType.STATE_SNAPSHOT, snapshot=dummy_snapshot)
        )
        # Stream a short confirmation
        msg_id = str(uuid.uuid4())
        confirmation = "Done! I've filled the form with sample data. Feel free to edit any field."
        yield encoder.encode(
            TextMessageChunkEvent(
                type=EventType.TEXT_MESSAGE_CHUNK, message_id=msg_id, delta=confirmation
            )
        )
        yield encoder.encode(
            RunFinishedEvent(type=EventType.RUN_FINISHED, thread_id=thread_id, run_id=run_id)
        )
        return

    # ── Stream conversational reply ───────────────────────────────────────────
    system_prompt = build_chat_system(state)
    chat_messages = [{"role": "system", "content": system_prompt}] + messages

    msg_id = str(uuid.uuid4())
    full_reply = ""

    try:
        stream = await client.chat.completions.create(
            model=MODEL,
            messages=chat_messages,
            stream=True,
            max_tokens=400,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                full_reply += delta
                yield encoder.encode(
                    TextMessageChunkEvent(
                        type=EventType.TEXT_MESSAGE_CHUNK, message_id=msg_id, delta=delta
                    )
                )
    except Exception as e:
        error_msg = f"Sorry, I encountered an error: {str(e)}"
        yield encoder.encode(
            TextMessageChunkEvent(
                type=EventType.TEXT_MESSAGE_CHUNK, message_id=msg_id, delta=error_msg
            )
        )
        yield encoder.encode(
            RunFinishedEvent(type=EventType.RUN_FINISHED, thread_id=thread_id, run_id=run_id)
        )
        return

    # ── Extract field values and emit STATE_DELTA ─────────────────────────────
    fields = state.get("fields", [])
    if fields and last_user_message:
        extract_messages = chat_messages + [{"role": "assistant", "content": full_reply}]
        extracted = await extract_field_values(extract_messages, fields)

        if extracted:
            patches, _ = build_patches(fields, extracted)
            if patches:
                yield encoder.encode(
                    StateDeltaEvent(type=EventType.STATE_DELTA, delta=patches)
                )

    yield encoder.encode(
        RunFinishedEvent(type=EventType.RUN_FINISHED, thread_id=thread_id, run_id=run_id)
    )
