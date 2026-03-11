# Claude Telegram Bot

Control Claude Code CLI from your phone via Telegram.

Send a message → Claude runs it → reply comes back.

## Quickest setup

Paste this into Claude Code and let it guide you through everything:

```
Set up a Telegram bot that connects to Claude Code CLI so I can send prompts from my phone and get responses back. Use python-telegram-bot v20, python-dotenv, and run claude with -p flag. Strip all CLAUDE* env vars before spawning the subprocess. Save to ~/.claude/telegram-bot/
```

## Manual setup

1. **Create a bot** — message [@BotFather](https://t.me/BotFather) → `/newbot` → copy the token
2. **Get your chat ID** — message [@userinfobot](https://t.me/userinfobot) → copy your ID
3. **Clone and configure**
   ```bash
   git clone https://github.com/AvolveAi/claude-telegram-bot ~/.claude/telegram-bot
   cd ~/.claude/telegram-bot
   cp .env.example .env
   # Edit .env with your token and chat ID
   ```
4. **Install dependencies**
   ```bash
   pip3 install python-telegram-bot python-dotenv
   ```
5. **Start the bot** (from native Terminal — not VS Code)
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

> ⚠️ **Use native Terminal, not VS Code.** If VS Code closes, the bot stops.
> For a persistent session use `nohup ./start.sh &` or run inside `tmux`.

## Folder structure

```
~/.claude/telegram-bot/
├── main.py          # Bot logic
├── start.sh         # Launcher (keeps Mac awake via caffeinate)
├── .env             # Your secrets — never committed
├── .env.example     # Template — safe to share
├── .gitignore       # Excludes .env and data/
└── data/            # Bot database — excluded from git
```

## Security

- Only your Telegram user ID (`ALLOWED_USERS`) can talk to the bot
- `.env` is in `.gitignore` — your token never leaves your machine
- All `CLAUDE*` env vars are stripped before spawning the subprocess (prevents nested session errors)

## Requirements

- macOS with Claude Code CLI installed at `/opt/homebrew/bin/claude`
- Python 3.12+
- `pip3 install python-telegram-bot python-dotenv`
