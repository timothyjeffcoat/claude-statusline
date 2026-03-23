#!/usr/bin/env python3
"""
Enhanced Claude Code Status Line
Inspired by cc-sessions statusline
Shows: context usage bar, model, directory, git branch, file stats
"""

import json, sys, os, subprocess
from pathlib import Path
from datetime import datetime, timezone

# ===== READ INPUT ===== #
data = json.load(sys.stdin)

cwd = data.get("cwd", ".")
model_info = data.get("model", {})
model_name = model_info.get("display_name", "unknown")
session_id = data.get("session_id", "unknown")
transcript_path = data.get("transcript_path", None)

# ===== COLORS ===== #
green = "\033[38;5;114m"
orange = "\033[38;5;215m"
red = "\033[38;5;203m"
gray = "\033[38;5;242m"
l_gray = "\033[38;5;250m"
cyan = "\033[38;5;111m"
purple = "\033[38;5;183m"
teal = "\033[38;5;80m"
reset = "\033[0m"
bold = "\033[1m"

# ===== MODEL & CONTEXT LIMIT ===== #
context_limit = 160000
model_short = "?"

if "opus" in model_name.lower():
    model_short = "Opus"
    if "[1m]" in model_name.lower() or "1m" in model_name.lower():
        context_limit = 1000000
        model_short = "Opus 1M"
    else:
        context_limit = 200000
elif "sonnet" in model_name.lower():
    model_short = "Sonnet"
    if "[1m]" in model_name.lower() or "1m" in model_name.lower():
        context_limit = 1000000
        model_short = "Sonnet 1M"
    else:
        context_limit = 200000
elif "haiku" in model_name.lower():
    model_short = "Haiku"
    context_limit = 200000

# ===== CONTEXT USAGE FROM TRANSCRIPT ===== #
context_length = None

def find_fresh_transcript(path, sid, stale_seconds=30):
    """Find the current transcript, handling stale files."""
    if not path or not os.path.exists(path):
        return path
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        if not lines:
            return path
        last = json.loads(lines[-1].strip())
        ts = last.get('timestamp')
        if not ts:
            return path
        last_time = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        age = (datetime.now(timezone.utc) - last_time).total_seconds()
        if age <= stale_seconds:
            return path
        # Search for fresher transcript
        tdir = Path(path).parent
        for candidate in sorted(tdir.glob('*.jsonl'), key=lambda p: p.stat().st_mtime, reverse=True)[:5]:
            try:
                with open(candidate, 'r', encoding='utf-8', errors='replace') as cf:
                    clines = cf.readlines()
                if not clines:
                    continue
                clast = json.loads(clines[-1].strip())
                if clast.get('sessionId') == sid:
                    cts = clast.get('timestamp')
                    if cts:
                        ct = datetime.fromisoformat(cts.replace('Z', '+00:00'))
                        if (datetime.now(timezone.utc) - ct).total_seconds() <= stale_seconds:
                            return str(candidate)
            except:
                continue
        return path
    except:
        return path

