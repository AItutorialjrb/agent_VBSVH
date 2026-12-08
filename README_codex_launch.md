# Launch instructions

1. Copy this project directory to your user-owned area on lxplus, ideally AFS for small code/docs and EOS for MC output. Do not run large MC on a login node.
2. In the project folder: `bash scripts/lxplus_preflight.sh | tee reports/00_preflight_output.txt`.
3. Install Codex CLI **only if not already installed**, using the official installer (check site policy and architecture), then use `codex login --device-auth` if browser OAuth callback is unavailable.
4. Start `codex` and check `/status`. Record and lock model/reasoning setting; resume this **same** session later with `codex resume` (select matching conversation).
5. Paste text from `START_CODEX_PROMPT.md` in the same session.
6. Continue only after reports/00_environment.md, reports/01_signal_process.md and reports/02_background_overlap.md are reviewed. The agent must not generate unsupported results.

Credential files (`~/.codex/auth.json`) and API keys are secrets: never copy into project files or CERN shared storage.
