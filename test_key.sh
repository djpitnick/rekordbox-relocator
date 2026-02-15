#!/bin/bash

#######################################################################
# Rekordbox Key Tester
# Tests if the universal encryption key works with your rekordbox database
# Part of rekordbox-relocator by @djpitnick
#######################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Paths
DB_PATH="$HOME/Library/Pioneer/rekordbox/master.db"
UNIVERSAL_KEY="402fd482c38817c35ffa8ffb8c7d93143b749e7d315df7a81732a1ff43608497"

# Banner
echo "════════════════════════════════════════════════════════════════"
echo "🔑 Rekordbox Database Key Tester"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Check if sqlcipher is installed
if ! command -v sqlcipher &> /dev/null; then
    echo -e "${RED}❌ Error: sqlcipher is not installed${NC}"
    echo ""
    echo "Install with Homebrew:"
    echo "  brew install sqlcipher"
    echo ""
    exit 1
fi

# Check if database exists
if [ ! -f "$DB_PATH" ]; then
    echo -e "${RED}❌ Error: rekordbox database not found${NC}"
    echo ""
    echo "Expected location: $DB_PATH"
    echo ""
    echo "Make sure rekordbox is installed and has been opened at least once."
    exit 1
fi

# Get rekordbox version
RB_VERSION="unknown"
if [ -d "/Applications/rekordbox 7" ]; then
    RB_VERSION=$(defaults read "/Applications/rekordbox 7/rekordbox.app/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null || echo "unknown")
fi

echo "📊 System Information:"
echo "  rekordbox version: $RB_VERSION"
echo "  macOS version: $(sw_vers -productVersion)"
echo "  Database: $DB_PATH"
echo ""

# Test the universal key
echo -e "${BLUE}🔍 Testing universal key...${NC}"
echo ""

RESULT=$(sqlcipher "$DB_PATH" 2>&1 << SQL
PRAGMA key = "$UNIVERSAL_KEY";
SELECT count(*) FROM djmdContent;
SQL
)

# Extract just the number (last line)
COUNT=$(echo "$RESULT" | tail -n1)

# Check if the last line is a number (success)
if [[ "$COUNT" =~ ^[0-9]+$ ]] && [ "$COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ SUCCESS!${NC} The universal key works on your system."
    echo ""
    echo "📊 Found $COUNT tracks in your rekordbox library"
    echo ""
    echo "════════════════════════════════════════════════════════════════"
    echo -e "${GREEN}You can use rekordbox-relocator without key extraction!${NC}"
    echo "════════════════════════════════════════════════════════════════"
    echo ""
    echo "Please report your success to help the community:"
    echo "  ✅ WORKS - rekordbox $RB_VERSION - macOS $(sw_vers -productVersion)"
    echo ""
    echo "Report at: https://github.com/djpitnick/rekordbox-relocator/discussions"
    echo ""
    exit 0
else
    echo -e "${YELLOW}❌ FAILED${NC} - The universal key doesn't work on your system."
    echo ""
    echo "Error details:"
    echo "$RESULT"
    echo ""
    echo "════════════════════════════════════════════════════════════════"
    echo -e "${YELLOW}You need to extract your personal encryption key${NC}"
    echo "════════════════════════════════════════════════════════════════"
    echo ""
    echo "Next steps:"
    echo "  1. Run: ./extract_key.sh"
    echo "  2. Follow the instructions for key extraction"
    echo ""
    echo "Please report to help the community:"
    echo "  ❌ DOESN'T WORK - rekordbox $RB_VERSION - macOS $(sw_vers -productVersion)"
    echo ""
    echo "Report at: https://github.com/djpitnick/rekordbox-relocator/discussions"
    echo ""
    exit 1
fi
