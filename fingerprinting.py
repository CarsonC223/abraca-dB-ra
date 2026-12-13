from collections import defaultdict, Counter


N = 4096
HOP_SIZE = 2048

def generateFingerprint(constellation, fs):
    # Convert constellation points into integer frame and frequency indices
    indexed = sorted(
        (round(t * fs / HOP_SIZE), round(f * N / fs))
        for t, f in constellation
    )

    fingerprints = []

    # Loop through each anchor point
    for i, (t1, f1) in enumerate(indexed):
        count = 0

        # Find nearby future points
        for j in range(i + 1, len(indexed)):
            t2, f2 = indexed[j]

            dt = t2 - t1

            # Only pair peaks 2-12 hop intervals apart
            if dt > 12:
                break

            if dt < 2:
                continue

            # Create fingerprint using two frequencies and time difference
            fingerprint = (f1, f2, dt)

            # Store fingerprint and anchor time
            fingerprints.append((fingerprint, t1))

            count += 1

            # Limit to 5 pairs per anchor
            if count >= 5:
                break

    return fingerprints


def match_clip(song_constellation, clip_constellation, fs):

    # Generate fingerprints
    tolerance = 0.
    song_fingerprints = generateFingerprint(song_constellation, fs)
    clip_fingerprints = generateFingerprint(clip_constellation, fs)

    # Index song fingerprints for fast lookup
    song_index = defaultdict(list)

    for fingerprint, time in song_fingerprints:
        song_index[fingerprint].append(time)

    # Count matching time offsets
    offsets = Counter()

    for fingerprint, clip_time in clip_fingerprints:
        for song_time in song_index.get(fingerprint, []):
            offset = song_time - clip_time
            add_offset(offsets, offset, tolerance)

    if not offsets:
        return None

    # Convert from hop intervals to seconds
    offset_seconds = best_offset * HOP_SIZE / fs

    return offset_seconds, count

# Find the nearest existing offset (in offsets) and increment if within tolerance, otherwise create a new offset
def add_offset(offsets, offset, tolerance):


def get_match_score(offsets):
    # Find the offset with the most matches
    best_offset, count = offsets.most_common(1)[0]


    return