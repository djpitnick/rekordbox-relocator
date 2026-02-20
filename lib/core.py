#!/usr/bin/env python3
"""
Core utilities for rekordbox relocator
Metadata extraction, matching logic, file scanning
"""

import os
from difflib import SequenceMatcher

try:
    from mutagen import File as MutagenFile
except ImportError:
    MutagenFile = None

def get_metadata(filepath):
    """Extract artist and title from audio file"""
    if not MutagenFile:
        return None, None
        
    try:
        audio = MutagenFile(filepath)
        if not audio or not hasattr(audio, 'tags'):
            return None, None
        
        artist = title = None
        
        # MP4/M4A tags
        if '©ART' in audio.tags:
            artist = str(audio.tags['©ART'][0])
        if '©nam' in audio.tags:
            title = str(audio.tags['©nam'][0])
        
        # ID3 tags (AIFF, MP3)
        if 'TPE1' in audio.tags:
            artist = str(audio.tags['TPE1'])
        if 'TIT2' in audio.tags:
            title = str(audio.tags['TIT2'])
        
        # Vorbis comments (FLAC, OGG)
        if 'artist' in audio.tags:
            artist = str(audio.tags['artist'][0])
        if 'title' in audio.tags:
            title = str(audio.tags['title'][0])
        
        return artist, title
    except Exception:
        return None, None

def normalize_text(text):
    """Normalize text for matching"""
    if not text:
        return ""
    return text.lower().strip()

def similarity_ratio(a, b):
    """Calculate similarity between two strings (0.0 to 1.0)"""
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()

def extract_main_artist(artist):
    """Extract main artist from collaboration string"""
    if not artist:
        return ""
    # "Artist A, Artist B" -> "Artist A"
    # "Artist ft. Someone" -> "Artist"
    separators = [',', ' ft.', ' ft ', ' feat.', ' feat ', ' featuring ']
    main = artist
    for sep in separators:
        if sep in main:
            main = main.split(sep)[0]
            break
    return main.strip()

def extract_base_title(title):
    """Extract base title without remix/version info"""
    if not title:
        return ""
    # "Track (Original Mix)" -> "Track"
    if '(' in title:
        return title.split('(')[0].strip()
    if '[' in title:
        return title.split('[')[0].strip()
    return title.strip()

def is_exact_match(db_artist, db_title, file_artist, file_title):
    """Check if metadata matches exactly"""
    return (normalize_text(db_artist) == normalize_text(file_artist) and 
            normalize_text(db_title) == normalize_text(file_title))

def is_partial_match(db_artist, db_title, file_artist, file_title, threshold=0.85):
    """Check if metadata matches partially (fuzzy match)"""
    # Compare main artists
    main_db_artist = extract_main_artist(db_artist)
    main_file_artist = extract_main_artist(file_artist)
    artist_sim = similarity_ratio(main_db_artist, main_file_artist)
    
    # Compare base titles
    base_db_title = extract_base_title(db_title)
    base_file_title = extract_base_title(file_title)
    title_sim = similarity_ratio(base_db_title, base_file_title)
    
    return artist_sim >= threshold and title_sim >= threshold

def scan_folder(folder_path, progress_callback=None):
    """
    Scan folder and build metadata index
    
    Args:
        folder_path: Path to scan
        progress_callback: Optional function(current, total, message) for progress updates
    
    Returns:
        dict: {normalized_key: {path, artist, title, filename}}
    """
    supported_formats = ('.mp3', '.m4a', '.aiff', '.aif', '.wav', '.flac', '.ogg')
    file_index = {}
    
    # First pass: count files
    total_files = 0
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            if filename.lower().endswith(supported_formats):
                total_files += 1
    
    # Second pass: process files
    current = 0
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            if filename.lower().endswith(supported_formats):
                current += 1
                filepath = os.path.join(root, filename)
                
                if progress_callback:
                    progress_callback(current, total_files, f"Scanning: {filename}")
                
                artist, title = get_metadata(filepath)
                
                if artist and title:
                    key = f"{normalize_text(artist)}|{normalize_text(title)}"
                    file_index[key] = {
                        'path': filepath,
                        'artist': artist,
                        'title': title,
                        'filename': filename
                    }
    
    return file_index

def match_tracks(db_tracks, file_index, progress_callback=None):
    """
    Match database tracks with files
    
    Args:
        db_tracks: List of (track_id, title, artist, folder_path, filename) tuples
        file_index: Dict from scan_folder()
        progress_callback: Optional function(current, total, message)
    
    Returns:
        tuple: (exact_matches, partial_matches, no_matches)
    """
    exact_matches = []
    partial_matches = []
    no_matches = []
    
    total = len(db_tracks)
    
    for idx, (track_id, db_title, db_artist, folder_path, filename) in enumerate(db_tracks):
        if progress_callback:
            progress_callback(idx + 1, total, f"Matching: {db_artist} - {db_title}")
        
        if not db_artist or not db_title:
            no_matches.append((db_artist or "Unknown", db_title or "Unknown", "Missing metadata"))
            continue
        
        # Try exact match
        exact_key = f"{normalize_text(db_artist)}|{normalize_text(db_title)}"
        
        if exact_key in file_index:
            file_info = file_index[exact_key]
            exact_matches.append({
                'track_id': track_id,
                'db_artist': db_artist,
                'db_title': db_title,
                'file_info': file_info
            })
            continue
        
        # Try partial match
        found_partial = False
        for file_key, file_info in file_index.items():
            if is_partial_match(db_artist, db_title, file_info['artist'], file_info['title']):
                partial_matches.append({
                    'track_id': track_id,
                    'db_artist': db_artist,
                    'db_title': db_title,
                    'file_info': file_info
                })
                found_partial = True
                break
        
        if not found_partial:
            no_matches.append((db_artist, db_title, "No matching file found"))
    
    return exact_matches, partial_matches, no_matches