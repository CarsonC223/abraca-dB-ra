import sqlite3
from pathlib import Path
import FFT
import fingerprinting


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

#TODO: change database to store fingerprints instead of peaks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fingerprint_points ( 
            song_id INTEGER NOT NULL,
            time REAL NOT NULL,
            frequency REAL NOT NULL,
            FOREIGN KEY (song_id) REFERENCES songs(id)
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_points_song
        ON fingerprint_points(song_id)
    """)

    conn.commit()
    conn.close()


def store_song(filename):
    # Generate constellation points
    points = getConstellation(filename)

    # Get song title from filename
    title = Path(filename).stem

    conn = sqlite3.connect("shazam.db")
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        with conn:
            cursor = conn.cursor()

            # Add song to songs table
            cursor.execute(
                "INSERT INTO songs (title, filename) VALUES (?, ?)",
                (title, filename)
            )

            # Get the ID of the newly added song
            song_id = cursor.lastrowid

            # Associate all points with this song
            data = [
                (song_id, time, frequency)
                for time, frequency in points
            ]

            # Insert all points at once
            cursor.executemany(
                """
                INSERT INTO fingerprint_points
                (song_id, time, frequency)
                VALUES (?, ?, ?)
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

def get_fingerprints_from_song():
    conn = sqlite3.connect("shazam.db")
    try:
        rows = conn.execute("SELECT fingerprints FROM songs ORDER BY id").fetchall() #TODO: fix once fingerprints are added
        fingerprints = [row[0] for row in rows]
    finally:
        conn.close()
    return fingerprints;
    
#returns (songID, offset) of best match or None if all scores are below threshold
def find_best_match(sample_fingerprints, score_threshold, fs):
    scores = {}
    songs = get_songs()
    for song in songs:
        result = match_clip(get_fingerprints_from_song(song), sample_fingerprints, fs) # songID -> (score, best_offset)
        if(result is not None):
            score[song] = result

    closest_match = max(scores, key = lambda song: scores[song][0]) #get songID of max(score)
    score, offset = scores[closest_match]

    if(score < score_threshold):
        return None
    
    return closest_match, offset