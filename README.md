# Claude Code Enhanced Statusline

A two-line statusline for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) that shows context usage, model info, git status, and more.

Inspired by [cc-sessions](https://github.com/GWUDCAP/cc-sessions).

## What It Shows

```
CTX ████████░░░░░░░░░░░░ 40.2% (321k/800k) | Opus 1M | ~/my-project
⎇ main ↑2 | ✎ 3M ● 1S ? 2U | +45 -12
```

| Element | Description |
|---|---|
| **CTX bar** | Context window usage (green < 50%, orange < 80%, red > 80%) |
| **Token count** | Current tokens / context limit |
| **Model** | Active model (Opus 1M, Sonnet, Haiku, etc.) |
| **Directory** | Shortened working directory |
| **Branch** | Git branch with ahead/behind indicators |
| **Files** | Modified (M), Staged (S), Untracked (U) counts |
| **Diff** | Lines added (+) and removed (-) |

## Install

### One-liner (curl)

```bash
curl -fsSL https://raw.githubusercontent.com/timothyjeffcoat/claude-statusline/master/install.sh | bash
```

### From source

```bash
git clone https://github.com/timothyjeffcoat/claude-statusline.git
cd claude-statusline
bash install.sh
```

Then restart Claude Code.

## Requirements

- Python 3.6+
- Git (for branch/file stats)
- Claude Code CLI

## How It Works

Claude Code passes JSON to the statusline command via stdin containing:
- `cwd` — current working directory
- `model` — active model info
- `session_id` — current session identifier
- `transcript_path` — path to conversation transcript (for context usage)

The script reads the transcript to calculate token usage and runs git commands to gather repo stats.

## Configuration

The installer adds this to `~/.claude/settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "python3 ~/.claude/statusline-command.py"
  }
}
```

## Uninstall

```bash
rm ~/.claude/statusline-command.py
```

Then remove the `"statusLine"` block from `~/.claude/settings.json`.

## License

MIT
