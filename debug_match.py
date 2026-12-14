import sys
from scipy.io import wavfile

import database
import fingerprinting
from FFT import getConstellation


SCORE_THRESHOLD = 0.1
# Which clip to test (default: the GIVEON clip), or pass one in:
#   py debug_match.py clips/Kodak-Black_Shake-Back_clip1_32.52s.wav
clip = sys.argv[1] if len(sys.argv) > 1 else "clips/GIVEON_KEEPER_clip3_189.60s.wav"

fs, _ = wavfile.read(clip)
clip_fingerprints = fingerprinting.generateFingerprints(getConstellation(clip), fs)
print(f"Clip: {clip}  ({len(clip_fingerprints)} fingerprints)\n")

# Score the clip against EVERY song, not just the best one
rows = []
for song_id in database.get_songs():
    title, artist, filename = database.get_song(song_id)
    song_fingerprints = database.get_fingerprints_from_songID(song_id)
    result = fingerprinting.match_clip(song_fingerprints, clip_fingerprints, fs)
    score, offset = result if result else (0.0, 0.0)
    rows.append((score, offset, artist, title))

rows.sort(reverse=True)

if(rows[0][0] < SCORE_THRESHOLD):
    print("\nNo close matches detected")
else:
    print(f"\nBest match: {rows[0][2]} - {rows[0][3]}, score: {rows[0][0]:.3f}, offset: {rows[0][1]:.2f}s")

print("-------------------------------------")

# Show the top 5, best first
print(" score   offset    song")
for score, offset, artist, title in rows[:5]:
    print(f"{score:6.3f}  {offset:7.2f}s   {artist} - {title}")
print("-------------------------------------\n\n")