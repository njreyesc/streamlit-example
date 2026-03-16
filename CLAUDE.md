# CLAUDE.md — AI Assistant Guide

## Project Overview

This is a **Website Registration Monitor** — a Python script that polls specified URLs at regular intervals using headless Chrome (Selenium), searches for a target string in the page source, and sends Telegram notifications based on whether the string is found or absent.

Despite the repository name `streamlit-example` and the devcontainer config launching it as a Streamlit app, the actual application (`streamlit_app.py`) is a standalone Python monitoring script with **no Streamlit dependency**. The filename is a legacy artifact.

---

## Repository Structure

```
streamlit-example/
├── streamlit_app.py       # Main application — the website monitor script
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template (safe to commit)
├── .gitignore             # Excludes .env, logs, temp files, caches
├── README.md              # Setup and usage documentation
└── .devcontainer/
    └── devcontainer.json  # GitHub Codespaces / VS Code dev container config
```

**No test suite, no CI/CD pipeline, no package structure** — this is a single-file script.

---

## Key Classes and Logic

### `TelegramNotifier` (`streamlit_app.py:31`)
Wraps the Telegram Bot API. Sends plain-text messages to a configured chat.
- `send_message(text)` → POST to `https://api.telegram.org/bot<token>/sendMessage`

### `WebsiteMonitor` (`streamlit_app.py:67`)
Uses Selenium with headless Chrome to fetch page source and search for a substring.
- `check_page(url, search_string)` → returns `True` (found), `False` (not found), or `None` (error)
- String found → sends "Registration CLOSED" alert
- String not found → sends "Registration OPEN" alert
- Writes page source to `page_source.txt` (temp file, gitignored)

### `load_config()` (`streamlit_app.py:167`)
Reads all configuration from environment variables. Raises `ValueError` if required vars are missing.

### `main()` (`streamlit_app.py:198`)
Infinite loop: iterates over configured URLs, checks each, sleeps between cycles.

---

## Configuration

All configuration is via environment variables (loaded from `.env` file or shell environment):

| Variable | Required | Default | Description |
|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Yes | — | Telegram bot API token |
| `TELEGRAM_CHAT_ID` | Yes | — | Target Telegram chat ID |
| `CHECK_INTERVAL` | No | `30` | Seconds between full URL sweeps |
| `SEARCH_STRING` | No | `нитЕ` | String to search for in page HTML |

The monitored URLs are **hardcoded** in `load_config()` at `streamlit_app.py:191-194`:
```python
"urls": [
    "https://park-hodynskoepole.timepad.ru/event/2486709/",
    "https://park-hodynskoepole.timepad.ru/event/2486530/"
]
```

To monitor different URLs, edit the `load_config()` function directly or add a `MONITOR_URLS` env var (not yet implemented).

---

## Dependencies

```
requests>=2.31.0      # HTTP client for Telegram API calls
selenium==4.12.0      # Browser automation for page scraping
python-dotenv>=1.0.0  # Optional: auto-load .env files
```

**System requirements:**
- Python 3.7+
- Chrome or Chromium browser
- ChromeDriver matching the installed Chrome version

The devcontainer uses `mcr.microsoft.com/devcontainers/python:1-3.11-bullseye` (Python 3.11 on Debian Bullseye). Chrome/ChromeDriver must be installed separately.

---

## Development Setup

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd streamlit-example

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure credentials
cp .env.example .env
# Edit .env with real TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID

# 4. Run the monitor
python streamlit_app.py

# OR load .env manually then run
export $(cat .env | xargs) && python streamlit_app.py
```

**Note:** `python-dotenv` is listed in requirements but `load_dotenv()` is NOT called in `streamlit_app.py`. You must export env vars manually, or add `from dotenv import load_dotenv; load_dotenv()` near the top of the file.

---

## Conventions and Patterns

- **OOP design**: logic is encapsulated in `TelegramNotifier` and `WebsiteMonitor` classes
- **Logging**: uses Python `logging` module; writes to both `monitor.log` (gitignored) and stdout
- **Error handling**: separate `except` clauses for `WebDriverException`, `requests.RequestException`, and generic `Exception`
- **Resource cleanup**: Selenium driver is always quit in a `finally` block
- **Type hints**: used on method signatures (`Optional[bool]`, `str`, etc.)
- **No hardcoded credentials**: all secrets go in `.env` (gitignored)

---

## Files Never to Commit

- `.env` — contains real Telegram credentials
- `monitor.log` — runtime log file
- `page_source.txt` — temp file written during each page check
- `__pycache__/`, `*.pyc` — Python bytecode

These are all covered by `.gitignore`.

---

## Devcontainer / Codespaces Notes

The `.devcontainer/devcontainer.json` configures a GitHub Codespaces environment:
- Runs `pip install -r requirements.txt` on container start
- Runs `streamlit run streamlit_app.py ...` on attach (the app is not actually a Streamlit app — this command will fail or produce unexpected behavior unless refactored)
- Forwards port `8501` (Streamlit default)
- Opens `README.md` and `streamlit_app.py` by default

The devcontainer config is mismatched with the actual application type. If working in Codespaces, run `python streamlit_app.py` directly instead of using the `postAttachCommand`.

---

## Branch Strategy

- `master` — main branch
- `claude/*` — AI-generated feature/fix branches (e.g., `claude/refactor-app-1fezc`)

When making changes as an AI assistant, develop on a `claude/<description>-<id>` branch and push there. Never push directly to `master`.
