from pathlib import Path

import database

# ---------------------------------
# Preprocessor: fingerprint every song in SONGS_FOLDER and store it
# ---------------------------------
# database.store_song(filename) does the work for each song:
#     generates its fingerprints, reads the artist and title from the
#     filename, and stores the song and its fingerprints.
#
# Song files are named Artist-Name_Song-Name.wav
#     "_" separates the artist from the song, "-" stands for a space
#     e.g. Daft-Punk_One-More-Time.wav -> artist "Daft Punk", title "One More Time"

SONGS_FOLDER = "songs"
NOT_SONGS = ["audio.wav"]   # test tone, not a real song


def get_song_files(folder):
    song_files = []

    for path in sorted(Path(folder).glob("*.wav")):
        # Skip samples (query clips) and anything that isn't a real song
        if path.name.startswith("sample_") or path.name in NOT_SONGS:
            continue
        song_files.append(path)

    return song_files


def main():
    database.setup_database()

    song_files = get_song_files(SONGS_FOLDER)
    print(f"Found {len(song_files)} song(s) in {SONGS_FOLDER}/")

    for path in song_files:
        # Check filename format
        if "_" not in path.stem:
            print(f"Skipping {path.name}: invalid filename")
            continue

        # Check if song is already in database
        if database.song_exists(path.as_posix()):
            print(f"Skipping {path.name}: already stored")
            continue

        # Fingerprint and store song
        print(f"Processing {path.name}...")
        database.store_song(path.as_posix())


if __name__ == "__main__":
    main()