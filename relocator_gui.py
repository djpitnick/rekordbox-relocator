#!/usr/bin/env python3
"""
Rekordbox Relocator GUI by @djpitnick
Relocate rekordbox tracks with graphical interface
"""

import os
import sys

try:
    from gooey import Gooey, GooeyParser
except ImportError:
    print("❌ Gooey not installed!")
    print("Install with: pip3 install gooey")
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
        help='Automatically confirm all partial matches without asking',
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
        
        if args.auto_confirm_partials:
            print(f"  Auto-confirming all {len(partial_matches)} partial matches...")
            confirmed_partials = partial_matches
        else:
            print(f"  Found {len(partial_matches)} partial matches.")
            print()
            print("  Preview of partial matches:")
            for match in partial_matches[:3]:
                print(f"    DB:  {match['db_artist']} - {match['db_title']}")
                print(f"    New: {match['file_info']['artist']} - {match['file_info']['title']}")
                print()
            
            if len(partial_matches) > 3:
                print(f"  ... and {len(partial_matches) - 3} more")
            
            print()
            response = input(f"  Confirm all {len(partial_matches)} partial matches? (yes/no): ").strip().lower()
            
            if response == 'yes':
                confirmed_partials = partial_matches
                print(f"  ✅ Confirmed all partial matches")
            else:
                print(f"  ⚠️  Skipped all partial matches")
        
        print()
    
    # Combine matches
    all_matches = exact_matches + confirmed_partials
    
    if not all_matches:
        print("⚠️  No tracks to update!")
        sys.exit(0)
    
    # Update database
    print(f"📝 Ready to update {len(all_matches)} tracks")
    print()
    
    response = input(f"⚠️  Proceed with update? (yes/no): ").strip().lower()
    if response != 'yes':
        print("❌ Cancelled")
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