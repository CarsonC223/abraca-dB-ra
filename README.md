# 🎵 Abraca-dB-ra: A Mini Shazam

**Fourier Transform Song Analysis (FTSA)**: a Fall 2026 ECE 2700 Signals and Systems project at UVA.

Play a short audio clip, and the program tries to guess which song it came from, just like the Shazam app. It works by looking at the **frequencies** in the music (using the Fast Fourier Transform) and turning them into **fingerprints** that can be matched.

**Team:** Carson Carter · Muhammad Hussain · Trip Taylor · Taixi Wang

---

## 📖 Table of Contents
1. [The Idea in One Minute](#-the-idea-in-one-minute)
2. [How It Works (Step by Step)](#-how-it-works-step-by-step)
3. [Key Terms](#-key-terms)
4. [Project Structure](#-project-structure)
5. [What Each File Does](#-what-each-file-does)
6. [Setup](#-setup)
7. [How to Run](#-how-to-run)
8. [Important Settings](#-important-settings)
9. [Database Layout](#-database-layout)
10. [Project Status](#-project-status)

---

## 💡 The Idea in One Minute

To a computer, a song is just a long list of numbers: how loud the sound is at each instant. Comparing those raw numbers doesn't work, because a clip recorded in a noisy room, or at a different volume, gives completely different numbers.

What **doesn't** change much is *which pitches are loudest, and when*. So we:

1. Chop the song into tiny slices.
2. Use the **FFT** to find which frequencies are in each slice.
3. Keep only the **loudest frequencies (peaks)**.
4. Pair nearby peaks into **fingerprints**.
5. Compare the fingerprints of a mystery clip against the fingerprints of known songs.

```
song.wav ──► slice ──► FFT ──► peaks ──► fingerprints ──► match!
```

---

## 🔍 How It Works (Step by Step)

### Phase 1: Preprocessing (done once for every known song)

**1. Slice the song.**
The song is cut into short overlapping windows of 4096 samples (≈ 0.093 s each). Each new window starts 2048 samples (≈ 0.046 s) after the previous one, so neighboring windows overlap by half.

**2. Smooth the edges.**
Each slice is multiplied by a **Hann window**, a hill-shaped curve that fades the edges to zero. Chopping sound abruptly creates fake frequencies; fading the edges prevents that.

**3. Run the FFT.**
The Fast Fourier Transform turns each slice from *"loudness over time"* into *"how much of each frequency"*. Stacking the results of all slices side by side gives a **spectrogram** (time on the x-axis, frequency on the y-axis).

**4. Pick the peaks.**
From each slice, only the **5 strongest frequency peaks** are kept, saved as `(time, frequency)` points. Plotted together, these points look like stars in the sky, so they're called a **constellation map**.

**5. Make fingerprints.**
A single peak isn't unique (lots of songs have a loud 440 Hz somewhere). A **pair** of peaks is much more unique, so each peak (the *anchor*) is paired with up to 5 peaks that come slightly later:

```
fingerprint = (frequency 1, frequency 2, time gap)
```

**6. Store everything** in a database, tagged with which song it came from and when.

### Phase 2: Matching (done for a mystery clip)

**1.** Run the exact same steps on the short clip to get its fingerprints.

**2.** Look up each clip fingerprint in the song's fingerprints.

**3.** For every match, compute the **offset**:
```
offset = time in song − time in clip
```

**4.** Count votes for each offset. If the clip really came from 60 s into the song, **all true matches give the same offset (≈ 60 s)**, while random coincidences give scattered offsets. The offset with the most votes tells us *where* the clip is from, and the vote count tells us *how confident* the match is.

---

## 📚 Key Terms

| Term | Simple meaning | Value in this project |
|---|---|---|
| **Sample** | One measurement of the sound wave | one number in the `.wav` file |
| **Sample rate** (`fs`) | How many samples are taken per second | usually 44,100 |
| **Frequency** | How fast the sound wiggles (pitch), in Hz | e.g. the note A = 440 Hz |
| **N** | Number of samples in one slice | 4096 |
| **Hop size** | How far the window slides each step | 2048 |
| **Bin** (`k`) | One "bucket" of the FFT output | width = fs / N ≈ 10.77 Hz |
| **FFT** | A fast way to compute the DFT (find the frequencies in a slice) | hand-written in `FFT.py` |
| **Spectrogram** | Picture of frequency vs. time | all FFT slices side by side |
| **Peak** | A frequency that is much louder than its neighbors | top 5 per slice |
| **Constellation** | List of all `(time, frequency)` peaks of a song | output of `getConstellation()` |
| **Fingerprint / hash** | A pair of peaks: `(f1, f2, time gap)` | made in `hashing.py` |

**Handy conversions:**
```
frequency (Hz) = bin × fs / N
bin            = frequency × N / fs
time (s)       = sample position / fs
```

---

## 🗂 Project Structure

```
abraca-dB-ra/
├── songs/              # full songs (.wav), e.g. Shake-Back.wav
├── clips/              # 8-second test clips made by create_clip.py (not uploaded to GitHub)
├── FFT.py              # FFT + peak finding → constellation map
├── hashing.py          # peaks → fingerprints, and clip matching
├── database.py         # saves songs and peaks into shazam.db
├── create_clip.py      # makes 3 random test clips for every new song
├── main.py             # current test script: plots a song's constellation
├── shazam.db           # SQLite database file
└── sqlite_test.py      # practice file for learning SQLite (not used)
```

---

## 🧩 What Each File Does

### `FFT.py`: from sound to peaks
| Function | What it does |
|---|---|
| `FFT(P)` | Hand-written recursive FFT. Splits the samples into even and odd halves, transforms each half, and combines them. Input length must be a power of 2. |
| `prepare_samples(audio, start, N)` | Grabs one slice of `N` samples, pads it with zeros if it's too short, and applies the Hann window. |
| `getPeaks(magnitudes)` | Finds the strongest frequency peaks in one slice (top 5, must stand out by at least 5% of the largest peak). |
| `getConstellation(filename)` | Runs everything on a whole song and returns a list of `(time, frequency)` peaks. |

### `hashing.py`: from peaks to fingerprints and matches
| Function | What it does |
|---|---|
| `generate_hashes(points, fs)` | Converts peaks to whole-number slice/bin indices, then pairs each anchor with up to 5 later peaks that are 2–12 slices away. Returns `((f1, f2, dt), anchor_time)`. |
| `match_clip(song_points, clip_points, fs)` | Compares a clip with **one** song using offset voting. Returns `(offset_in_seconds, vote_count)`, or `None` if nothing matched. |

### `database.py`: saving to the database
| Function | What it does |
|---|---|
| `setup_database()` | Creates the `songs` and `fingerprint_points` tables in `shazam.db` (if they don't already exist). |
| `store_song(filename)` | Gets a song's constellation and saves the song plus all its peaks to the database. |

### `create_clip.py`: making test clips
| Function | What it does |
|---|---|
| `create_clips(song_path)` | Splits a song into 3 equal sections and cuts one random 8-second clip from each (beginning, middle, end). Clips never overlap or run past the end. Raises an error if the song is shorter than 24 s. |
| `existing_clips(song_name)` | Finds the clips a song already has in `clips/`. |
| `create_clips_for_new_songs()` | Goes through every song in `songs/` and only makes clips for songs that don't have 3 yet. Too-short songs are reported and skipped. |

Clip file names include the song and the start time, e.g. `clips/Shake-Back_clip2_87.77s.wav`, so you can check whether the matcher found the right spot.

**Example:** for a 183 s song, each section is 183 / 3 = 61 s:

| Clip | Allowed start range |
|---|---|
| 1 | 0 – 53 s |
| 2 | 61 – 114 s |
| 3 | 122 – 175 s |

### Other files
- **`main.py`**: currently gets the constellation of `Shake-Back.wav`, prints how many peaks were found, and shows a scatter plot of them.
- **`sqlite_test.py`**: a small practice script for learning SQLite. The project doesn't use it.

---

## ⚙️ Setup

**1. Install Python 3** (python.org). Check it works:
```powershell
py --version
```
> 💡 On Windows, use `py` instead of `python`. Typing `python` may open the Microsoft Store instead of running Python.

**2. Clone the repo:**
```powershell
git clone https://github.com/CarsonC223/abraca-dB-ra.git
cd abraca-dB-ra
```

**3. Install the libraries:**
```powershell
py -m pip install numpy scipy matplotlib
```
(`sqlite3` comes built into Python.)

---

## ▶️ How to Run

**Make test clips:**
```powershell
py create_clip.py
```
→ makes 3 random 8-second clips in `clips/` for every song in `songs/` that doesn't have them yet. Songs that already have clips are skipped, so you can add new songs any time and run it again. To redo a song's clips, delete them from `clips/` and run it again.

**See a song's constellation map:**
```powershell
py main.py
```
→ prints the number of peaks found and opens a plot of time vs. frequency.

> ⏳ **Note:** the hand-written FFT is written in pure Python, so a full song can take a while to process.

---

## 🎛 Important Settings

| Setting | Where | Value | What changing it does |
|---|---|---|---|
| `N` | `FFT.py`, `hashing.py` | 4096 | Bigger = finer frequency detail but blurrier timing. Must be a power of 2. |
| `hop_size` / `HOP_SIZE` | `FFT.py`, `hashing.py` | 2048 | Smaller = more slices (more detail, slower). |
| `max_peaks` | `getPeaks()` | 5 | Peaks kept per slice. |
| `prominence` | `getPeaks()` | 0.05 | How much a peak must stand out (5% of the largest). |
| Pair distance | `generate_hashes()` | 2–12 slices | How far ahead an anchor looks for partners. |
| Pairs per anchor | `generate_hashes()` | 5 | Limits the number of fingerprints. |
| `NUM_CLIPS` | `create_clip.py` | 3 | Clips made per song. |
| `DURATION` | `create_clip.py` | 8 s | Length of each clip. A song must be at least `NUM_CLIPS × DURATION` long. |

⚠️ `N` and the hop size must be the **same** in `FFT.py` and `hashing.py`.

---

## 🗄 Database Layout

The database is the file `shazam.db` (SQLite).

**`songs`**: one row per song
| Column | Meaning |
|---|---|
| `id` | Unique song number (auto-assigned) |
| `title` | Song name (taken from the file name) |
| `filename` | Path to the `.wav` file |

**`fingerprint_points`**: one row per peak
| Column | Meaning |
|---|---|
| `song_id` | Which song this peak belongs to (links to `songs.id`) |
| `time` | When the peak happens (seconds) |
| `frequency` | The peak's frequency (Hz) |

---

## 🚧 Project Status

**Working ✅**
- Hand-written recursive FFT
- Slicing + Hann window + peak detection → constellation map
- Fingerprint (hash) generation
- Matching one clip against one song with offset voting
- Saving songs and peaks to SQLite
- Constellation plot
- Random test clips (3 per song, spread out, length-checked), only made for new songs

**To do 🔜**
- [ ] Add all 30 songs to `songs/`
- [ ] Store fingerprints (hashes) in the database, not just raw peaks
- [ ] Match a clip against **all** songs and pick the one with the most votes
- [ ] Connect everything in `main.py` (store all songs → load a clip → print the guess)
- [ ] Speed up processing (e.g. use `np.fft.rfft`, keeping the hand-written FFT for demonstration)
- [ ] Final presentation and demo
