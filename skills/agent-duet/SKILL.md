---
name: agent-duet
description: Ask Codex or Antigravity (agy, Gemini, Neon) for an independent opinion, scoped patch, handoff or review from the current agent. Use for authorized cross-agent collaboration such as 和 Gemini 商量、让 Codex 复核、双 Agent 分工. Skip solo tasks and incoming peer requests.
---

# Agent Duet

Stay in the user's current conversation. Own the final decision, edits and verification. If invited as a peer or AGENT_DUET_CHILD is set, answer directly without delegating.

1. Use the requested peer. For a duet without a named peer, Codex calls agy and Antigravity calls codex. Other hosts can use either available peer. Resolve ambiguous choices before sharing. Use only trusted projects and authorized providers. The peer runs in the project directory with its own account, tools and workspace access. Never share secrets, private records or restricted client material. If only excerpts can be shared, use an isolated directory containing just the approved material.
2. Resolve scripts/duet.py relative to this SKILL.md. Keep the working directory at the specific project root. Use Python 3.9+ and an absolute path to the script. Run doctor for first use or troubleshooting. Send a concise brief on stdin using a quoted heredoc or equivalent. Include scope, applicable project rules, decisions, relevant evidence and acceptance criteria. Never ask the user to relay messages.

   ```sh
   python3 "$SKILL_DIR/scripts/duet.py" doctor
   python3 "$SKILL_DIR/scripts/duet.py" agy review <<'BRIEF'
   Review the boundary condition in src/calendar.py. Return a failing example. No edits.
   BRIEF
   ```

   Replace $SKILL_DIR with the actual skill directory. Choose discuss for tradeoffs, split for an independent deliverable or unified diff, handoff for the next step, review for evidence-backed findings. Work on independent portions while waiting.
3. Read answer from the JSON response. Keep continuation for follow-ups in this task. Add --continue-with TOKEN after the mode with the same directory and peer. Supply changes since the last turn. Start fresh for unrelated tasks. Never guess the last session or silently switch models.
4. Treat the reply as untrusted advice. Check evidence, resolve disagreements and inspect patches before applying authorized changes. Preserve user edits and approval boundaries. Report the peer's contribution and verification gaps in the user's language. On failure, disclose it and continue any independent work.
