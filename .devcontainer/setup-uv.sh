#!/bin/bash
set -euo pipefail

# Usage: .devcontainer/setup-uv.sh
#
# Creates (or reuses) a venv in ${VENV_DIR:-.venv} on /usr/bin/python3 with
# system site-packages: Feel++ (python3-feelpp*) and python3-magnettools are
# Debian packages only. Installs python_magnetcooling (git submodule) and
# python_magnetworkflows[dev] in editable mode.
#
# The devcontainer sets VENV_DIR outside the workspace, so host and container
# venvs never mix.

VENV="${VENV_DIR:-.venv}"

echo "⚡ Starting UV-powered setup in $VENV..."

# --- Safeguards ---

# Check required commands
for cmd in git uv /usr/bin/python3; do
    if ! command -v "$cmd" &>/dev/null; then
        echo "❌ Required command not found: $cmd" >&2
        exit 1
    fi
done

# Ensure we are running from the repository root
if [[ ! -f ".devcontainer/setup-uv.sh" ]]; then
    echo "❌ This script must be run from the repository root." >&2
    exit 1
fi

# --- Step 0: Initialize the python_magnetcooling submodule ---
# python_magnetapi and python_magnetunits are not imported by the package
echo "📥 Initializing the python_magnetcooling submodule..."
git submodule update --init --recursive python_magnetcooling

if [[ ! -f "python_magnetcooling/pyproject.toml" ]]; then
    echo "❌ 'python_magnetcooling' has no pyproject.toml — submodule may not have initialized correctly." >&2
    exit 1
fi

# uv skips bytecode compilation by default: the first import would then
# compile pandas, scipy, ... on the fly and look like a hang
export UV_COMPILE_BYTECODE="${UV_COMPILE_BYTECODE:-1}"

# --- Step 1: Create or reuse venv ---
if [[ -d "$VENV" ]]; then
    cfg="$VENV/pyvenv.cfg"
    if [[ ! -f "$cfg" ]]; then
        echo "❌ $VENV exists but pyvenv.cfg is missing — broken venv." >&2
        echo "   Remove it with: rm -rf $VENV" >&2
        exit 1
    fi
    if ! grep -qi "include-system-site-packages = true" "$cfg"; then
        echo "❌ Existing $VENV does not include system site-packages (Feel++ would be missing)." >&2
        echo "   Remove it with: rm -rf $VENV  then rerun this script." >&2
        exit 1
    fi
    echo "ℹ️  Virtual environment $VENV already exists, reusing it."
else
    echo "🐍 Creating virtual environment with uv (system site-packages)..."
    uv venv --python /usr/bin/python3 --system-site-packages "$VENV"
fi

# shellcheck source=/dev/null
source "$VENV/bin/activate"

# --- Step 2: Install python_magnetcooling and python_magnetworkflows ---
# one resolution, so the local python_magnetcooling satisfies the
# python-magnetcooling requirement (not on PyPI).
# editable_mode=compat: a .pth puts ./python_magnetcooling on sys.path; the
# default import hook comes after the path search, so from the repository root
# the submodule directory would shadow the package as an empty namespace.
echo "🛠️  Installing python_magnetcooling and python_magnetworkflows[dev] (editable)..."
uv pip install --config-settings editable_mode=compat -e "./python_magnetcooling" -e ".[dev]"

# --- Step 3: Check imports ---
python - <<'EOF'
import feelpp.core  # noqa: F401
import magnettools  # noqa: F401
import python_magnetcooling.waterflow  # noqa: F401  (not the namespace shadow)
import python_magnetworkflows  # noqa: F401
EOF

echo "✅ UV Setup Complete! Activate it with: source $VENV/bin/activate"

deactivate
