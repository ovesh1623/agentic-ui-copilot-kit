/**
 * Shared form state types.
 * These mirror what the Python backend sends via STATE_SNAPSHOT / STATE_DELTA.
 * The frontend never hardcodes form schemas — it renders whatever the agent sends.
 */

export type FieldType = "text" | "date" | "select" | "number" | "boolean" | "textarea";

export interface FormField {
  name: string;
  label: string;
  type: FieldType;
  value: string | number | boolean | null;
  options?: string[];       // only for type === "select"
  required: boolean;
  placeholder?: string;
  filled: boolean;
}

export interface FormState {
  formType: string | null;
  formTitle: string;
  formDescription: string;
  fields: FormField[];
  progress: number;         // 0–100
  isComplete: boolean;
}

export const INITIAL_FORM_STATE: FormState = {
  formType: null,
  formTitle: "",
  formDescription: "",
  fields: [],
  progress: 0,
  isComplete: false,
};
