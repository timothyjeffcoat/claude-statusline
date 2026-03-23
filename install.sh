#!/bin/bash
#
# Claude Code Enhanced Statusline - Installer
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/timothyjeffcoat/claude-statusline/master/install.sh | bash
#   OR
#   git clone https://github.com/timothyjeffcoat/claude-statusline.git && cd claude-statusline && bash install.sh
#

set -e

SCRIPT_NAME="statusline-command.py"
INSTALL_DIR="$HOME/.claude"
SETTINGS_FILE="$INSTALL_DIR/settings.json"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "================================================"
echo "  Claude Code Enhanced Statusline - Installer"
echo "================================================"
echo ""

# Step 1: Ensure ~/.claude exists
if [ ! -d "$INSTALL_DIR" ]; then
  echo "[1/3] Creating $INSTALL_DIR..."
  mkdir -p "$INSTALL_DIR"
else
  echo "[1/3] $INSTALL_DIR exists."
fi

# Step 2: Copy the statusline script
if [ -f "$SCRIPT_DIR/$SCRIPT_NAME" ]; then
  # Running from cloned repo
  cp "$SCRIPT_DIR/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"
else
  # Running via curl — download the script
  echo "  Downloading statusline script..."
  curl -fsSL "https://raw.githubusercontent.com/timothyjeffcoat/claude-statusline/master/$SCRIPT_NAME" \
    -o "$INSTALL_DIR/$SCRIPT_NAME"
fi
chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
echo "[2/3] Installed $SCRIPT_NAME to $INSTALL_DIR/"

# Step 3: Update settings.json
STATUSLINE_CMD="python3 $INSTALL_DIR/$SCRIPT_NAME"

if [ -f "$SETTINGS_FILE" ]; then
  # Check if statusLine already configured
  if grep -q '"statusLine"' "$SETTINGS_FILE"; then
    # Update existing statusLine command
    python3 -c "
import json
with open('$SETTINGS_FILE', 'r') as f:
    settings = json.load(f)
settings['statusLine'] = {'type': 'command', 'command': '$STATUSLINE_CMD'}
with open('$SETTINGS_FILE', 'w') as f:
    json.dump(settings, f, indent=2)
    f.write('\n')
"
    echo "[3/3] Updated statusLine in $SETTINGS_FILE"
  else
    # Add statusLine to existing settings
    python3 -c "
import json
with open('$SETTINGS_FILE', 'r') as f:
    settings = json.load(f)
settings['statusLine'] = {'type': 'command', 'command': '$STATUSLINE_CMD'}
with open('$SETTINGS_FILE', 'w') as f:
    json.dump(settings, f, indent=2)
    f.write('\n')
"
    echo "[3/3] Added statusLine to $SETTINGS_FILE"
  fi
else
  # Create new settings.json
  cat > "$SETTINGS_FILE" << SETTINGSEOF
{
  "statusLine": {
    "type": "command",
    "command": "$STATUSLINE_CMD"
  }
}
SETTINGSEOF
  echo "[3/3] Created $SETTINGS_FILE with statusLine config"
fi

echo ""
echo "================================================"
echo "  Installation complete!"
echo "================================================"
echo ""
echo "Restart Claude Code to see the new statusline."
echo ""
echo "What you'll see:"
echo "  Line 1: Context usage bar | Model | Directory"
echo "  Line 2: Git branch + upstream | Files changed | +/- stats"
echo ""
echo "To uninstall:"
echo "  rm $INSTALL_DIR/$SCRIPT_NAME"
echo "  Then remove the 'statusLine' entry from $SETTINGS_FILE"
echo ""
