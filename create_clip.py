import random
from pathlib import Path
from scipy.io import wavfile


def create_clips(song_path, num_clips=3, duration=8):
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
    Path("clips").mkdir(exist_ok=True)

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
        out_path = f"clips/{song_name}_clip{i + 1}_{start_time:.2f}s.wav"
        wavfile.write(out_path, fs, clip)

        print(f"Clip {i + 1}: {start_time:.2f}s to {start_time + duration:.2f}s -> {out_path}")


if __name__ == "__main__":
    create_clips("songs/Shake-Back.wav")