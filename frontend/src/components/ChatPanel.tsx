/**
 * ChatPanel — wraps CopilotKit's pre-built CopilotChat component.
 * The chat streams responses from the AG-UI agent and drives form state updates
 * via useCoAgent (state synced automatically through STATE_SNAPSHOT / STATE_DELTA events).
 */

import { CopilotChat } from "@copilotkit/react-ui";

export function ChatPanel() {
  return (
    <div className="chat-panel">
      <CopilotChat
        className="copilot-chat"
        labels={{
          title: "Form Assistant",
          initial:
            "Hi! I can help you fill out forms. Try saying something like:\n\n• \"I want to apply for a passport\"\n• \"I need a visa application\"\n• \"Help me renew my driving licence\"",
        }}
      />
    </div>
  );
}
