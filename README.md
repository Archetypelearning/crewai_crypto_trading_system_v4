# CrewAI Crypto Trading System v4

Advanced research and monitoring workflow with:

- setup/environment agent
- research, technical screening, trade planning, risk, and execution stages
- Binance **toggle** with graceful skip when disabled or keys are missing
- Streamlit dashboard with:
  - colored agent statuses
  - agent-to-agent flow
  - per-agent completion summaries
  - execution decisions
  - likely price-range visualization for each suggested trade
- mock-first mode for easy local runs

## Quick start

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
Copy-Item .env.example .env
streamlit run ui_app.py
```

The default `.env.example` uses `LLM_MODE=mock`, so it runs without OpenAI or Ollama.

## CLI

```powershell
python main.py prepare
python main.py daily
```

## Binance behavior

- `BINANCE_ENABLED=false` → exchange step is skipped.
- `BINANCE_ENABLED=true` but keys missing → exchange step is skipped with a warning.
- `BINANCE_ENABLED=true` and keys present → the gateway becomes active.

By default this starter keeps trading in `paper` mode.

## Notes

This is a research/monitoring scaffold, not production trading software.
