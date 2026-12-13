from collections import defaultdict, Counter


N = 4096
HOP_SIZE = 2048

def generateFingerprints(constellation, fs):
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
    tolerance = 0.1 * fs #seconds
    song_fingerprints = generateFingerprints(song_constellation, fs)
    total_song_fingerprints = len(song_fingerprints)
    clip_fingerprints = generateFingerprints(clip_constellation, fs)

    # Index song fingerprints for fast lookup
    song_index = defaultdict(list)

    for fingerprint, time in song_fingerprints:
        song_index[fingerprint].append(time)

    # Count matching time offsets
    offsets = Counter()

    for fingerprint, clip_time in clip_fingerprints:
        for song_time in song_index.get(fingerprint, []):
            offset = song_time - clip_time #in frames
            add_offset(offsets, offset, tolerance)

    if not offsets:
        return None

    best_offset, count = offsets.most_common(1)[0]
    score = get_match_score(count, total_song_fingerprints)
    # Convert from hop intervals to seconds
    offset_seconds = best_offset * HOP_SIZE / fs

    return score, offset_seconds

# Find the nearest existing offset (in offsets) and increment if within tolerance, otherwise create a new offset
def add_offset(offsets, offset, tolerance):
    tolerance = round(tolerance / HOP_SIZE)
    # offset and tolerance are both in hop intervals (frames), not samples or seconds
    for distance in range(tolerance + 1):
        nearby = [o for o in (offset - distance, offset + distance) if o in offsets]
        if nearby:
            nearest = max(nearby, key=lambda o: offsets[o])   # tie: side with more votes
            weight = 1 - distance / (tolerance + 1)           # trailing
            offsets[nearest] += weight
            return
    offsets[offset] += 1                                      # nothing close: new offset

#returns score = #matches / total fingerprints
def get_match_score(count, total_song_fingerprints):
    MINIMUM_FINGERPRINTS = 600
    if(total_song_fingerprints < MINIMUM_FINGERPRINTS):
        return -1; #not enough data to match
    return count / total_song_fingerprints