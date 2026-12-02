
from scipy.io import wavfile

# Read original song
fs, audio = wavfile.read("songs/Shake-Back.wav")

# Choose section to extract (in seconds)
start_time = 60
duration = 8

# Convert seconds into sample indices
start = int(start_time * fs)
end = int((start_time + duration) * fs)

# Extract audio section
clip = audio[start:end]

# Save as a new WAV file
wavfile.write("songs/test_clip.wav", fs, clip)

print("Clip created!")
