#!/usr/bin/env python3
"""
Rekordbox Relocator GUI by @djpitnick
Relocate rekordbox tracks with graphical interface
"""

import os
import sys

os.environ['PATH'] = '/opt/homebrew/bin:/usr/local/bin:' + os.environ.get('PATH', '')

try:
    from gooey import Gooey, GooeyParser
except ImportError:
    print("❌ Gooey not installed!")
    print("Install with: pip3 install gooey")
    sys.exit(1)

try:
    import tkinter as tk
    from tkinter import messagebox
except ModuleNotFoundError:
    print("❌ tkinter is missing from this Python installation.")
    print("Run setup once:")
    print("  ./setup.sh")
    sys.exit(1)

# Import from lib
from lib.core import scan_folder, match_tracks
from lib.database import (
    decrypt_database,
    encrypt_database,
    get_tracks_from_folder,
    update_tracks,
    verify_prerequisites
)

def confirm_partial_matches_detailed(partial_matches):
    """Show detailed window with individual checkboxes for each partial match"""
    
    root = tk.Tk()
    root.title(f"Review {len(partial_matches)} Partial Matches")
    root.geometry("1000x700")
    
    # Title label
    title_label = tk.Label(
        root, 
        text=f"⚠️  Found {len(partial_matches)} Partial Matches",
        font=('Arial', 16, 'bold'),
        pady=15
    )
    title_label.pack()
    
    # Instructions
    instructions = tk.Label(
        root,
        text="These tracks have slight metadata differences.\nSelect which matches to include in the update.",
        font=('Arial', 11),
        fg='#666'
    )
    instructions.pack()
    
    # Main frame with scrollbar
    main_frame = tk.Frame(root)
    main_frame.pack(padx=20, pady=15, fill=tk.BOTH, expand=True)
    
    # Canvas and scrollbar
    canvas = tk.Canvas(main_frame, bg='#f9f9f9')
    scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg='#f9f9f9')
    
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    
    # Store checkbox variables
    checkbox_vars = []
    
    # Add checkboxes for each match
    for i, match in enumerate(partial_matches):
        # Frame for each match
        match_frame = tk.Frame(scrollable_frame, bg='#ffffff', relief=tk.RAISED, borderwidth=1)
        match_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Checkbox variable
        var = tk.BooleanVar(value=True)  # Default: selected
        checkbox_vars.append(var)
        
        # Checkbox
        cb = tk.Checkbutton(
            match_frame,
            variable=var,
            bg='#ffffff',
            font=('Arial', 11)
        )
        cb.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Text frame
        text_frame = tk.Frame(match_frame, bg='#ffffff')
        text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=10)
        
        # Number
        number_label = tk.Label(
            text_frame,
            text=f"{i+1}.",
            font=('Monaco', 11, 'bold'),
            fg='#888',
            bg='#ffffff'
        )
        number_label.pack(anchor='w')
        
        # Database info
        db_label = tk.Label(
            text_frame,
            text=f"Database: {match['db_artist']} - {match['db_title']}",
            font=('Monaco', 10),
            fg='#0066cc',
            bg='#ffffff'
        )
        db_label.pack(anchor='w', padx=20)
        
        # New file info
        file_label = tk.Label(
            text_frame,
            text=f"New File: {match['file_info']['artist']} - {match['file_info']['title']}",
            font=('Monaco', 10),
            fg='#008800',
            bg='#ffffff'
        )
        file_label.pack(anchor='w', padx=20)
    
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    # Result variable
    result = [None]
    
    def select_all():
        for var in checkbox_vars:
            var.set(True)
    
    def deselect_all():
        for var in checkbox_vars:
            var.set(False)
    
    def on_confirm():
        # Get selected matches
        selected = []
        for i, var in enumerate(checkbox_vars):
            if var.get():
                selected.append(partial_matches[i])
        result[0] = selected
        root.destroy()
    
    def on_cancel():
        result[0] = []
        root.destroy()
    
    # Button frame
    button_frame = tk.Frame(root, bg='#f0f0f0')
    button_frame.pack(fill=tk.X, pady=15)
    
    # Selection buttons
    select_all_btn = tk.Button(
        button_frame,
        text="Select All",
        command=select_all,
        font=('Arial', 10),
        width=12
    )
    select_all_btn.pack(side=tk.LEFT, padx=10)
    
    deselect_all_btn = tk.Button(
        button_frame,
        text="Deselect All",
        command=deselect_all,
        font=('Arial', 10),
        width=12
    )
    deselect_all_btn.pack(side=tk.LEFT, padx=10)
    
    # Spacer
    tk.Frame(button_frame, bg='#f0f0f0').pack(side=tk.LEFT, expand=True)
    
    # Main action buttons
    confirm_btn = tk.Button(
        button_frame,
        text="✅ Confirm Selected",
        command=on_confirm,
        bg='#90EE90',
        font=('Arial', 12, 'bold'),
        width=18,
        height=2,
        cursor='hand2'
    )
    confirm_btn.pack(side=tk.LEFT, padx=10)
    
    cancel_btn = tk.Button(
        button_frame,
        text="❌ Cancel",
        command=on_cancel,
        bg='#FFB6C1',
        font=('Arial', 12, 'bold'),
        width=18,
        height=2,
        cursor='hand2'
    )
    cancel_btn.pack(side=tk.LEFT, padx=10)
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()
    
    # Return selected matches (could be empty list if cancelled)
    return result[0] if result[0] is not None else []

