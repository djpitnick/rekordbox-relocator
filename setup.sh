#!/bin/bash

#######################################################################
# Rekordbox Relocator Setup
# Prepares your current python3 for both CLI and GUI
#######################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PYTHON="$(command -v python3)"
BASE_PYTHON="$("$PYTHON" -c 'import sys; print(getattr(sys, "_base_executable", None) or sys.executable)')"
PY_VERSION="$("$BASE_PYTHON" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")')"
PY_SHORT="$("$BASE_PYTHON" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"

echo "════════════════════════════════════════════════════════════════"
echo "🎵 Rekordbox Relocator Setup"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "Python: $PYTHON ($PY_VERSION)"
if [[ "$PYTHON" != "$BASE_PYTHON" ]]; then
    echo "Base:   $BASE_PYTHON"
fi
echo ""

has_tkinter() {
    "$1" -c "import tkinter" &>/dev/null
}

is_pyenv_python() {
    [[ "$1" == *"/.pyenv/"* ]]
}

is_homebrew_python() {
    [[ "$1" == *"/opt/homebrew/"* || "$1" == *"/usr/local/Cellar/"* ]]
}

install_tkinter() {
    if ! command -v brew &>/dev/null; then
        echo -e "${RED}❌ Homebrew is required to install tkinter support.${NC}"
        echo "Install Homebrew from https://brew.sh and run ./setup.sh again."
        exit 1
    fi

    echo -e "${YELLOW}Installing tkinter support...${NC}"
    NONINTERACTIVE=1 brew install tcl-tk

    if command -v pyenv &>/dev/null && is_pyenv_python "$BASE_PYTHON"; then
        echo "Rebuilding pyenv Python $PY_VERSION with tkinter..."
        env PATH="$(brew --prefix tcl-tk)/bin:$PATH" \
            LDFLAGS="-L$(brew --prefix tcl-tk)/lib" \
            CPPFLAGS="-I$(brew --prefix tcl-tk)/include" \
            PKG_CONFIG_PATH="$(brew --prefix tcl-tk)/lib/pkgconfig" \
            pyenv install -f "$PY_VERSION"
        return
    fi

    if is_homebrew_python "$BASE_PYTHON" && brew info "python-tk@${PY_SHORT}" &>/dev/null; then
        NONINTERACTIVE=1 brew install "python-tk@${PY_SHORT}"
        return
    fi

    echo -e "${YELLOW}Could not auto-fix this Python build.${NC}"
    echo "If you use pyenv, make sure it is installed and on your PATH."
}

if has_tkinter "$PYTHON"; then
    echo -e "${GREEN}✅ tkinter is available${NC}"
else
    install_tkinter
    if ! has_tkinter "$PYTHON"; then
        echo -e "${RED}❌ Could not enable tkinter for this Python.${NC}"
        echo "See README troubleshooting or use the CLI: python3 relocator.py --help"
        exit 1
    fi
    echo -e "${GREEN}✅ tkinter is now available${NC}"
fi

echo ""
echo "Installing dependencies..."
"$PYTHON" -m pip install -r requirements.txt

echo ""
echo -e "${GREEN}✅ Setup complete${NC}"
echo ""
echo "Run the GUI:"
echo "  python3 relocator_gui.py"
echo ""
echo "Or the CLI:"
echo "  python3 relocator.py --help"
