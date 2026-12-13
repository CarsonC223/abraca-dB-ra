from database import setup_database, store_song
import matplotlib.pyplot as plt
from FFT import getConstellation
import fingerprinting

# def main():
#     setup_database()
#     store_song("songs/audio.wav")

# if __name__ == "__main__":
#     main()

song = "songs/audio.wav"
clip = "songs/test_clip.wav"

# Check sampling rates
fs_song, _ = wavfile.read(song)
fs_clip, _ = wavfile.read(clip)

if fs_song != fs_clip:
    raise ValueError("Audio files must have the same sample rate")

# Generate constellation points
song_points = getConstellation(song)
clip_points = getConstellation(clip)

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