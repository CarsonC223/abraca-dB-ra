import database
import fingerprinting
from scipy.io import wavfile
from FFT import getConstellation
from pathlib import Path

SCORE_THRESHOLD = 0.5

#clip = str(next(Path("clips").glob("Kodak-Black_Shake-Back_clip3_166.52s.wav")))
clip = "clips/GIVEON_KEEPER_clip3_189.60s.wav"
fs_clip, _ = wavfile.read(clip)

clip_points = getConstellation(clip)

result = database.find_best_match(clip_points, fs_clip)

if result is None:
    print("No close matches detected")
else:
    songID, score, offset = result
    if(score < SCORE_THRESHOLD):
       print("No close matches detected") 
    else:
        title, artist, filename = database.get_song(songID)

        print(
            f'Match with "{title}" by {artist}, score: {score} '
            f'(clip starting at {offset:.2f} seconds in {filename})'
        )