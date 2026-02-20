#!/usr/bin/env python3
"""
Database operations for rekordbox relocator
Encryption, decryption, queries, updates
"""

import os
import sqlite3
import shutil
import subprocess
from datetime import datetime

# Paths
DB_PATH = os.path.expanduser("~/Library/Pioneer/rekordbox/master.db")
DB_DECRYPTED = os.path.expanduser("~/Library/Pioneer/rekordbox/master_decrypted.db")
KEY_FILE = os.path.expanduser("~/.rekordbox_key")

# Universal key (works for most rekordbox 7.x installations)
UNIVERSAL_KEY = "402fd482c38817c35ffa8ffb8c7d93143b749e7d315df7a81732a1ff43608497"

def get_database_key():
    """Get encryption key (from file or universal)"""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'r') as f:
            key = f.read().strip()
            if key:
                return key
    return UNIVERSAL_KEY

def decrypt_database(key=None):
    """
    Decrypt rekordbox database
    
    Args:
        key: Encryption key (uses get_database_key() if None)
    
    Returns:
        bool: True if successful
    """
    if key is None:
        key = get_database_key()
    
    if os.path.exists(DB_DECRYPTED):
        os.remove(DB_DECRYPTED)
    
    result = subprocess.run([
        'sqlcipher', DB_PATH,
        f'PRAGMA key = "{key}"; ATTACH DATABASE \'{DB_DECRYPTED}\' AS plaintext KEY \'\'; SELECT sqlcipher_export(\'plaintext\'); DETACH DATABASE plaintext;'
    ], capture_output=True, text=True)
    
    if result.returncode != 0 or not os.path.exists(DB_DECRYPTED):
        return False
    
    # Verify decryption worked
    try:
        conn = sqlite3.connect(DB_DECRYPTED)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM djmdContent")
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0
    except:
        return False

def encrypt_database(key=None):
    """
    Re-encrypt rekordbox database
    
    Args:
        key: Encryption key (uses get_database_key() if None)
    
    Returns:
        bool: True if successful
    """
    if key is None:
        key = get_database_key()
    
    # Backup current encrypted db
    backup_path = DB_PATH + f".backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(DB_PATH, backup_path)
    
    # Move current to .old
    old_path = DB_PATH + ".old"
    if os.path.exists(old_path):
        os.remove(old_path)
    shutil.move(DB_PATH, old_path)
    
    # Re-encrypt
    result = subprocess.run([
        'sqlcipher', DB_DECRYPTED,
        f'ATTACH DATABASE \'{DB_PATH}\' AS encrypted KEY "{key}"; SELECT sqlcipher_export(\'encrypted\'); DETACH DATABASE encrypted;'
    ], capture_output=True, text=True)
    
    # Verify
    if os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 1000:
        return True
    else:
        # Restore backup if failed
        shutil.move(old_path, DB_PATH)
        return False

def get_tracks_from_folder(folder_path):
    """
    Get all tracks from rekordbox database in specified folder
    
    Args:
        folder_path: Folder path to filter tracks
    
    Returns:
        list: [(track_id, title, artist, folder_path, filename), ...]
    """
    conn = sqlite3.connect(DB_DECRYPTED)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT c.ID, c.Title, a.Name as Artist, c.FolderPath, c.FileNameL
        FROM djmdContent c
        LEFT JOIN djmdArtist a ON c.ArtistID = a.ID
        WHERE c.FolderPath LIKE ?
    """, (f"{folder_path}%",))
    
    tracks = cursor.fetchall()
    conn.close()
    
    return tracks

def update_tracks(matches, progress_callback=None):
    """
    Update tracks in database with new paths and reset analysis
    
    Args:
        matches: List of match dicts with track_id and file_info
        progress_callback: Optional function(current, total, message)
    
    Returns:
        int: Number of tracks updated
    """
    conn = sqlite3.connect(DB_DECRYPTED)
    cursor = conn.cursor()
    
    total = len(matches)
    updated = 0
    
    for idx, match in enumerate(matches):
        if progress_callback:
            progress_callback(idx + 1, total, f"Updating: {match['db_artist']} - {match['db_title']}")
        
        full_path = match['file_info']['path']
        filename = match['file_info']['filename']
        
        cursor.execute("""
            UPDATE djmdContent
            SET FolderPath = ?,
                FileNameL = ?,
                FileNameS = '',
                Analysed = 0,
                AnalysisDataPath = '',
                rb_data_status = 0,
                rb_local_data_status = 0
            WHERE ID = ?
        """, (full_path, filename, match['track_id']))
        
        updated += 1
    
    conn.commit()
    conn.close()
    
    return updated

def check_rekordbox_running():
    """
    Check if rekordbox is currently running
    
    Returns:
        bool: True if running
    """
    result = subprocess.run(['pgrep', '-x', 'rekordbox'], capture_output=True)
    return result.returncode == 0

def verify_prerequisites():
    """
    Verify all prerequisites are met
    
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    # Check sqlcipher
    if subprocess.run(['which', 'sqlcipher'], capture_output=True).returncode != 0:
        return False, "sqlcipher is not installed. Install with: brew install sqlcipher"
    
    # Check database exists
    if not os.path.exists(DB_PATH):
        return False, f"rekordbox database not found at: {DB_PATH}"
    
    # Check rekordbox not running
    if check_rekordbox_running():
        return False, "rekordbox is currently running. Please close it first."
    
    return True, None