/**
 * App — root component.
 *
 * CopilotKit architecture:
 * - <CopilotKit> provider connects to the Express proxy server (port 3001)
 *   which forwards to the Python AG-UI agent (port 8000).
 * - useCoAgent syncs FormState bidirectionally between this component and the agent.
 *   When the agent emits STATE_SNAPSHOT / STATE_DELTA, `state` updates here → form re-renders.
 *   When the user edits a field, `setState` sends the update back to the agent on the next turn.
 * - The form schema (fields, labels, types) comes entirely from the agent — nothing is
 *   hardcoded in the frontend.
 */

import { CopilotKit } from "@copilotkit/react-core";
import { useCoAgent } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";

import { ChatPanel } from "./components/ChatPanel";
import { DynamicForm } from "./components/DynamicForm";
import { INITIAL_FORM_STATE, FormState } from "./types/forms";
import "./App.css";

const RUNTIME_URL = import.meta.env.VITE_RUNTIME_URL ?? "http://localhost:3001/api/copilotkit";

function FormApp() {
  const { state, setState } = useCoAgent<FormState>({
    name: "form_agent",
    initialState: INITIAL_FORM_STATE,
  });

  return (
    <div className="app-layout">
      {/* Left panel — dynamic form driven by agent state */}
      <div className="form-panel">
        <DynamicForm state={state} setState={setState} />
      </div>

      {/* Right panel — CopilotKit chat UI */}
      <ChatPanel />
    </div>
  );
}

export default function App() {
  return (
    <CopilotKit runtimeUrl={RUNTIME_URL} agent="form_agent">
      <FormApp />
    </CopilotKit>
  );
}
