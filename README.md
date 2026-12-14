# 🎵 Abraca-dB-ra: A Mini Shazam

**Fourier Transform Song Analysis (FTSA)**: a Fall 2026 ECE 2700 Signals and Systems project at UVA.

Play a short audio clip, and the program guesses which song it came from **and where in the song the clip starts**, just like the Shazam app. It works by looking at the **frequencies** in the music (using the Fast Fourier Transform) and turning them into **fingerprints** that can be matched.

**Team:** Carson Carter · Muhammad Hussain · Trip Taylor · Taixi Wang

---

## 📖 Table of Contents
1. [Quick Start](#-quick-start)
2. [The Idea in One Minute](#-the-idea-in-one-minute)
3. [How It Works (Step by Step)](#-how-it-works-step-by-step)
4. [Results](#-results)
5. [Key Terms](#-key-terms)
6. [Project Structure](#-project-structure)
7. [What Each File Does](#-what-each-file-does)
8. [Setup](#-setup)
9. [How to Run](#-how-to-run)
10. [Adding New Songs](#-adding-new-songs)
11. [Important Settings](#-important-settings)
12. [Database Layout](#-database-layout)
13. [Troubleshooting](#-troubleshooting)
14. [Project Status](#-project-status)

---

## 🚀 Quick Start

```powershell
git clone https://github.com/CarsonC223/abraca-dB-ra.git
cd abraca-dB-ra
py -m pip install numpy scipy matplotlib
py main.py clips/Kodak-Black_Shake-Back_clip1_32.52s.wav
```

Expected output (the right song, and an offset close to the 32.52 s in the clip's name):

```
Best match: Kodak Black - Shake Back, score: 0.398, offset: 32.51s
```

The database (`shazam.db`) and test clips (`clips/`) are already in the repo, so this works right after cloning.

---

## 💡 The Idea in One Minute

To a computer, a song is just a long list of numbers: how loud the sound is at each instant. Comparing those raw numbers doesn't work, because a clip recorded in a noisy room, or at a different volume, gives completely different numbers.

What **doesn't** change much is *which pitches are loudest, and when*. So we:

1. Chop the song into tiny slices.
2. Use the **FFT** to find which frequencies are in each slice.
3. Keep only the **loudest frequencies (peaks)**.
4. Pair nearby peaks into **fingerprints**.
5. Compare the fingerprints of a mystery clip against the fingerprints of every known song.

```
song.wav ──► slice ──► FFT ──► peaks ──► fingerprints ──► match!
```

---

## 🔍 How It Works (Step by Step)

### Phase 1: Preprocessing (done once for every known song, by `preprocess.py`)

**1. Slice the song.**
The song is cut into short overlapping windows of 4096 samples (≈ 0.093 s each). Each new window starts 2048 samples (≈ 0.046 s) after the previous one, so neighboring windows overlap by half.

**2. Smooth the edges.**
Each slice is multiplied by a **Hann window**, a hill-shaped curve that fades the edges to zero. Chopping sound abruptly creates fake frequencies; fading the edges prevents that.

**3. Run the FFT.**
The Fast Fourier Transform turns each slice from *"loudness over time"* into *"how much of each frequency"*. Stacking the results of all slices side by side gives a **spectrogram** (time on the x-axis, frequency on the y-axis).

**4. Pick the peaks.**
From each slice, only the **5 strongest frequency peaks** are kept, saved as `(time, frequency)` points. Plotted together, these points look like stars in the sky, so they're called a **constellation map**.

**5. Make fingerprints.**
A single peak isn't unique (lots of songs have a loud 440 Hz somewhere). A **pair** of peaks is much more unique, so each peak (the *anchor*) is paired with up to 5 peaks that come 2–12 slices later:

```
fingerprint = (frequency 1, frequency 2, time gap)
```

**6. Store everything** in the database (`shazam.db`), tagged with which song it came from and when the anchor happens.

### Phase 2: Matching (done for a mystery clip, by `main.py`)

**1.** Run the exact same steps on the short clip to get its fingerprints.

**2.** Compare them with the fingerprints of **every song** in the database.

**3.** For every fingerprint that appears in both, compute the **offset**:
```
offset = time in song − time in clip
```

**4.** Count votes for each offset. If the clip really came from 60 s into the song, **all true matches give the same offset (≈ 60 s)**, while random coincidences give scattered offsets. Offsets within 0.1 s of each other are counted together.

**5.** Turn the votes into a **score**:
```
score = votes at the best offset / total fingerprints in the clip
```

**6.** The song with the **highest score** wins, as long as its score is above the threshold (0.1). Its best offset tells us where in the song the clip starts.

---

## 📊 Results

Tests with 8-second clips cut from the songs:

| Clip | Best match | Score | Offset found | Real start |
|---|---|---|---|---|
| GIVEON clip 3 | GIVEON - KEEPER ✅ | 0.248 | 189.57 s | 189.60 s |
| Kodak Black clip 1 | Kodak Black - Shake Back ✅ | 0.398 | 32.51 s | 32.52 s |
| Swae Lee clip 1 | Swae Lee - MURAL ✅ | 0.278 | 58.05 s | 58.00 s |

The correct song scores about **0.25 – 0.40**, while wrong songs score only about **0.02 – 0.06**, so a threshold of **0.1** separates them clearly. The offset is within **0.05 s** of the real start.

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
| **Fingerprint** | A pair of peaks: `(f1, f2, time gap)` | made in `fingerprinting.py` |
| **Offset** | How far into the song the clip starts | found by offset voting |
| **Score** | Fraction of the clip's fingerprints that agree on the best offset | 0 to 1 |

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
├── songs/              # full songs (.wav), named Artist-Name_Song-Name.wav
├── clips/              # 8-second test clips made by create_clip.py
├── FFT.py              # FFT + peak finding → constellation map
├── fingerprinting.py   # peaks → fingerprints, and offset-voting match
├── database.py         # stores and looks up songs + fingerprints in shazam.db
├── preprocess.py       # fingerprints every song in songs/ into the database
├── create_clip.py      # makes 3 random test clips for every new song
├── main.py             # identifies a clip: prints the best match and top 5
├── shazam.db           # SQLite database with all songs' fingerprints
└── sqlite_test.py      # practice file for learning SQLite (not used)
```

### File naming

**Songs:** `Artist-Name_Song-Name.wav`
- `_` separates the artist from the song
- `-` stands for a space
- only **one** artist (the first/main one); `Unknown` if the artist isn't known
- e.g. `Kodak-Black_Shake-Back.wav` → artist "Kodak Black", title "Shake Back"

**Clips:** `Artist-Name_Song-Name_clipN_START.wav`
- e.g. `Kodak-Black_Shake-Back_clip1_32.52s.wav` → clip 1, starting 32.52 s into the song

---

## 🧩 What Each File Does

### `FFT.py`: from sound to peaks
| Function | What it does |
|---|---|
| `FFT(P)` | Hand-written recursive FFT. Splits the samples into even and odd halves, transforms each half, and combines them. Input length must be a power of 2. |
| `prepare_samples(audio, start, N)` | Grabs one slice of `N` samples, pads it with zeros if it's too short, and applies the Hann window. |
| `getPeaks(magnitudes)` | Finds the strongest frequency peaks in one slice (top 5, must stand out by at least 5% of the largest peak). |
| `getConstellation(filename)` | Runs everything on a whole file and returns a list of `(time, frequency)` peaks. |

### `fingerprinting.py`: from peaks to fingerprints and matches
| Function | What it does |
|---|---|
| `generateFingerprints(constellation, fs)` | Converts peaks to whole-number slice/bin indices, then pairs each anchor with up to 5 later peaks that are 2–12 slices away. Returns `((f1, f2, dt), anchor_time)`. |
| `match_clip(song_fingerprints, clip_fingerprints, fs)` | Compares a clip with **one** song using offset voting. Returns `(score, offset_in_seconds)`, or `None` if nothing matched. |
| `add_offset(...)` | Adds a vote to an offset, merging it with a nearby offset (within 0.1 s) if one already exists. |
| `get_match_score(count, total)` | `score = count / total`. Returns `-1` if the clip has fewer than 600 fingerprints (too little data). |

### `database.py`: saving and looking up
| Function | What it does |
|---|---|
| `setup_database()` | Creates the `songs` and `fingerprint_points` tables in `shazam.db` (if they don't exist yet). |
| `store_song(filename)` | Fingerprints a song, reads the artist and title from its file name, and saves both. |
| `song_exists(filename)` | Checks whether a song is already stored. |
| `get_songs()` | Returns the IDs of all stored songs. |
| `get_song(song_id)` | Returns `(title, artist, filename)` for a song. |
| `get_fingerprints_from_songID(song_id)` | Returns all stored fingerprints of a song. |
| `find_best_match(clip_constellation, fs)` | Matches a clip against every song and returns `(songID, score, offset)` of the best one. |

### `preprocess.py`: filling the database
Goes through every `.wav` in `songs/` and stores it with `store_song()`. Songs that are already in the database, files without `_` in their name, and files starting with `sample_` are skipped.

### `create_clip.py`: making test clips
| Function | What it does |
|---|---|
| `create_clips(song_path)` | Splits a song into 3 equal sections and cuts one random 8-second clip from each (beginning, middle, end). Clips never overlap or run past the end. Raises an error if the song is shorter than 24 s. |
| `existing_clips(song_name)` | Finds the clips a song already has in `clips/`. |
| `create_clips_for_new_songs()` | Goes through every song in `songs/` and only makes clips for songs that don't have 3 yet. Too-short songs are reported and skipped. |

**Example:** for a 183 s song, each section is 183 / 3 = 61 s:

| Clip | Allowed start range |
|---|---|
| 1 | 0 – 53 s |
| 2 | 61 – 114 s |
| 3 | 122 – 175 s |

### `main.py`: identifying a clip
Fingerprints the clip, scores it against **every** song, and prints the best match (if its score is above `SCORE_THRESHOLD`) plus the top 5 songs with their scores and offsets.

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

All commands are run from the `abraca-dB-ra` folder.

### Identify a clip
```powershell
py main.py clips/Kodak-Black_Shake-Back_clip1_32.52s.wav
```
Give it the path to any clip. With no path, it uses a default clip (`clips/GIVEON_KEEPER_clip3_189.60s.wav`).

> 💡 **Tip:** type `py main.py clips\Kod` and press **Tab**. PowerShell fills in the full file name, and pressing Tab again cycles through matches.

**Example output:**
```
Clip: clips/Kodak-Black_Shake-Back_clip1_32.52s.wav  (2085 fingerprints)

Best match: Kodak Black - Shake Back, score: 0.398, offset: 32.51s
-------------------------------------
 score   offset    song
 0.398    32.51s   Kodak Black - Shake Back
 0.023   200.71s   Unknown - Images of Love
 0.021    97.52s   Alan Walker - Alfaaz Relight
 0.020    42.91s   tienanh109 - XCOOL Ultra Slowed
 0.019   164.77s   Sampha - Timmys Prayer
-------------------------------------
```

**How to read it:**
- **Best match:** the song the program thinks the clip is from.
- **score:** how many of the clip's fingerprints agree (0 to 1). The right song usually scores 0.2 – 0.4; wrong songs score below 0.1.
- **offset:** where in the song the clip starts. It should be close to the time in the clip's file name.
- If the best score is below `SCORE_THRESHOLD` (0.1), it prints **"No close matches detected"** instead.

> ⏳ **Note:** the hand-written FFT is pure Python, so fingerprinting a clip takes a few seconds, and fingerprinting full songs takes much longer.

---

## ➕ Adding New Songs

**1. Name the file** `Artist-Name_Song-Name.wav` (see [File naming](#file-naming)) and put it in `songs/`. It must be a **`.wav`** file.

**2. Add it to the database:**
```powershell
py preprocess.py
```
Songs already in the database are skipped, so only the new ones are processed. This can take a while per song.

**3. Make test clips for it:**
```powershell
py create_clip.py
```
Only songs without clips get new ones.

**4. Test it:**
```powershell
py main.py clips/Artist-Name_Song-Name_clip1_XX.XXs.wav
```

**5. Commit everything** (the song, its clips, and the updated `shazam.db`):
```powershell
git add songs/ clips/ shazam.db
git commit -m "Add new song(s)"
git push
```

### Rebuilding the database from scratch
If you change how fingerprints are made (e.g. `N`, hop size, number of peaks), the stored fingerprints are out of date. Rebuild them:
```powershell
Remove-Item shazam.db
py preprocess.py
```

---

## 🎛 Important Settings

| Setting | Where | Value | What changing it does |
|---|---|---|---|
| `N` | `FFT.py`, `fingerprinting.py` | 4096 | Bigger = finer frequency detail but blurrier timing. Must be a power of 2. |
| `hop_size` / `HOP_SIZE` | `FFT.py`, `fingerprinting.py` | 2048 | Smaller = more slices (more detail, slower). |
| `max_peaks` | `getPeaks()` | 5 | Peaks kept per slice. |
| `prominence` | `getPeaks()` | 0.05 | How much a peak must stand out (5% of the largest). |
| Pair distance | `generateFingerprints()` | 2–12 slices | How far ahead an anchor looks for partners. |
| Pairs per anchor | `generateFingerprints()` | 5 | Limits the number of fingerprints. |
| Offset tolerance | `match_clip()` | 0.1 s | Offsets this close together are counted as the same. |
| `MINIMUM_FINGERPRINTS` | `get_match_score()` | 600 | Clips with fewer fingerprints aren't scored (too short or too quiet). |
| `SCORE_THRESHOLD` | `main.py` | 0.1 | Minimum score to count as a match. |
| `NUM_CLIPS` | `create_clip.py` | 3 | Clips made per song. |
| `DURATION` | `create_clip.py` | 8 s | Length of each clip. A song must be at least `NUM_CLIPS × DURATION` long. |

⚠️ `N` and the hop size must be the **same** in `FFT.py` and `fingerprinting.py`. If you change them, [rebuild the database](#rebuilding-the-database-from-scratch).

---

## 🗄 Database Layout

The database is the file `shazam.db` (SQLite).

**`songs`**: one row per song
| Column | Meaning |
|---|---|
| `id` | Unique song number (auto-assigned) |
| `title` | Song name (from the file name) |
| `artist` | Artist name (from the file name) |
| `filename` | Path to the `.wav` file |

**`fingerprint_points`**: one row per fingerprint
| Column | Meaning |
|---|---|
| `song_id` | Which song this fingerprint belongs to (links to `songs.id`) |
| `f1` | Frequency bin of the anchor peak |
| `f2` | Frequency bin of the partner peak |
| `dt` | Time gap between them (in slices) |
| `T` | When the anchor happens in the song (in slices) |

---

## 🛠 Troubleshooting

| Problem | Fix |
|---|---|
| `Python was not found; run without arguments to install from the Microsoft Store` | Use `py` instead of `python`. |
| `ModuleNotFoundError: No module named 'numpy'` (or scipy/matplotlib) | Run `py -m pip install numpy scipy matplotlib`. |
| `sqlite3.OperationalError: table songs has no column named artist` | Your `shazam.db` is from an older version. Run `Remove-Item shazam.db`, then `py preprocess.py`. |
| `FileNotFoundError` for a clip | Check the file name (use **Tab** to autocomplete). Run `py create_clip.py` if `clips/` is empty. |
| "No close matches detected" for a clip that should match | Check that the song is in the database (`py preprocess.py`) and look at the top-5 scores to see how close it was. |
| The program seems stuck | The hand-written FFT is slow. Give it time, especially for `preprocess.py`. |

---

## 🚧 Project Status

**Working ✅**
- Hand-written recursive FFT
- Slicing + Hann window + peak detection → constellation map
- Fingerprints (peak pairs) stored in an SQLite database
- Matching a clip against **all** songs with offset voting and a score
- Finding where in the song the clip starts (within ~0.05 s)
- Random test clips (3 per song, spread out, length-checked), only made for new songs
- 21 songs in the database

**To do 🔜**
- [ ] Add the rest of the 30 songs to `songs/`
- [ ] Test all clips automatically and report how many are matched correctly
- [ ] Test with clips recorded through a microphone (real-world noise)
- [ ] Speed up processing (e.g. use `np.fft.rfft`, keeping the hand-written FFT for demonstration)
- [ ] Final presentation and demo
