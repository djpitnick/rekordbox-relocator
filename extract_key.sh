#!/bin/bash

#######################################################################
# Rekordbox Key Extractor
# Extracts your personal database encryption key using Frida
# Part of rekordbox-relocator by @djpitnick
#######################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

KEY_FILE="$HOME/.rekordbox_key"

echo "════════════════════════════════════════════════════════════════"
echo "🔑 Rekordbox Key Extractor"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo -e "${YELLOW}⚠️  WARNING: This process requires temporarily disabling SIP${NC}"
echo ""
echo "This tool will:"
echo "  1. Check if SIP is disabled"
echo "  2. Install Frida (if needed)"
echo "  3. Extract your database encryption key"
echo "  4. Save it for future use"
echo ""
read -p "Continue? (yes/no): " response

if [ "$response" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Step 1: Checking SIP Status"
echo "════════════════════════════════════════════════════════════════"
echo ""

SIP_STATUS=$(csrutil status)

if [[ "$SIP_STATUS" == *"enabled"* ]]; then
    echo -e "${RED}❌ SIP is currently ENABLED${NC}"
    echo ""
    echo "You need to disable SIP to extract the key."
    echo ""
    echo "═══════════════════════════════════════════════════════════"
    echo "How to disable SIP:"
    echo "═══════════════════════════════════════════════════════════"
    echo ""
    echo "1. Restart your Mac"
    echo "2. Hold Command (⌘) + R during startup (Recovery Mode)"
    echo "3. When Recovery Mode loads, go to Utilities → Terminal"
    echo "4. Type: csrutil disable"
    echo "5. Press Enter"
    echo "6. Restart your Mac normally"
    echo "7. Run this script again"
    echo ""
    echo "⚠️  You can re-enable SIP after extracting the key"
    echo ""
    exit 1
else
    echo -e "${GREEN}✅ SIP is disabled${NC}"
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Step 2: Installing Frida"
echo "════════════════════════════════════════════════════════════════"
echo ""

if ! command -v frida &> /dev/null; then
    echo "Installing Frida via pip3..."
    pip3 install frida-tools --break-system-packages
    echo -e "${GREEN}✅ Frida installed${NC}"
else
    echo -e "${GREEN}✅ Frida already installed${NC}"
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Step 3: Extracting Encryption Key"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Create NEW Frida script (NO Module.findExportByName)
cat > /tmp/rekordbox_key_extract.js << 'FRIDA'
console.log("[DEBUG] Script started");

setTimeout(function() {
    console.log("[DEBUG] Starting search...");
    
    var attempts = 0;
    var maxAttempts = 40;
    
    var checkInterval = setInterval(function() {
        attempts++;
        console.log("[DEBUG] Attempt " + attempts + "/" + maxAttempts);
        
        try {
            // Find the module first
            var sqlcipherModule = null;
            var modules = Process.enumerateModules();
            
            for (var i = 0; i < modules.length; i++) {
                if (modules[i].name === "libsqlcipher.0.dylib") {
                    sqlcipherModule = modules[i];
                    console.log("[FOUND] libsqlcipher.0.dylib at " + sqlcipherModule.base);
                    break;
                }
            }
            
            if (!sqlcipherModule) {
                console.log("[DEBUG] Module not loaded yet");
                if (attempts >= maxAttempts) {
                    console.log("[TIMEOUT] Module never loaded");
                    clearInterval(checkInterval);
                }
                return;
            }
            
            // Get exports from the module
            console.log("[DEBUG] Enumerating exports...");
            var exports = sqlcipherModule.enumerateExports();
            console.log("[DEBUG] Found " + exports.length + " exports");
            
            var sqlite3_key_addr = null;
            for (var j = 0; j < exports.length; j++) {
                if (exports[j].name === "sqlite3_key") {
                    sqlite3_key_addr = exports[j].address;
                    console.log("[FOUND] sqlite3_key at " + sqlite3_key_addr);
                    break;
                }
            }
            
            if (!sqlite3_key_addr) {
                console.log("[DEBUG] sqlite3_key export not found in module");
                if (attempts >= maxAttempts) {
                    console.log("[TIMEOUT] Export not found");
                    clearInterval(checkInterval);
                }
                return;
            }
            
            // Attach interceptor
            console.log("[DEBUG] Attaching interceptor...");
            Interceptor.attach(sqlite3_key_addr, {
                onEnter: function(args) {
                    console.log("[DEBUG] sqlite3_key called!");
                    var key = args[1].readUtf8String();
                    console.log("[KEY] " + key);
                }
            });
            
            console.log("[HOOKED] Successfully hooked sqlite3_key!");
            clearInterval(checkInterval);
            
        } catch (e) {
            console.log("[ERROR] Exception: " + e.message);
            console.log("[ERROR] Stack: " + e.stack);
            if (attempts >= maxAttempts) {
                clearInterval(checkInterval);
            }
        }
    }, 500);
    
}, 1000);

console.log("[STARTED] Waiting for libsqlcipher.0.dylib...");
FRIDA

echo -e "${BLUE}Starting rekordbox with Frida...${NC}"
echo "This will take 20-30 seconds..."
echo ""

# Kill any existing rekordbox
killall rekordbox 2>/dev/null || true
sleep 2

# Run frida and capture output
frida -f "/Applications/rekordbox 7/rekordbox.app/Contents/MacOS/rekordbox" -l /tmp/rekordbox_key_extract.js 2>&1 | tee /tmp/frida_output.log &
FRIDA_PID=$!

# Wait for extraction with progress
echo "Waiting for rekordbox to fully load and access database..."
for i in {1..60}; do
    if grep -q "\[KEY\]" /tmp/frida_output.log 2>/dev/null; then
        echo "Key captured!"
        break
    fi
    echo -n "."
    sleep 1
done
echo ""

# Kill everything
killall rekordbox 2>/dev/null || true
kill $FRIDA_PID 2>/dev/null || true
sleep 2

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Frida Output:"
echo "════════════════════════════════════════════════════════════════"
cat /tmp/frida_output.log
echo "════════════════════════════════════════════════════════════════"
echo ""

# Extract key
KEY=$(grep "\[KEY\]" /tmp/frida_output.log | head -n1 | awk '{print $2}')

if [ -z "$KEY" ]; then
    echo -e "${RED}❌ Failed to extract key${NC}"
    echo ""
    echo "Full log saved to: /tmp/frida_output.log"
    exit 1
fi

# Clean key
KEY=$(echo "$KEY" | tr -d '\r\n\t ')

# Validate
if [[ ! "$KEY" =~ ^[0-9a-f]{64}$ ]]; then
    echo -e "${YELLOW}⚠️  Key format unusual: $KEY (length: ${#KEY})${NC}"
    read -p "Save anyway? (yes/no): " save_response
    if [ "$save_response" != "yes" ]; then
        exit 1
    fi
fi

# Save
echo "$KEY" > "$KEY_FILE"
chmod 600 "$KEY_FILE"

echo ""
echo -e "${GREEN}✅ SUCCESS! Key extracted and saved${NC}"
echo "Key: $KEY"
echo "Saved to: $KEY_FILE"
echo ""

# Validate
echo "════════════════════════════════════════════════════════════════"
echo "Step 4: Validating Key"
echo "════════════════════════════════════════════════════════════════"
echo ""

DB_PATH="$HOME/Library/Pioneer/rekordbox/master.db"
TEST_RESULT=$(sqlcipher "$DB_PATH" 2>&1 << SQL
PRAGMA key = "$KEY";
SELECT count(*) FROM djmdContent;
SQL
)

COUNT=$(echo "$TEST_RESULT" | tail -n1)

if [[ "$COUNT" =~ ^[0-9]+$ ]] && [ "$COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ Key validated! Found $COUNT tracks${NC}"
else
    echo -e "${RED}❌ Key validation failed${NC}"
    echo "$TEST_RESULT"
    exit 1
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "🎉 ALL DONE!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo -e "${YELLOW}IMPORTANT: Re-enable SIP for security${NC}"
echo ""

rm -f /tmp/rekordbox_key_extract.js /tmp/frida_output.log