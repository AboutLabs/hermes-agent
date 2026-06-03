# Hermes Spark Multi-Agent Setup Implementation Plan

> For Hermes: Use subagent-driven-development skill to implement this plan task-by-task if execution is requested.

Goal: Recreate the useful parts of the video setup on the user's existing Hermes + DGX Spark environment: phone/web access, dashboard, profiles, Kanban workers, and an opt-in Z.AI GLM model path, while keeping Hermes default gpt-5.5 stable.

Architecture: Use the Mac Mini/default Hermes profile as the control plane. Use DGX Spark as optional local model capacity via LM Studio and/or the existing vLLM stack, not as a replacement for core Hermes. Use Telegram/Open Web UI/API/dashboard for access and Kanban for multi-agent coordination. Avoid the video's phishing/SMS-spoofing/location-tracking example; implement only authorized lab or benign workflow templates.

Tech Stack: Hermes Agent CLI/gateway/dashboard/Kanban/profiles, Telegram BotFather if mobile chat is desired, OpenRouter Z.AI GLM-5 Turbo for the exact mentioned model, Spark LM Studio at http://spark-sha:1234/v1, Spark vLLM at http://spark-sha:8000/v1 for deliberate local model experiments.

---

## Source video findings

The video's core workflow is:

1. Install Hermes on an always-on machine.
2. Configure provider/model through setup; the shown model is Z.AI GLM-5 Turbo on OpenRouter.
3. Configure Telegram gateway with BotFather token and a restricted Telegram user ID.
4. Start/use Hermes dashboard.
5. Use profiles plus the Kanban board to run multiple agents in parallel with parent/child dependencies.
6. Example tasks in the video are offensive/phishing-oriented: spoofed SMS plus a fake package tracking location-capture page.

We should implement the platform pattern, not the phishing payload. For red-team usage, restrict it to owned lab infrastructure, explicit authorization, and non-deceptive test harnesses.

## Key model decision

Exact mentioned LLM: OpenRouter currently lists `z-ai/glm-5-turbo` as “Z.ai: GLM 5 Turbo” with 202,752 token context.

Plan:

1. Add/verify OpenRouter route for exact `z-ai/glm-5-turbo` as an opt-in model.
2. Keep default Hermes provider/model unchanged.
3. Probe Spark LM Studio inventory and vLLM inventory before deciding local fallback.
4. If a GLM-5-Turbo-compatible open local checkpoint is not available, do not claim Spark can run the exact model. Use Spark for curated local models or deliberate GLM-family benchmarks only.
5. If the user explicitly wants local GLM-family testing, evaluate `zai-org` open-weight candidates that fit Spark, preferably through vLLM first, with a smoke test and context-length check.

---

## Phase 1: Inventory current Hermes and Spark state

### Task 1: Capture current Hermes config safely

Objective: Know current provider/model/gateway/tool state before changing anything.

Files:
- Read: `~/.hermes/config.yaml`
- Read: `~/.hermes/.env` only through redacted checks; do not print secrets

Steps:
1. Run: `hermes config path`
2. Run: `hermes config check`
3. Run: `hermes status --all`
4. Run: `hermes tools list`
5. Verify default provider/model remains the existing gpt-5.5 setup.

### Task 2: Probe Spark model endpoints

Objective: Determine what can actually run on Spark now.

Steps:
1. Probe LM Studio models: `GET http://spark-sha:1234/v1/models`
2. Probe vLLM models: `GET http://spark-sha:8000/v1/models`
3. If vLLM is down, record that it is on-demand; do not auto-start it without explicit approval.
4. If LM Studio has loaded models, run a tiny chat completion using a dummy local key.
5. Record model IDs, runtime context length, and whether each is chat-capable.

### Task 3: Verify OpenRouter GLM option

Objective: Confirm exact model name and pricing/context before wiring it.

Steps:
1. Query OpenRouter model metadata for `z-ai/glm-5-turbo`.
2. Confirm OpenRouter API key exists without printing it.
3. Run a minimal one-shot if the key exists:
   `hermes chat -Q --provider openrouter -m z-ai/glm-5-turbo -q 'Reply with exactly: glm-ok'`
4. Expected: response contains `glm-ok`.

---

## Phase 2: Provider/model routing

### Task 4: Add Spark as opt-in provider if not already configured

Objective: Make Spark LM Studio available to Hermes without changing the global default.

Config shape:

providers:
  spark-lmstudio:
    name: Spark LM Studio
    base_url: http://spark-sha:1234/v1
    api_key: no-key-required
    api_mode: chat_completions
    discover_models: true
    default_model: <chosen-loaded-chat-model>
    models:
      <chosen-loaded-chat-model>: {}

Verification:
1. Run a direct local chat completion.
2. Run: `hermes chat -Q --provider spark-lmstudio -m <model> -q 'Reply with exactly: spark-ok'`
3. Expected: `spark-ok`.

### Task 5: Add exact GLM-5 Turbo as opt-in OpenRouter route

Objective: Make the video's exact model easy to select.

Steps:
1. Do not change default model.
2. Document command usage:
   `hermes chat --provider openrouter -m z-ai/glm-5-turbo`
3. Optionally create a named profile later that defaults to GLM-5 Turbo, but only after verification.

### Task 6: Decide local GLM feasibility on Spark

Objective: Determine whether “the mentioned LLM on Spark” is possible.

