import database
import matplotlib.pyplot as plt
from FFT import getConstellation
import fingerprinting


sample = "songs/test_clip.wav"

# Check sampling rates

fs_clip, _ = wavfile.read(clip)

# Generate constellation points
song_points = getConstellation(song)
sample_points = getConstellation(clip)

# Compare recordings
result = match_clip(song_points, clip_points, fs_song)

if result:
    offset, score = result
    if(score <)
    print(f"Best matching offset: {offset:.2f} seconds")
    print(f"Matching hashes at this offset: {score}")
else:
    print("No matching hashes found")



# points = getConstellation(r"songs\Shake-Back.wav")

# print(f"Total peaks detected: {len(points)}")
# print(points[:20])

# if points:
#     times, frequencies = zip(*points)

#     plt.figure(figsize=(12, 6))
#     plt.scatter(times, frequencies, s=2)

#     plt.title("Audio Fingerprint Constellation Map")
#     plt.xlabel("Time (seconds)")
#     plt.ylabel("Frequency (Hz)")
#     plt.ylim(0, 5000)
#     plt.grid(True)

#     plt.show()