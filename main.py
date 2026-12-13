from database import setup_database, store_song
import matplotlib.pyplot as plt
from scipy.io import wavfile
from FFT import fingerprint_song
from hashing import match_clip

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
song_points = fingerprint_song(song)
clip_points = fingerprint_song(clip)

# Compare recordings
result = match_clip(song_points, clip_points, fs_song)

if result:
    offset, matches = result
    
    print(f"Best matching offset: {offset:.2f} seconds")
    print(f"Matching hashes at this offset: {matches}")
else:
    print("No matching hashes found")



# song_points = fingerprint_song(song)
# clip_points = fingerprint_song(clip)

# print(f"Total peaks detected in song: {len(song_points)}")
# print(f"Total peaks detected in clip: {len(clip_points)}")
# print(song_points[:20])

# if song_points:
#     times, frequencies = zip(*song_points)

#     plt.figure(figsize=(12, 6))
#     plt.scatter(times, frequencies, s=2)

#     plt.title("Audio Fingerprint Constellation Map")
#     plt.xlabel("Time (seconds)")
#     plt.ylabel("Frequency (Hz)")
#     plt.ylim(0, 5000)
#     plt.grid(True)

#     plt.show()