def confirm_database_update(num_tracks):
    """Show confirmation dialog before updating database"""
    
    root = tk.Tk()
    root.withdraw()  # Hide main window
    
    message = f"Ready to update {num_tracks} tracks in the rekordbox database.\n\n"
    message += "This will:\n"
    message += "• Update file paths to the new location\n"
    message += "• Preserve all hot cues, loops, and playlists\n\n"
    message += "⚠️  Make sure you have a backup of your rekordbox library!\n\n"
    message += "Proceed with update?"
    
    result = messagebox.askyesno(
        "⚠️  Confirm Database Update",
        message,
        icon='warning'
    )
    
    root.destroy()
    return result

@Gooey(
    program_name="Rekordbox Relocator",
    program_description="Relocate rekordbox tracks while preserving hot cues, loops, and playlists\nWith love, Pitnick 💖",
    default_size=(800, 600),
    navigation='SIDEBAR',
    sidebar_title='Steps',
    header_bg_color='#F2BED1',
    body_bg_color='#F9F5F6',
    footer_bg_color='#FDCEDF',
    terminal_font_family='monospace',
    terminal_font_color='#2d2d2d',
    terminal_panel_color='#F8E8EE',
    menu=[{
        'name': 'Help',
        'items': [{
            'type': 'AboutDialog',
            'menuTitle': 'About',
            'name': 'Rekordbox Relocator',
            'description': 'Relocate rekordbox tracks while preserving metadata\n\nWith love, Pitnick 💖',
            'version': '1.0.0',
            'copyright': '2025 @djpitnick',
            'website': 'https://github.com/djpitnick',
            'license': 'MIT'
        }, {
            'type': 'Link',
            'menuTitle': 'Report Issue',
            'url': 'https://github.com/djpitnick/rekordbox-relocator/issues'
        }, {
            'type': 'Link',
            'menuTitle': 'GitHub',
            'url': 'https://github.com/djpitnick'
        }, {
            'type': 'Link',
            'menuTitle': 'Instagram @djpitnick',
            'url': 'https://www.instagram.com/djpitnick/'
        }]
    }]
)
def main():
    parser = GooeyParser(description='Relocate rekordbox tracks to new folder')
    
    parser.add_argument(
        '--current-folder',
        metavar='Current Folder',
        help='Folder where tracks are currently located in rekordbox',
        widget='DirChooser',
        gooey_options={
            'message': 'Select current folder'
        }
    )
    
    parser.add_argument(
        '--new-folder',
        metavar='New Folder',
        help='Folder where files have been relocated to',
        widget='DirChooser',
        gooey_options={
            'message': 'Select new folder with relocated files'
        }
    )
    
    parser.add_argument(
        '--auto-confirm-partials',
        metavar='Auto-confirm partial matches',
        help='Automatically confirm all partial matches without showing dialog',
        action='store_true',
        default=False,
        widget='BlockCheckbox'
    )
    
    args = parser.parse_args()
    
    current_folder = os.path.abspath(os.path.expanduser(args.current_folder))
    new_folder = os.path.abspath(os.path.expanduser(args.new_folder))
    
    print("="*70)
    print("🎵 Rekordbox Relocator by @djpitnick")
    print("="*70)
    print()
    
    # Validate folders
    print("🔍 Validating folders...")
    if not os.path.exists(current_folder):
        print(f"❌ Current folder not found: {current_folder}")
        sys.exit(1)
    
    if not os.path.exists(new_folder):
        print(f"❌ New folder not found: {new_folder}")
        sys.exit(1)
    
    print(f"  Current: {current_folder}")
    print(f"  New: {new_folder}")
    print()
    
    # Check prerequisites
    print("🔍 Checking prerequisites...")
    success, error = verify_prerequisites()
    if not success:
        print(f"❌ {error}")
        sys.exit(1)
    print("✅ All prerequisites met")
    print()
    
    # Decrypt database
    print("🔓 Decrypting rekordbox database...")
    if not decrypt_database():
        print("❌ Failed to decrypt database.")
        print()
        print("The encryption key may be incorrect.")
        print("Please run: ./extract_key.sh")
        sys.exit(1)
    print("✅ Database decrypted")
    print()
    
    # Scan new folder
    print(f"📂 Scanning files in new folder...")
    print(f"   {new_folder}")
    print()
    
    file_index = scan_folder(
        new_folder,
        progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}")
    )
    
    if not file_index:
        print()
        print("❌ No files with metadata found in new folder")
        sys.exit(1)
    
    print()
    print(f"✅ Found {len(file_index)} files with metadata")
    print()
    
    # Get tracks from current folder
    print("📊 Reading tracks from rekordbox database...")
    db_tracks = get_tracks_from_folder(current_folder)
    
    if not db_tracks:
        print()
        print("❌ No tracks found in current folder in rekordbox")
        sys.exit(1)
    
    print(f"✅ Found {len(db_tracks)} tracks in current folder")
    print()
    
    # Match tracks
    print("🔍 Matching tracks...")
    print()
    exact_matches, partial_matches, no_matches = match_tracks(
        db_tracks,
        file_index,
        progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}")
    )
    
    # Show summary
    print()
    print("="*70)
    print("📊 MATCHING SUMMARY")
    print("="*70)
    print(f"  ✅ Exact matches:   {len(exact_matches)}")
    print(f"  ⚠️  Partial matches: {len(partial_matches)}")
    print(f"  ❌ No matches:      {len(no_matches)}")
    print("="*70)
    print()
    
    # Show exact matches preview
    if exact_matches:
        print("✅ EXACT MATCHES (will auto-update):")
        for match in exact_matches[:5]:
            print(f"  ✓ {match['db_artist']} - {match['db_title']}")
        if len(exact_matches) > 5:
            print(f"  ... and {len(exact_matches) - 5} more")
        print()
    
    # Handle partial matches
    confirmed_partials = []
    if partial_matches:
        print(f"⚠️  PARTIAL MATCHES:")
        print(f"  Found {len(partial_matches)} partial matches.")
        print()
    
        if args.auto_confirm_partials:
            print(f"  Auto-confirming all {len(partial_matches)} partial matches...")
            confirmed_partials = partial_matches
        else:
            print(f"  Opening dialog to review matches...")
            print()
            
            # Show detailed confirmation dialog with checkboxes
            selected_matches = confirm_partial_matches_detailed(partial_matches)
            
            if selected_matches:
                confirmed_partials = selected_matches
                print(f"  ✅ Confirmed {len(selected_matches)} of {len(partial_matches)} partial matches")
            else:
                print(f"  ⚠️  No partial matches selected")
    
        print()
    
    # Combine matches
    all_matches = exact_matches + confirmed_partials
    
    if not all_matches:
        print("⚠️  No tracks to update!")
        sys.exit(0)
    
    # Update database
    print(f"📝 Ready to update {len(all_matches)} tracks")
    print()
    
    # Show confirmation dialog
    if not confirm_database_update(len(all_matches)):
        print("❌ Update cancelled by user")
        sys.exit(0)
    
    print()
    print("🔄 Updating database...")
    print()
    
    updated = update_tracks(
        all_matches,
        progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}")
    )
    
    print()
    print(f"✅ Successfully updated {updated} tracks!")
    print()
    
    # Re-encrypt database
    print("🔐 Re-encrypting database...")
    if not encrypt_database():
        print("❌ Failed to re-encrypt database!")
        print("Backup available at: ~/Library/Pioneer/rekordbox/master.db.old")
        sys.exit(1)
    
    print("✅ Database re-encrypted successfully!")
    print()
    
    # Final message
    print("="*70)
    print("🎉 ALL DONE!")
    print("="*70)
    print()
    print("📋 Next steps:")
    print("  1. Open rekordbox")
    print("  2. Select all relocated tracks")
    print("  3. Right-click → Analyze")
    print("  4. Wait for analysis to complete")
    print()
    print("💡 Your hot cues, loops, and playlists are preserved!")
    print("="*70)

if __name__ == '__main__':
    main()