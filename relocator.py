#!/usr/bin/env python3
"""
Rekordbox Relocator CLI by @djpitnick
Relocate rekordbox tracks to new folder while preserving hot cues, loops, and playlists
"""

import os
import sys
import argparse

# Import from lib
from lib.core import (
    scan_folder,
    match_tracks,
    is_exact_match,
    is_partial_match
)
from lib.database import (
    decrypt_database,
    encrypt_database,
    get_tracks_from_folder,
    update_tracks,
    verify_prerequisites,
    DB_DECRYPTED
)

def confirm_partial_match(db_artist, db_title, file_artist, file_title):
    """Ask user to confirm partial match"""
    print("\n" + "="*70)
    print("⚠️  PARTIAL MATCH FOUND:")
    print(f"  Database: {db_artist} - {db_title}")
    print(f"  New file: {file_artist} - {file_title}")
    print("="*70)
    
    while True:
        response = input("Update this track? (y/n/a=yes to all/s=skip all): ").strip().lower()
        if response in ['y', 'n', 'a', 's']:
            return response
        print("Invalid input. Please enter y, n, a, or s")

def main():
    parser = argparse.ArgumentParser(
        description='Relocate rekordbox tracks to new folder while preserving cues and playlists'
    )
    parser.add_argument('--current-folder', required=True, help='Current folder path in rekordbox')
    parser.add_argument('--new-folder', required=True, help='New folder path with relocated files')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without updating')
    
    args = parser.parse_args()
    
    current_folder = os.path.abspath(os.path.expanduser(args.current_folder))
    new_folder = os.path.abspath(os.path.expanduser(args.new_folder))
    
    print("="*70)
    print("🎵 Rekordbox Relocator by @djpitnick")
    print("="*70)
    
    # Validate folders
    if not os.path.exists(current_folder):
        print(f"❌ Current folder not found: {current_folder}")
        sys.exit(1)
    
    if not os.path.exists(new_folder):
        print(f"❌ New folder not found: {new_folder}")
        sys.exit(1)
    
    # Check prerequisites
    print("\n🔍 Checking prerequisites...")
    success, error = verify_prerequisites()
    if not success:
        print(f"❌ {error}")
        sys.exit(1)
    print("✅ All prerequisites met")
    
    # Decrypt database
    print("\n🔓 Decrypting rekordbox database...")
    if not decrypt_database():
        print("❌ Failed to decrypt database. The encryption key may be incorrect.")
        print("Run the key extraction tool first: ./extract_key.sh")
        sys.exit(1)
    print("✅ Database decrypted")
    
    # Scan new folder
    print(f"\n📂 Scanning files in: {new_folder}")
    file_index = scan_folder(new_folder, progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}"))
    
    if not file_index:
        print("\n❌ No files with metadata found in new folder")
        sys.exit(1)
    
    print(f"\n✅ Found {len(file_index)} files with metadata")
    
    # Get tracks from current folder
    print(f"\n📊 Reading tracks from rekordbox database...")
    db_tracks = get_tracks_from_folder(current_folder)
    
    if not db_tracks:
        print("\n❌ No tracks found in current folder in rekordbox")
        sys.exit(1)
    
    print(f"✅ Found {len(db_tracks)} tracks in current folder")
    
    # Match tracks
    print("\n🔍 Matching tracks...")
    exact_matches, partial_matches, no_matches = match_tracks(
        db_tracks, 
        file_index,
        progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}")
    )
    
    # Show summary
    print("\n" + "="*70)
    print("📊 MATCHING SUMMARY:")
    print(f"  ✅ Exact matches: {len(exact_matches)}")
    print(f"  ⚠️  Partial matches: {len(partial_matches)}")
    print(f"  ❌ No matches: {len(no_matches)}")
    print("="*70)
    
    # Show exact matches
    if exact_matches:
        print("\n✅ EXACT MATCHES (will auto-update):")
        for match in exact_matches[:10]:
            print(f"  ✓ {match['db_artist']} - {match['db_title']}")
        if len(exact_matches) > 10:
            print(f"  ... and {len(exact_matches) - 10} more")
    
    # Handle partial matches interactively
    confirmed_partials = []
    if partial_matches:
        print(f"\n⚠️  Found {len(partial_matches)} partial matches")
        print("These require your confirmation:")
        
        auto_confirm = False
        skip_all = False
        
        for match in partial_matches:
            if skip_all:
                break
            
            if not auto_confirm:
                response = confirm_partial_match(
                    match['db_artist'], 
                    match['db_title'],
                    match['file_info']['artist'],
                    match['file_info']['title']
                )
                
                if response == 'y':
                    confirmed_partials.append(match)
                elif response == 'a':
                    confirmed_partials.append(match)
                    auto_confirm = True
                elif response == 's':
                    skip_all = True
            else:
                confirmed_partials.append(match)
        
        print(f"\n✅ Confirmed {len(confirmed_partials)} partial matches")
    
    # Combine all matches
    all_matches = exact_matches + confirmed_partials
    
    if not all_matches:
        print("\n⚠️  No tracks to update!")
        sys.exit(0)
    
    # Show what will be updated
    print(f"\n📝 Ready to update {len(all_matches)} tracks")
    
    if args.dry_run:
        print("\n🔍 DRY RUN MODE - No changes will be made")
        for match in all_matches[:5]:
            print(f"  Would update: {match['db_artist']} - {match['db_title']}")
            print(f"    → {match['file_info']['path']}")
        if len(all_matches) > 5:
            print(f"  ... and {len(all_matches) - 5} more")
        sys.exit(0)
    
    # Final confirmation
    response = input(f"\n⚠️  Update {len(all_matches)} tracks in rekordbox? (yes/no): ").strip().lower()
    if response != 'yes':
        print("❌ Cancelled")
        sys.exit(0)
    
    # Update database
    print("\n🔄 Updating database...")
    updated = update_tracks(
        all_matches,
        progress_callback=lambda c, t, m: print(f"  [{c}/{t}] {m}")
    )
    
    print(f"\n✅ Successfully updated {updated} tracks!")
    
    # Re-encrypt database
    print("\n🔐 Re-encrypting database...")
    if not encrypt_database():
        print("❌ Failed to re-encrypt database!")
        print("Your database backup is at: ~/Library/Pioneer/rekordbox/master.db.old")
        sys.exit(1)
    
    print("✅ Database re-encrypted successfully!")
    
    # Final instructions
    print("\n" + "="*70)
    print("🎉 ALL DONE!")
    print("="*70)
    print("\n📋 Next steps:")
    print("  1. Open rekordbox")
    print("  2. Select all relocated tracks")
    print("  3. Right-click → Analyze")
    print("  4. Wait for analysis to complete")
    print("\n💡 Your hot cues, loops, and playlists are preserved!")
    print("="*70)

if __name__ == "__main__":
    main()