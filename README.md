# Agent Duet

[简体中文](README.zh-CN.md) · [MIT](LICENSE)

Ask another coding agent to review a change, compare approaches, or draft a patch without leaving your chat. The host sends the brief, brings back the reply and can follow up in the same peer session.

> “Ask Gemini to find a failing input for this change. Verify it yourself before editing.”

## Quick start

Use macOS or Linux, Python 3.9+, and a host that can load Agent Skills and run local commands. Sign in to the CLI you want to **call** — [Codex](https://developers.openai.com/codex/cli/) or [Antigravity](https://antigravity.google/docs/getting-started/). Install both for two-way use. Calls use the peer's own account and quota.

With Node.js and Git installed, run once or ask your agent to run this in a terminal. Back up any customized skill of the same name first.

```sh
npx -y skills@1.12.2 add Rushiing/agent-duet -g -s agent-duet -a codex antigravity -y
```

For Claude Code or Cursor, replace `-a codex antigravity` with `-a claude-code` or `-a cursor`. Other [Skills CLI](https://github.com/vercel-labs/skills) hosts can use their own agent ID. These are **hosts**. The two callable peers are Codex and Antigravity. Without Node, copy [skills/agent-duet](skills/agent-duet) intact into your host's skills directory.

Open a new chat in a trusted project. Try “Use agent-duet to ask Codex for a review. Report the most important finding and verify it.” If needed, approve the host's local command prompt. There is no background daemon.

## Working together

| Ask in your chat | Mode | Peer returns |
| --- | --- | --- |
| Compare these two caching strategies with Gemini | discuss | Tradeoffs and a recommendation |
| Have Codex draft the parser while you write the tests | split | A deliverable or unified diff |
| Continue with the same peer and adapt the patch for empty input | handoff | A follow-up using the prior session |
| Ask Gemini to check the diff for regressions | review | Reproduction steps and evidence |

The host integrates and tests changes. The peer gets a focused brief and access to the working directory. Existing desktop chats are not synchronized.

## Troubleshooting and direct use

Run from the project root. For the global installation above, the shared skill lives under `~/.agents/skills`.

```sh
D="$HOME/.agents/skills/agent-duet/scripts/duet.py"
python3 "$D" doctor
echo 'Compare merge sort and quicksort for this workload.' | python3 "$D" agy discuss
echo 'Check the parser for empty inputs.' | python3 "$D" codex review
```

- `doctor` checks executables locally without calling a model. A missing peer appears as `null`. Check login separately. For GUI hosts with a limited PATH, set `AGENT_DUET_CODEX` or `AGENT_DUET_AGY` to an absolute CLI path outside your project in the host environment.
- The peer CLI chooses its default model. Pass `--model ID` to request one. See `agy models` for available IDs. The legacy `neon` alias requests `gemini-4-neon-high`.
- Each turn returns JSON with `peer`, `answer` and `continuation`. Append `--continue-with TOKEN` using the same working directory and peer name. Repeat an explicit model selection. Never use a different task's token.
- Update with `npx -y skills@1.12.2 update agent-duet -g -y`. Remove with `npx -y skills@1.12.2 remove agent-duet -g -y`. Removal does not erase provider histories or local session mappings.

## Trust and privacy

A peer call can send project content to another provider. The CLI inherits the environment and its own configured tools. Use approved accounts and trusted workspaces. For limited sharing, prepare a clean directory with only approved material and a restricted environment. Codex runs with read-only sandbox settings. Antigravity uses `--sandbox` and a read-only instruction. These settings do not guarantee isolation of all tools. Review patches and commands before applying them.

The bridge stores peer session IDs under `~/.local/state/agent-duet/` by directory and peer. CLI histories and provider retention are separate. The recursion guard is cooperative. On macOS, agy can inherit a loopback HTTPS proxy from system settings if no HTTPS proxy environment variable is set.

## Development

Run `python3 -m unittest discover -s tests -v`. Offline tests use fake CLIs and no credentials. Live smoke tests on macOS used Codex CLI 0.179.0 and agy 1.6.1. Host installation checks do not cover every desktop UI. Native Windows is untested. The runtime requires only the Python standard library.

Inspired by [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast).
