# Working Capital Control Tower — Tesco

An interactive Streamlit dashboard for monitoring and simulating working capital (inventory, DIO/DPO, cash release) with an optional AI assistant powered by Claude.

## What's in this repo

| File | Purpose |
|---|---|
| `app.py` | The main Streamlit application |
| `requirements.txt` | Python packages Streamlit Cloud installs before running the app |
| `.streamlit/secrets.toml` | **Not committed** — you add your Anthropic API key here only inside Streamlit Cloud's settings (see below) |
| `.gitignore` | Tells Git to ignore junk/local files so they never get uploaded |

## Optional: AI Assistant tab

The dashboard has a conversational AI tab. It only works if you add an `ANTHROPIC_API_KEY`. If you skip this, the rest of the dashboard works fine — that tab will just show a message asking for the key.

## Deployment

See the step-by-step guide provided separately for uploading this to GitHub and publishing on Streamlit Community Cloud.
