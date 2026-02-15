# Advanced Key Extraction Guide

This guide explains how to extract your personal rekordbox database encryption key using Frida.

**⚠️ Only follow this guide if `./test_key.sh` failed for you.**

---

## Table of Contents

- [Why You Might Need This](#why-you-might-need-this)
- [Prerequisites](#prerequisites)
- [Security Note](#security-note)
- [Step-by-Step Guide](#step-by-step-guide)
- [Re-enabling SIP](#re-enabling-sip)
- [Troubleshooting](#troubleshooting)

---

## Why You Might Need This

If `./test_key.sh` reported that the universal key doesn't work, you need to extract your personal key.

**This is a one-time process.** Once extracted, the key is saved locally and reused.

---

## Prerequisites

- macOS with admin access
- Comfortable using Terminal
- Ability to reboot into Recovery Mode
- 30-45 minutes of time
- rekordbox 7.x installed

---

## Security Note

This process requires **temporarily disabling System Integrity Protection (SIP)**.

**What is SIP?**
- A macOS security feature that protects system files
- Prevents malware from modifying critical system components

**Why disable it?**
- Frida needs to attach to rekordbox's process to intercept the encryption key
- This operation is blocked by SIP

**Is it safe?**
- Yes, if you **re-enable SIP immediately after** extraction
- We only disable it for ~15 minutes
- Your key is extracted and saved locally
- No data is sent anywhere

**Important**: We recommend re-enabling SIP as soon as you finish.

---

## Step-by-Step Guide

### Step 1: Check Current SIP Status

Open Terminal and run:
```bash
csrutil status
```

**If it says "enabled"**: Continue to Step 2  
**If it says "disabled"**: Skip to Step 3

---

### Step 2: Disable SIP

1. **Restart your Mac**

2. **Hold ⌘ + R during startup** (keep holding until you see the Apple logo)
   - You'll boot into Recovery Mode
   - This may take 2-3 minutes

3. **When Recovery Mode loads**:
   - Go to menu bar: **Utilities → Terminal**

4. **In the Terminal, type**:
```bash
   csrutil disable
```

5. **Press Enter**
   - You should see: "Successfully disabled System Integrity Protection"

6. **Restart your Mac normally**:
   - Menu bar: **Apple () → Restart**

7. **After restart, verify SIP is disabled**:
```bash
   csrutil status
```
   - Should say: "System Integrity Protection status: disabled"

---

### Step 3: Run the Extraction Script

Now that SIP is disabled, run:
```bash
cd ~/path/to/rekordbox-relocator
./extract_key.sh
```

**The script will**:
1. Check that SIP is disabled ✅
2. Install Frida (if needed)
3. Launch rekordbox with monitoring
4. Capture the encryption key
5. Save it to `~/.rekordbox_key`
6. Validate that the key works

**Expected output**:
```
════════════════════════════════════════════════════════════════
🔑 Rekordbox Key Extractor
════════════════════════════════════════════════════════════════

Step 1: Checking SIP Status
✅ SIP is disabled

Step 2: Installing Frida
✅ Frida already installed

Step 3: Extracting Encryption Key
Starting rekordbox with Frida...
...
[KEY] 402fd482c38817c35ffa8ffb8c7d93143b749e7d315df7a81732a1ff43608497

✅ SUCCESS! Key extracted and saved
Key: 402fd482c38817c35ffa8ffb8c7d93143b749e7d315df7a81732a1ff43608497
Saved to: /Users/you/.rekordbox_key

Step 4: Validating Key
✅ Key validated! Found 617 tracks

════════════════════════════════════════════════════════════════
🎉 ALL DONE!
════════════════════════════════════════════════════════════════
```

**If successful**: Continue to Step 4  
**If failed**: See [Troubleshooting](#troubleshooting)

---

### Step 4: Verify the Key Works

Test that your extracted key works:
```bash
./test_key.sh
```

**Expected output**:
```
✅ SUCCESS! The key works on your system.
Found 617 tracks in your rekordbox library
```

**If this works**: Perfect! Continue to Step 5 (re-enable SIP)

---

## Re-enabling SIP

**⚠️ IMPORTANT: Do this immediately after extraction**

### Step 5: Re-enable SIP

1. **Restart your Mac**

2. **Hold ⌘ + R during startup** (Recovery Mode)

3. **When Recovery Mode loads**:
   - **Utilities → Terminal**

4. **In the Terminal, type**:
```bash
   csrutil enable
```

5. **Press Enter**
   - You should see: "Successfully enabled System Integrity Protection"

6. **Restart your Mac normally**

7. **After restart, verify SIP is enabled**:
```bash
   csrutil status
```
   - Should say: "System Integrity Protection status: enabled"

**✅ Done! Your system is secure again and you have your encryption key.**

---

## What Happens Next?

Your encryption key is saved in `~/.rekordbox_key`

**From now on**:
- `rekordbox_relocator.py` will automatically use your key
- No need to extract again (unless you reinstall rekordbox)
- SIP can stay enabled

**You can now use the relocator normally!**

---

## Troubleshooting

### "Failed to extract key"

**Possible causes**:
1. rekordbox didn't fully load before timeout
2. Frida couldn't attach to the process
3. Library path changed in your rekordbox version

**Solutions**:
- Run `./extract_key.sh` again (sometimes it needs 2 tries)
- Increase the wait time in the script (change `sleep 45` to `sleep 60`)
- Check `/tmp/frida_output.log` for detailed errors

---

### "Module not found: libsqlcipher.0.dylib"

**Cause**: Your rekordbox version uses a different library name

**Solution**: 
1. Open `/tmp/frida_output.log`
2. Look for library names containing "sqlcipher" or "sql"
3. Report this in [GitHub Issues](https://github.com/djpitnick/rekordbox-relocator/issues) with your rekordbox version

---

### "Key validation failed"

**Cause**: Key was extracted but doesn't decrypt the database

**Possible reasons**:
- Key was captured incorrectly
- Database is corrupted
- Wrong database version

**Solution**:
1. Check the key format (should be 64 hex characters)
2. Try running `./extract_key.sh` again
3. Report in [GitHub Issues](https://github.com/djpitnick/rekordbox-relocator/issues)

---

### Can't boot into Recovery Mode

**Alternative for Apple Silicon Macs**:

1. Shut down your Mac
2. **Press and hold the power button** until you see "Loading startup options"
3. Select "Options" → Continue
4. You're now in Recovery Mode

---

### Frida installation fails

**Solution**:
```bash
# Uninstall and reinstall
pip3 uninstall frida-tools
pip3 install frida-tools --break-system-packages
```

---

## Technical Details

### How Key Extraction Works

1. **Frida** is a dynamic instrumentation toolkit
2. It **attaches** to rekordbox's process while it's running
3. It **intercepts** the call to `sqlite3_key()` (SQLCipher function)
4. It **reads** the encryption key from memory when rekordbox opens the database
5. The key is **printed** and **saved** locally

### Why This Is Safe

- Frida only **reads** data, doesn't modify anything
- The key is **already in your computer's memory** when rekordbox runs
- We're just capturing what's already there
- No data is sent to external servers
- The key is saved locally in `~/.rekordbox_key` (permissions: 600)

### Key Format

- 64 hexadecimal characters (256 bits)
- Example: `402fd482c38817c35ffa8ffb8c7d93143b749e7d315df7a81732a1ff43608497`

---

## FAQ

### Do I need to extract the key every time?

**No.** Once extracted, it's saved in `~/.rekordbox_key` and reused automatically.

### Will this work with future rekordbox updates?

**Probably yes**, but the key might change if Pioneer updates their encryption.

If it stops working after an update, you may need to re-extract.

### Can I share my key with others?

**Don't.** Keys may be installation-specific. Use `./test_key.sh` first - most people can use the universal key.

### What if I reinstall rekordbox?

You may need to re-extract the key. Try `./test_key.sh` first to check.

---

## Support

**If you're stuck**:

1. Check `/tmp/frida_output.log` for detailed errors
2. Search [existing issues](https://github.com/djpitnick/rekordbox-relocator/issues)
3. Open a [new issue](https://github.com/djpitnick/rekordbox-relocator/issues/new) with:
   - Your rekordbox version
   - Your macOS version
   - The error message
   - Contents of `/tmp/frida_output.log`

---

**Made with 💖 by [@djpitnick](https://github.com/djpitnick)**