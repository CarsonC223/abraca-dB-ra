import sqlite3
from scipy.io import wavfile
from pathlib import Path
from FFT import getConstellation
import fingerprinting
import os

def setup_database():
    conn = sqlite3.connect("shazam.db")
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            filename TEXT NOT NULL UNIQUE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fingerprint_points (
            song_id INTEGER NOT NULL,
            f1 INTEGER NOT NULL,
            f2 INTEGER NOT NULL,
            dt INTEGER NOT NULL,
            T INTEGER NOT NULL,
            FOREIGN KEY (song_id) REFERENCES songs(id)
        )
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_points_song
        ON fingerprint_points(song_id)
    """)

    conn.commit()
    conn.close()

def get_song(song_id):
    conn = sqlite3.connect("shazam.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title, artist, filename
        FROM songs
        WHERE id = ?
    """, (song_id,))
    
    song = cursor.fetchone()
    conn.close()
    
    return song


def get_fingerprints_from_songID(song_id):
    conn = sqlite3.connect("shazam.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT f1, f2, dt, T
        FROM fingerprint_points
        WHERE song_id = ?
    """, (song_id,))

    rows = cursor.fetchall()

    fingerprints = []

    for f1, f2, dt, T in rows:
        fingerprints.append(((f1, f2, dt), T))
    conn.close()
    return fingerprints


def store_song(filename):
    # Generate constellation points
    fs, _ = wavfile.read(filename)
    constellation = getConstellation(filename)
    points = fingerprinting.generateFingerprints(constellation, fs)

    # Get song title from filename
    artist, title = os.path.basename(filename).removesuffix(".wav").replace("-", " ").split("_", 1)

    conn = sqlite3.connect("shazam.db")
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        with conn:
            cursor = conn.cursor()

            # Add song to songs table
            cursor.execute(
                "INSERT INTO songs (artist, title, filename) VALUES (?, ?, ?)",
                (artist, title, filename)
            )

            # Get the ID of the newly added song
            song_id = cursor.lastrowid

            # Associate all points with this song
            data = [
                (song_id, f1, f2, dt, T)
                for (f1, f2, dt), T in points
            ]

            # Insert all points at once
            cursor.executemany(
                """
                INSERT INTO fingerprint_points
                (song_id, f1, f2, dt, T)
                VALUES (?, ?, ?, ?, ?)
                """,
                data
            )

        print(f"Stored {title}: {len(points)} points")

    finally:
        conn.close()


def get_songs():
    conn = sqlite3.connect("shazam.db")
    try:
        rows = conn.execute("SELECT id FROM songs ORDER BY id").fetchall()
        songs = [row[0] for row in rows]
    finally:
        conn.close()
    return songs
    
#returns (songID, score, offset) of best match or None if all scores are below threshold
def find_best_match(sample_constellation, fs):
    scores = {}
    songs = get_songs()
    sample_fingerprints = fingerprinting.generateFingerprints(sample_constellation, fs)
    for song in songs:
        result = fingerprinting.match_clip(get_fingerprints_from_songID(song), sample_fingerprints, fs) # songID -> (score, best_offset)
        if(result is not None):
            scores[song] = result

    #find highest score
    if not scores:
        return None

    closest_match = max(scores, key = lambda song: scores[song][0]) #get songID of max(score)
    score, offset = scores[closest_match]
    
    return closest_match, score, offset

def song_exists(filename):
    conn = sqlite3.connect("shazam.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM songs
        WHERE filename = ?
    """, (filename,))

    song = cursor.fetchone()
    conn.close()

    return song is not None