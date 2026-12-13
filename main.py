import database
import fingerprinting
from scipy.io import wavfile
from FFT import getConstellation

SCORE_THRESHOLD = 100

clip = "songs/test_clip.wav"
fs_clip, _ = wavfile.read(clip)

clip_points = getConstellation(clip)

result = fingerprinting.find_best_match(
    clip_points, SCORE_THRESHOLD, fs_clip
)

if result is None:
    print("No close matches detected")
else:
    songID, score, offset = result
    title, artist, filename = database.get_song(songID)

    print(
        f'Match with "{title}" by {artist}, score: {score} '
        f'(clip starting at {offset:.2f} seconds in {filename})'
    )