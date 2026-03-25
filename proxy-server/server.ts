/**
 * CopilotKit Runtime Proxy Server
 *
 * Bridges the Vite/React frontend to the Python AG-UI agent.
 * CopilotKit's runtime enriches each request with frontend-registered tools
 * (useCopilotAction) and readable context (useCopilotReadable) before
 * forwarding it to the Python backend via HttpAgent.
 *
 * Port: 3001
 */

import express, { Request, Response } from "express";
import cors from "cors";
import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNodeHttpEndpoint,
} from "@copilotkit/runtime";
import { HttpAgent } from "@ag-ui/client";

const PORT = Number(process.env.PORT ?? 3001);
const AGENT_URL = process.env.AGENT_URL ?? "http://localhost:8000/";

const runtime = new CopilotRuntime({
  agents: {
    // "form_agent" must match the `agent` prop on <CopilotKit> in the frontend
    form_agent: new HttpAgent({ url: AGENT_URL }),
  },
});

const app = express();

app.use(
  cors({
    origin: process.env.FRONTEND_URL ?? "http://localhost:5173",
    methods: ["GET", "POST", "OPTIONS"],
    allowedHeaders: ["Content-Type", "Authorization"],
  })
);

// Health check
app.get("/health", (_req, res) => {
  res.json({ status: "ok", agentUrl: AGENT_URL });
});

// Main CopilotKit endpoint — proxied to the Python AG-UI agent
app.all("/api/copilotkit", async (req: Request, res: Response) => {
  const handler = copilotRuntimeNodeHttpEndpoint({
    endpoint: "/api/copilotkit",
    runtime,
    serviceAdapter: new ExperimentalEmptyAdapter(),
  });
  return handler(req, res);
});

app.listen(PORT, () => {
  console.log(`CopilotKit proxy running on http://localhost:${PORT}`);
  console.log(`Forwarding agent requests to ${AGENT_URL}`);
});
