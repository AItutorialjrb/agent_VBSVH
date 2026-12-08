# agent_VBSVH

Code, configuration and provenance for an agent-led feasibility study of VBS-enriched
WH and ZH production with H→γγ, and their VH combination, at the (HL-)LHC.
The analysis was planned and executed by AI coding agents (Codex, Claude Code) on CERN lxplus/HTCondor.

## Layout
- `cards/` – MadGraph5_aMC@NLO process/run/param cards (candidates, production, coupling, theory)
- `scripts/` – generation (MG5, Pythia8+Delphes), HTCondor wrappers, ZH analysis, theory, metrics
- `config/` – run configuration
- `reports/` – ZH pilot reports
- `p2/` – phase 2 (WH and VH combination)
  - `SPEC.md`, `SPEC_G0.md` – pre-registered specification
  - `lib/` – shared analysis/statistics code
  - `runs/single_r*`, `runs/multi_r*` – one directory per agent run, incl. `.claude/` role prompts
  - `combination/` – fits, paper tables, `paper_numbers.json`, figures
  - `metrics/ledger.csv` – event ledger of all agent runs
- `metrics/`, `handoff/`, `AGENTS.md`, `PROJECT_BRIEF.md`, `START_CODEX_PROMPT.md`, `README_codex_launch.md` –
  agent instructions and AI-usage metrics (raw transcripts are not included)

## Versions
- `zh-final-v1.1` – frozen ZH result
- `p2-final-v2` – WH and VH results reported in the paper
- `main` – adds paper figures

## Data
Monte Carlo samples: https://huggingface.co/datasets/Ruobingjiang/agent_VBSVH-samples
(private until publication).

## Paths
Scripts and logs keep the original absolute paths under `/eos/home-r/rjiang/vbs_zh_codex_starter`
as provenance; replace this base path with your own when rerunning.

## License
MIT (see `LICENSE`).
