# Rekordbox Relocator

> Relocate your rekordbox library to a new folder while preserving all hot cues, loops, beatgrids, and playlists.

**With love, Pitnick 💖**

---

## ✨ Features

- 🎯 **Preserves Everything**: Hot cues, memory cues, loops, beatgrids, waveforms, playlists
- 🤖 **Smart Matching**: Exact + fuzzy matching by metadata (artist & title)
- 🎨 **Easy to Use**: Beautiful GUI or powerful CLI
- 🔒 **Safe**: Multiple automatic backups, dry-run mode
- 🆓 **Open Source**: MIT license

---

## ⚠️ About Frida & Transparency

This project uses **[Frida](https://frida.re)** — an open-source dynamic instrumentation toolkit — as part of the optional key extraction process (`extract_key.sh`).

**Why is Frida needed?**

rekordbox 7 encrypts its database using SQLCipher. To read and update your own database, this tool needs the encryption key. Most users can use a universal key (tested via `./test_key.sh`). If that doesn't work, Frida is used to intercept the key from memory while rekordbox is running — it reads the key that's already being used by the app and saves it locally.

**What exactly does it do?**
- Attaches to the running rekordbox process
- Intercepts the `sqlite3_key()` call (standard SQLCipher function)
- Reads the encryption key from memory
- Saves it to `~/.rekordbox_key` on your machine

**What it does NOT do:**
- Send any data to external servers
- Modify rekordbox or any of your files
- Run automatically or in the background
- Affect anything other than capturing the key

**Is it safe?**

Yes — Frida is widely used in security research, app development, and reverse engineering. The key it captures is **your own encryption key for your own database**. You can verify the full source of `extract_key.sh` and the Frida script it generates before running anything.

This step also requires you to **temporarily disable System Integrity Protection (SIP)** on macOS. Full instructions and explanation are in [docs/KEY-EXTRACTION.md](docs/KEY-EXTRACTION.md). Re-enabling SIP immediately after is strongly recommended.

> **Most users won't need Frida at all.** Run `./test_key.sh` first — if the universal key works for you, the entire Frida/SIP process is skipped.

---

## 🎬 Use Case

Perfect for DJs who need to:
- Migrate from iTunes AAC/M4A → Professional AIFF/WAV
- Move library to external drive
- Reorganize music folders
- Switch between file formats

**Without losing years of preparation work (cues, loops, playlists).**

## 📖 How to use it

I wrote a [detailed guide on Medium](https://medium.com/@djpitnick/how-i-built-a-tool-to-relocate-my-rekordbox-library-without-losing-my-cues-90c81546533d) covering the story behind this tool and a step-by-step walkthrough on how to use it.

---

## 📥 Download

### Option 1: Ready-to-Use App (Easiest)

Download the latest `.app` from [Releases](https://github.com/djpitnick/rekordbox-relocator/releases):

1. Download `Rekordbox.Relocator.app.zip`
2. Unzip
3. Right-click → Open (first time only, to bypass macOS security)
4. Use the graphical interface

### Option 2: Run from Source
```bash
# Clone repository
git clone https://github.com/djpitnick/rekordbox-relocator.git
cd rekordbox-relocator

# One-time setup (installs dependencies + tkinter if needed)
./setup.sh

# Run GUI
python3 relocator_gui.py

# Or CLI
python3 relocator.py --help
```

#### Why `./setup.sh`?

The GUI uses **tkinter**, Python's built-in window toolkit. Unlike normal dependencies, tkinter **cannot be installed with pip** — it must be compiled into your Python when Python itself is built.

Many macOS Python installs (especially **pyenv** and **Homebrew**) are built without tkinter. That causes `ModuleNotFoundError: No module named '_tkinter'` even when everything else is installed correctly.

`./setup.sh` fixes this for **your current `python3`** so the GUI and CLI run on the **same Python version**. It detects the underlying Python even inside a virtual environment (e.g. a `venv` built from pyenv), installs project dependencies, and rebuilds or patches that Python to include tkinter if needed. You only need to run it once.

---

## 🚀 Quick Start

### Prerequisites

- macOS 12+ (Monterey or later)
- rekordbox 7.x
- [Homebrew](https://brew.sh)
- sqlcipher: `brew install sqlcipher`

### Step 1: Test Database Key

First, check if the universal encryption key works for you:
```bash
./test_key.sh
```

**If it works**: ✅ You're ready to go!  
**If it fails**: ⚠️ You need to extract your personal key (see below)

### Step 2: Extract Key (if needed)

If the universal key didn't work:
```bash
./extract_key.sh
```

Follow the instructions to temporarily disable SIP and extract your key. [Detailed guide here](docs/KEY-EXTRACTION.md).

### Step 3: Run Relocator

**GUI (Recommended):**
```bash
python3 relocator_gui.py
```

Or double-click `Rekordbox Relocator.app`

**CLI:**
```bash
python3 relocator.py \
  --current-folder "/path/to/old/location" \
  --new-folder "/path/to/new/location"
```

### Step 4: Analyze in rekordbox

1. Open rekordbox
2. Select all relocated tracks
3. Right-click → Analyze
4. Wait for completion

**Done! Your cues, loops, and playlists are preserved.** 🎉

---

## 📖 How It Works

1. **Scans** your new folder for audio files and extracts metadata
2. **Matches** tracks from rekordbox database by artist + title
3. **Updates** file paths in the database
4. **Resets** analysis flags so rekordbox re-analyzes with correct format
5. **Preserves** all cues, loops, and playlists (stored separately in database)

### Matching Logic

- **Exact Match**: Artist and title match exactly → Auto-update
- **Partial Match**: Fuzzy match (handles "feat.", remixes, etc.) → Asks for confirmation
- **No Match**: Track skipped

---

## 🎯 Examples

### Example 1: iTunes → New Library
```bash
python3 relocator.py \
  --current-folder "/Users/you/Music/Music/Media.localized/Music" \
  --new-folder "/Users/you/Music/Pro"
```

### Example 2: Reorganize Library
```bash
python3 relocator.py \
  --current-folder "/Volumes/OldDrive/DJ Music" \
  --new-folder "/Volumes/NewDrive/Music"
```

### Example 3: Dry Run (Preview Only)
```bash
python3 relocator.py \
  --current-folder "/old/path" \
  --new-folder "/new/path" \
  --dry-run
```

---

## ⚙️ Advanced Usage

### CLI Options
```bash
python3 relocator.py --help

Options:
  --current-folder PATH   Current folder path in rekordbox (required)
  --new-folder PATH       New folder path with relocated files (required)
  --dry-run              Preview changes without updating database
```

## 🔐 Database Encryption

rekordbox 7 uses SQLCipher to encrypt its database. This tool:

1. **Tests** if the universal key works
2. **Extracts** your personal key if needed (requires temporary SIP disable + Frida)
3. **Decrypts** database → Updates paths → **Re-encrypts**

Your database is **never left unencrypted**. Multiple automatic backups are created.

---

## 🛟 Troubleshooting

### "Failed to decrypt database"

**Solution**: Run `./extract_key.sh` to get your personal encryption key.

### "rekordbox is currently running"

**Solution**: Close rekordbox completely before running the tool.

### "No matches found"

**Possible causes**:
- Files don't have proper metadata (artist + title tags)
- Metadata doesn't match what's in rekordbox
- Files are in wrong folder

**Solution**: Check file metadata with a tool like [MusicBrainz Picard](https://picard.musicbrainz.org/).

### "No module named '_tkinter'"

The GUI needs tkinter, which is not a pip package — it must be built into your Python. See [Why `./setup.sh`?](#why-setupsh) above.

**Solution**: run setup once:
```bash
./setup.sh
```

### macOS Security Warning

When opening the `.app` for the first time:

1. Right-click → Open (not double-click)
2. Click "Open" in the security dialog

Or remove quarantine:
```bash
xattr -d com.apple.quarantine "Rekordbox Relocator.app"
```

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

### Development Setup
```bash
git clone https://github.com/djpitnick/rekordbox-relocator.git
cd rekordbox-relocator

# One-time setup
./setup.sh

# Run tests (if you add them)
pytest
```

---

## 📊 Community Reports

Help us understand if the universal key works across rekordbox versions:

**If the key works for you**, report here:  
✅ WORKS - rekordbox [version] - macOS [version]

**If it doesn't work**, report here:  
❌ DOESN'T WORK - rekordbox [version] - macOS [version]

[Report in Discussions](https://github.com/djpitnick/rekordbox-relocator/discussions)

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file.

---

## 💖 Credits

Created with love by [@djpitnick](https://github.com/djpitnick)

Follow on Instagram: [@djpitnick](https://www.instagram.com/djpitnick/)

---

## ⚠️ Disclaimer

This tool modifies your rekordbox database. While it creates automatic backups and has been thoroughly tested, **always backup your rekordbox library** before using any third-party tools.

The author is not responsible for any data loss. Use at your own risk.

---

## 🙏 Support

If this tool saved you hours of work, consider:

- ⭐ Star this repository
- 🐛 [Report issues](https://github.com/djpitnick/rekordbox-relocator/issues)
- 💬 Share with other DJs
- 📸 Tag [@djpitnick](https://www.instagram.com/djpitnick/) on Instagram

---

**Made with 💖 for the DJ community**