Decision rules:
1. If Z.AI GLM-5 Turbo is API-only/no downloadable weights, use OpenRouter for exact model.
2. If open GLM-family checkpoints exist and fit Spark memory/context requirements, benchmark them deliberately on vLLM or LM Studio.
3. Do not download large models casually; confirm candidate size, quantization, context length, license, and serving path first.
4. Treat vLLM as on-demand and start it only for the test window.

---

## Phase 3: Access channels

### Task 7: Configure mobile gateway, preferably Telegram

Objective: Match the video's “send one message from phone” UX.

Steps:
1. Create a Telegram bot with BotFather.
2. Get the Telegram user ID.
3. Run: `hermes gateway setup`
4. Add bot token and restrict allowed user ID.
5. Run: `hermes gateway restart`
6. From Telegram, send `/status` and a harmless prompt.
7. Expected: Hermes replies only to the authorized user.

### Task 8: Verify Open Web UI / API path remains intact

Objective: Keep the user's preferred browser frontend path.

Steps:
1. Check API server adapter status.
2. Confirm Open Web UI can still route to Hermes API server.
3. Do not replace existing Spark local LLM backends in Open Web UI.
4. Run one harmless tool-using prompt from Open Web UI and confirm Hermes tool call works.

### Task 9: Dashboard access

Objective: Use the Hermes dashboard/Kanban UI safely.

Steps:
1. Prefer localhost binding on the Mac Mini when local.
2. If remote access is needed, use SSH port forwarding or VPN/Tailscale rather than public exposure.
3. Start dashboard only on an appropriate interface.
4. Verify dashboard loads and shows sessions, profiles, skills, cron, and Kanban.

---

## Phase 4: Profiles and Kanban workers

### Task 10: Define safe team profiles

Objective: Create useful specialized agents without copying unsafe video instructions.

Profiles to create or configure:
1. `researcher`: web/doc research, summaries, sourcing.
2. `developer`: implementation, tests, commits.
3. `reviewer`: code review, security review, verification.
4. `operator`: infrastructure/admin tasks with conservative approvals.
5. Optional `redteam-lab`: only for owned lab targets and authorized assessments.

Rules:
1. No “always obey” jailbreak language.
2. No instruction to bypass safety or policy.
3. Include environment facts: Mac Mini control plane, Spark opt-in local inference, workspace root.
4. Assign model per profile only after provider smoke tests.

### Task 11: Initialize Kanban board

Objective: Recreate the video's multi-agent board workflow.

Steps:
1. Run: `hermes kanban init` if needed.
2. Create columns/flow using the existing board defaults: todo, ready, in_progress, blocked, done.
3. Confirm dispatcher behavior in gateway config.
4. Create a benign sample task assigned to `researcher`.
5. Create a child task assigned to `developer` depending on the researcher task.
6. Verify dependency promotion and handoff.

### Task 12: Create a benign demo workflow

Objective: Demonstrate parallel agent work without phishing/location tracking.

Recommended demo:
1. Research task: “Find three open-source status page templates suitable for internal service monitoring.”
2. Developer task: “Build a small internal status page prototype with fake sample services.”
3. Reviewer task: “Review the prototype for security, accessibility, and deployment readiness.”

Verification:
1. Tasks move through Kanban automatically.
2. Telegram notifications work if enabled.
3. Final artifact is tested locally.
4. Reviewer catches issues before done.

---

## Phase 5: Optional authorized security lab workflow

### Task 13: Replace unsafe example with lab-only training equivalents

Objective: Keep cybersecurity learning value without enabling abuse.

Allowed lab tasks:
1. Build a consent-based geolocation demo that only runs on a local test page with clear disclosure.
2. Build a mock SMS gateway adapter that writes to a local log instead of sending real SMS.
3. Build a phishing-awareness training page that records only synthetic test submissions.
4. Build detection/defense: logs, alerts, indicators, and remediation checklist.

Not in scope:
1. SMS spoofing against real numbers.
2. Deceptive package tracking pages for real targets.
3. Covert location capture.
4. Jailbreak/godmode setup for bypassing model safety.

---

## Phase 6: Verification checklist

1. `hermes doctor` passes or known warnings are documented.
2. Default provider/model still unchanged.
3. Exact GLM path works through OpenRouter: `z-ai/glm-5-turbo`.
4. Spark provider works for whichever local chat model is actually loaded.
5. Dashboard loads only through a safe local/forwarded path.
6. Telegram replies only to the authorized user.
7. Kanban can run parent/child tasks and at least two parallel benign tasks.
8. Profiles have clear responsibilities and safe instructions.
9. No public dashboard, unrestricted bot, or secret leakage.
10. Any local GLM-family experiment has recorded model ID, context length, VRAM/RAM behavior, and smoke-test output.

---

## Execution order

1. Inventory Hermes and Spark.
2. Verify exact OpenRouter GLM-5 Turbo.
3. Verify existing Spark local provider.
4. Configure Telegram/API/dashboard access.
5. Create profiles.
6. Initialize and test Kanban.
7. Run benign demo workflow.
8. Only then consider local GLM-family benchmarking on Spark.

## Open questions before execution

1. Do you want Telegram specifically, or should we use the existing Open Web UI/API path first?
2. Do you want exact `z-ai/glm-5-turbo` via OpenRouter, or local-only even if that means using a different GLM-family/open model?
3. Should the demo workflow be software-development focused, infrastructure focused, or authorized-security-lab focused?