if transcript_path:
    transcript_path = find_fresh_transcript(transcript_path, session_id)
    try:
        with open(transcript_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        most_recent_usage = None
        most_recent_ts = None
        for line in lines:
            try:
                entry = json.loads(line.strip())
                if entry.get('isSidechain', False):
                    continue
                usage = entry.get('message', {}).get('usage')
                if usage:
                    ts = entry.get('timestamp')
                    if ts and (not most_recent_ts or ts > most_recent_ts):
                        most_recent_ts = ts
                        most_recent_usage = usage
            except:
                continue
        if most_recent_usage:
            context_length = (
                most_recent_usage.get('input_tokens', 0)
                + most_recent_usage.get('cache_read_input_tokens', 0)
                + most_recent_usage.get('cache_creation_input_tokens', 0)
            )
    except:
        pass

# ===== CONTEXT BAR ===== #
if context_length and context_length < 17000:
    context_length = 17000

if context_length and context_limit:
    pct = (context_length * 100) / context_limit
    if pct > 100:
        pct = 100.0
    pct_int = int(pct)
else:
    pct = 0.0
    pct_int = 0

formatted_tokens = f"{context_length // 1000}k" if context_length else "~"
formatted_limit = f"{context_limit // 1000}k"

filled = min(pct_int // 5, 20)
empty = 20 - filled

if pct_int < 50:
    bar_color = green
elif pct_int < 80:
    bar_color = orange
else:
    bar_color = red

bar = bar_color + ("█" * filled) + gray + ("░" * empty) + reset
context_str = f"{l_gray}CTX {bar} {pct:.1f}% ({formatted_tokens}/{formatted_limit}){reset}"

# ===== DIRECTORY ===== #
home = os.path.expanduser("~")
display_cwd = cwd.replace(home, "~") if cwd.startswith(home) else cwd
# Shorten to last 2 path components if long
parts = display_cwd.split("/")
if len(parts) > 3:
    display_cwd = "~/" + "/".join(parts[-2:])

# ===== GIT INFO ===== #
git_branch = None
upstream_info = None
total_edited = 0
staged_count = 0
untracked_count = 0
insertions = 0
deletions = 0

try:
    cwd_abs = str(Path(cwd).resolve())

    # Branch
    branch = subprocess.check_output(
        ["git", "-C", cwd_abs, "branch", "--show-current"],
        stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
    ).strip()
    git_branch = branch if branch else None

    if not branch:
        commit = subprocess.check_output(
            ["git", "-C", cwd_abs, "rev-parse", "--short", "HEAD"],
            stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
        ).strip()
        git_branch = f"@{commit}" if commit else None

    # Upstream ahead/behind
    if branch:
        try:
            ahead = int(subprocess.check_output(
                ["git", "-C", cwd_abs, "rev-list", "--count", "@{u}..HEAD"],
                stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
            ).strip())
            behind = int(subprocess.check_output(
                ["git", "-C", cwd_abs, "rev-list", "--count", "HEAD..@{u}"],
                stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
            ).strip())
            parts = []
            if ahead > 0:
                parts.append(f"↑{ahead}")
            if behind > 0:
                parts.append(f"↓{behind}")
            if parts:
                upstream_info = " ".join(parts)
        except:
            pass

    # Modified files
    unstaged = subprocess.check_output(
        ["git", "-C", cwd_abs, "diff", "--name-only"],
        stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
    ).strip().split('\n')
    unstaged_count = len([f for f in unstaged if f])

    staged = subprocess.check_output(
        ["git", "-C", cwd_abs, "diff", "--cached", "--name-only"],
        stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
    ).strip().split('\n')
    staged_count = len([f for f in staged if f])

    untracked = subprocess.check_output(
        ["git", "-C", cwd_abs, "ls-files", "--others", "--exclude-standard"],
        stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
    ).strip().split('\n')
    untracked_count = len([f for f in untracked if f])

    total_edited = unstaged_count + staged_count

    # Insertions/deletions
    diff_stat = subprocess.check_output(
        ["git", "-C", cwd_abs, "diff", "--shortstat"],
        stderr=subprocess.PIPE, encoding='utf-8', errors='replace'
    ).strip()
    import re
    ins_match = re.search(r'(\d+) insertion', diff_stat)
    del_match = re.search(r'(\d+) deletion', diff_stat)
    if ins_match:
        insertions = int(ins_match.group(1))
    if del_match:
        deletions = int(del_match.group(1))

except:
    pass

# ===== OUTPUT ===== #

# Line 1: Context bar | Model | Directory
model_str = f"{teal}{model_short}{reset}"
dir_str = f"{l_gray}{display_cwd}{reset}"
print(f"{context_str} | {model_str} | {dir_str}")

# Line 2: Git branch + upstream | Files changed | +/- stats
line2_parts = []

if git_branch:
    branch_str = f"{purple}⎇ {git_branch}{reset}"
    if upstream_info:
        branch_str += f" {orange}{upstream_info}{reset}"
    line2_parts.append(branch_str)

file_parts = []
if total_edited > 0:
    file_parts.append(f"{orange}✎ {total_edited}M{reset}")
if staged_count > 0:
    file_parts.append(f"{green}● {staged_count}S{reset}")
if untracked_count > 0:
    file_parts.append(f"{gray}? {untracked_count}U{reset}")
if file_parts:
    line2_parts.append(" ".join(file_parts))

diff_parts = []
if insertions > 0:
    diff_parts.append(f"{green}+{insertions}{reset}")
if deletions > 0:
    diff_parts.append(f"{red}-{deletions}{reset}")
if diff_parts:
    line2_parts.append(" ".join(diff_parts))

if line2_parts:
    print(" | ".join(line2_parts))
else:
    print(f"{gray}No git repo{reset}")
