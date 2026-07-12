import sqlite3
from unittest.mock import patch

import pytest

import lib.database as database
from lib.core import (
    extract_base_title,
    extract_main_artist,
    is_exact_match,
    is_partial_match,
    match_tracks,
    normalize_text,
    scan_folder,
    similarity_ratio,
)


@pytest.fixture
def decrypted_db(tmp_path, monkeypatch):
    db_path = tmp_path / "master_decrypted.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE djmdArtist (ID INTEGER PRIMARY KEY, Name TEXT)")
    cursor.execute(
        """
        CREATE TABLE djmdContent (
            ID INTEGER PRIMARY KEY,
            Title TEXT,
            ArtistID INTEGER,
            FolderPath TEXT,
            FileNameL TEXT,
            FileNameS TEXT,
            Analysed INTEGER,
            AnalysisDataPath TEXT,
            rb_data_status INTEGER,
            rb_local_data_status INTEGER
        )
        """
    )
    cursor.execute("INSERT INTO djmdArtist VALUES (1, 'Daft Punk')")
    cursor.execute(
        """
        INSERT INTO djmdContent VALUES
        (1, 'Around the World', 1, '/old/music', 'around.mp3', '', 1, 'analysis', 1, 1)
        """
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_DECRYPTED", str(db_path))
    return str(db_path)


def test_normalize_text_strips_and_lowercases():
    assert normalize_text("  Artist Name  ") == "artist name"


def test_extract_main_artist_handles_featuring():
    assert extract_main_artist("Artist feat. Guest") == "Artist"
    assert extract_main_artist("Artist, Guest") == "Artist"


def test_extract_base_title_removes_version_suffix():
    assert extract_base_title("Track (Original Mix)") == "Track"
    assert extract_base_title("Track [Remix]") == "Track"


def test_similarity_ratio_is_case_insensitive():
    assert similarity_ratio("Artist", "artist") == 1.0


def test_is_exact_match():
    assert is_exact_match("Artist", "Title", "artist", "title") is True
    assert is_exact_match("Artist", "Title", "Other", "title") is False


def test_is_partial_match_accepts_similar_metadata():
    assert is_partial_match(
        "Daft Punk",
        "Around the World (Radio Edit)",
        "Daft Punk",
        "Around the World (Extended Mix)",
    ) is True


def test_scan_folder_indexes_files_with_metadata(tmp_path):
    (tmp_path / "track.mp3").write_bytes(b"fake")

    with patch("lib.core.get_metadata", return_value=("Artist", "Title")):
        file_index = scan_folder(str(tmp_path))

    assert file_index["artist|title"]["artist"] == "Artist"
    assert file_index["artist|title"]["filename"] == "track.mp3"


def test_match_tracks_finds_exact_and_partial_matches():
    db_tracks = [
        (1, "Exact Title", "Exact Artist", "/old", "exact.mp3"),
        (2, "Partial Title (Mix)", "Partial Artist", "/old", "partial.mp3"),
        (3, "Missing Title", "Missing Artist", "/old", "missing.mp3"),
    ]
    file_index = {
        "exact artist|exact title": {
            "path": "/new/exact.mp3",
            "artist": "Exact Artist",
            "title": "Exact Title",
            "filename": "exact.mp3",
        },
        "partial artist|partial title (club mix)": {
            "path": "/new/partial.mp3",
            "artist": "Partial Artist",
            "title": "Partial Title (Club Mix)",
            "filename": "partial.mp3",
        },
    }

    exact, partial, no_match = match_tracks(db_tracks, file_index)

    assert len(exact) == 1
    assert exact[0]["track_id"] == 1
    assert len(partial) == 1
    assert partial[0]["track_id"] == 2
    assert len(no_match) == 1


def test_get_tracks_from_folder(decrypted_db):
    tracks = database.get_tracks_from_folder("/old")

    assert len(tracks) == 1
    assert tracks[0][1] == "Around the World"
    assert tracks[0][2] == "Daft Punk"


def test_update_tracks_updates_paths_and_resets_analysis(decrypted_db):
    matches = [
        {
            "track_id": 1,
            "db_artist": "Daft Punk",
            "db_title": "Around the World",
            "file_info": {
                "path": "/new/music/around.mp3",
                "filename": "around.mp3",
            },
        }
    ]

    updated = database.update_tracks(matches)

    conn = sqlite3.connect(decrypted_db)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT FolderPath, FileNameL, Analysed, AnalysisDataPath
        FROM djmdContent WHERE ID = 1
        """
    )
    folder_path, filename, analysed, analysis_path = cursor.fetchone()
    conn.close()

    assert updated == 1
    assert folder_path == "/new/music/around.mp3"
    assert filename == "around.mp3"
    assert analysed == 0
    assert analysis_path == ""


def test_get_database_key_prefers_key_file(tmp_path, monkeypatch):
    key_file = tmp_path / "rekordbox_key"
    key_file.write_text("custom-key\n")
    monkeypatch.setattr(database, "KEY_FILE", str(key_file))

    assert database.get_database_key() == "custom-key"


def test_get_database_key_falls_back_to_universal_key(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "KEY_FILE", str(tmp_path / "missing-key"))

    assert database.get_database_key() == database.UNIVERSAL_KEY
