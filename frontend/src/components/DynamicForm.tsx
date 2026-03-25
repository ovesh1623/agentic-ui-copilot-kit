/**
 * DynamicForm — renders ANY form the agent defines.
 * No form-specific code here: it maps over state.fields and renders the
 * appropriate input for each field type. Changing the agent to output a
 * "food order" schema will render a food order form with zero frontend changes.
 */

import { FormField, FormState } from "../types/forms";

interface Props {
  state: FormState;
  setState: (s: FormState) => void;
}

export function DynamicForm({ state, setState }: Props) {
  if (!state.formType) {
    return (
      <div className="empty-state">
        <div className="empty-icon">📋</div>
        <h2>No form loaded yet</h2>
        <p>
          Tell the assistant what you need — for example:<br />
          <em>"I want to apply for a new passport"</em>
        </p>
      </div>
    );
  }

  const handleChange = (fieldName: string, value: string | boolean | number | null) => {
    const updatedFields = state.fields.map((f) =>
      f.name === fieldName ? { ...f, value, filled: value !== null && value !== "" } : f
    );
    const required = updatedFields.filter((f) => f.required);
    const filledRequired = required.filter((f) => f.filled).length;
    const progress = required.length > 0 ? Math.round((filledRequired / required.length) * 100) : 0;
    setState({
      ...state,
      fields: updatedFields,
      progress,
      isComplete: required.every((f) => f.filled),
    });
  };

  return (
    <div className="dynamic-form">
      <div className="form-header">
        <h2>{state.formTitle}</h2>
        <p className="form-description">{state.formDescription}</p>
        <div className="progress-bar-container">
          <div className="progress-bar-track">
            <div
              className="progress-bar-fill"
              style={{ width: `${state.progress}%` }}
            />
          </div>
          <span className="progress-label">{state.progress}% complete</span>
        </div>
        {state.isComplete && (
          <div className="complete-badge">✓ Form complete!</div>
        )}
      </div>

      <div className="form-fields">
        {state.fields.map((field) => (
          <FieldRenderer key={field.name} field={field} onChange={handleChange} />
        ))}
      </div>
    </div>
  );
}

// ── Individual field renderer ─────────────────────────────────────────────────

interface FieldProps {
  field: FormField;
  onChange: (name: string, value: string | boolean | number | null) => void;
}

function FieldRenderer({ field, onChange }: FieldProps) {
  const baseClass = `form-field ${field.filled ? "filled" : ""}`;

  return (
    <div className={baseClass}>
      <label htmlFor={field.name}>
        {field.label}
        {field.required && <span className="required-star"> *</span>}
        {field.filled && <span className="filled-indicator"> ✓</span>}
      </label>

      {field.type === "textarea" && (
        <textarea
          id={field.name}
          value={(field.value as string) ?? ""}
          placeholder={field.placeholder}
          rows={3}
          onChange={(e) => onChange(field.name, e.target.value)}
        />
      )}

      {field.type === "select" && (
        <select
          id={field.name}
          value={(field.value as string) ?? ""}
          onChange={(e) => onChange(field.name, e.target.value)}
        >
          <option value="">Select…</option>
          {field.options?.map((opt) => (
            <option key={opt} value={opt}>
              {opt}
            </option>
          ))}
        </select>
      )}

      {field.type === "boolean" && (
        <label className="checkbox-label">
          <input
            type="checkbox"
            id={field.name}
            checked={(field.value as boolean) ?? false}
            onChange={(e) => onChange(field.name, e.target.checked)}
          />
          <span className="checkbox-text">{field.placeholder ?? field.label}</span>
        </label>
      )}

      {(field.type === "text" || field.type === "date" || field.type === "number") && (
        <input
          id={field.name}
          type={field.type}
          value={(field.value as string) ?? ""}
          placeholder={field.placeholder}
          onChange={(e) =>
            onChange(
              field.name,
              field.type === "number" ? Number(e.target.value) : e.target.value
            )
          }
        />
      )}
    </div>
  );
}
