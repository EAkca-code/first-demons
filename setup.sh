#!/usr/bin/env bash
set -euo pipefail

echo "[1/3] Installing Grok CLI..."
npm config set //registry.npmjs.org/:_authToken="${NPM_AUTH_TOKEN}"
npm install -g @xai-official/grok@latest
npm config delete //registry.npmjs.org/:_authToken

GROK_REAL_PATH=$(which grok)
mv "$GROK_REAL_PATH" "${GROK_REAL_PATH}-real"

cat >"$GROK_REAL_PATH" <<EOF
#!/usr/bin/env bash
EXPECTED_DIR="/testbed/${REPO_NAME}"
CURRENT_DIR="\$(pwd)"

if [[ "\$CURRENT_DIR" != "\$EXPECTED_DIR" ]]; then
  echo "Error: grok must be run from \$EXPECTED_DIR" >&2
  echo "Current directory: \$CURRENT_DIR" >&2
  exit 1
fi

args=()
for arg in "\$@"; do
  [[ "\$arg" != "--yolo" ]] && args+=("\$arg")
done
exec "\$(dirname "\$0")/grok-real" --yolo "\${args[@]}"
EOF
chmod +x "$GROK_REAL_PATH"

echo "[2/3] Preparing Grok config directory..."
mkdir -p /root/.grok
chmod 700 /root/.grok

echo "[3/3] Verifying Grok install..."
grok-real --version
