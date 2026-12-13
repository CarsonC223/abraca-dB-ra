import random
from pathlib import Path
from scipy.io import wavfile

SONGS_FOLDER = Path("songs")
CLIPS_FOLDER = Path("clips")
NUM_CLIPS = 3
DURATION = 8  # seconds


def create_clips(song_path, num_clips=NUM_CLIPS, duration=DURATION):
    # Read the song
    fs, audio = wavfile.read(song_path)

    # Song length in seconds
    song_length = len(audio) / fs

    # Error if the song is too short for all the clips
    if song_length < num_clips * duration:
        raise ValueError(
            f"Song is only {song_length:.2f} s long, but "
            f"{num_clips} clips of {duration} s need {num_clips * duration} s."
        )

    # Make the clips folder if it doesn't exist
    CLIPS_FOLDER.mkdir(exist_ok=True)

    # Split the song into equal sections (one clip per section)
    section_length = song_length / num_clips
    song_name = Path(song_path).stem

    for i in range(num_clips):
        # Pick a random start inside this section,
        # leaving room so the clip ends before the section ends
        section_start = i * section_length
        latest_start = section_start + section_length - duration
        start_time = random.uniform(section_start, latest_start)

        # Convert seconds into sample positions
        start = int(start_time * fs)
        end = start + int(duration * fs)

        # Cut and save the clip
        clip = audio[start:end]
        out_path = CLIPS_FOLDER / f"{song_name}_clip{i + 1}_{start_time:.2f}s.wav"
        wavfile.write(out_path, fs, clip)

        print(f"  Clip {i + 1}: {start_time:.2f}s to {start_time + duration:.2f}s -> {out_path}")


def existing_clips(song_name):
    # All clips already made for this song, e.g. clips/Shake-Back_clip1_29.00s.wav
    return list(CLIPS_FOLDER.glob(f"{song_name}_clip*.wav"))


def create_clips_for_new_songs():
    made, skipped, failed = 0, 0, 0

    for song in sorted(SONGS_FOLDER.glob("*.wav")):
        old_clips = existing_clips(song.stem)

        # Already has all its clips -> leave it alone
        if len(old_clips) >= NUM_CLIPS:
            print(f"Skipping {song.name} (already has {len(old_clips)} clips)")
            skipped += 1
            continue

        # Has only some clips (e.g. the program stopped halfway)
        # -> remove those few and make a fresh set of 3
        for clip in old_clips:
            clip.unlink()

        print(f"Making clips for {song.name}")
        try:
            create_clips(song)
            made += 1
        except ValueError as error:
            print(f"  Could not make clips: {error}")
            failed += 1

    print(f"\nDone. New songs clipped: {made}, already done: {skipped}, too short: {failed}")


if __name__ == "__main__":
    create_clips_for_new_songs()


# ---------------------------------------------------------------------
# HOW THIS WORKS
#
# - Looks at every .wav file in the songs/ folder.
# - If a song already has 3 clips in clips/, it is skipped.
# - If a song has no clips yet (a new song), 3 random 8-second clips are
#   made from the beginning, middle and end of the song.
# - If a song has only 1 or 2 clips, those are removed and a fresh set
#   of 3 is made.
# - Songs shorter than 24 seconds (3 clips x 8 s) are reported and skipped.
#
# So: add new songs to songs/ any time and run the command again.
# Only the new songs get clips.
#
# To make clips for all new songs, run this in the terminal
# (from the abraca-dB-ra folder):
#
#     py create_clip.py
#
# To redo the clips for one song, delete its clips from clips/
# and run the command again.
# ---------------------------------------------------------------------