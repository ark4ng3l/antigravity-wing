#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${WING_REPO_URL:-https://github.com/YOUR_USERNAME/antigravity-wing.git}"
INSTALL_DIR="${HOME}/.antigravity-wing-app"
BIN_DIR="${HOME}/.local/bin"

echo "Installing Antigravity Wing..."
command -v python3 >/dev/null 2>&1 || { echo "Error: python3 (3.11+) is required." >&2; exit 1; }

if [ -d "$INSTALL_DIR/.git" ]; then
  git -C "$INSTALL_DIR" pull --ff-only
else
  command -v git >/dev/null 2>&1 || { echo "Error: git is required." >&2; exit 1; }
  git clone "$REPO_URL" "$INSTALL_DIR"
fi

mkdir -p "$BIN_DIR"
cat <<EOF > "$BIN_DIR/wing"
#!/usr/bin/env bash
exec python3 "$INSTALL_DIR/wing.py" "\$@"
EOF
chmod +x "$BIN_DIR/wing"

echo "Installed Antigravity Wing to $INSTALL_DIR"
echo "Make sure $BIN_DIR is in your PATH, then run: wing server"
