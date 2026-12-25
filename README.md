# arj_scripts

Personal utility scripts for media processing, document handling, and filesystem reporting. Developed for Ubuntu.

Most bash scripts process all matching files in the **current directory** or a **folder you pass as an argument**. Python scripts generally take explicit CLI arguments — run any script with `--help` where available.

## Requirements

### System tools (common)

| Tool | Used for |
|------|----------|
| [ffmpeg](https://ffmpeg.org/) / ffprobe | Video and audio processing |
| [ImageMagick](https://imagemagick.org/) | Image resize, collage, montage |
| [exiftool](https://exiftool.org/) | EXIF-based renaming |
| [poppler-utils](https://poppler.freedesktop.org/) | `pdftotext`, `pdfimages`, `pdfunite` |
| jpegoptim, optipng, jhead | Image optimization |
| wkhtmltopdf | HTML to PDF |

Install the basics on Ubuntu:

```bash
sudo apt install ffmpeg imagemagick exiftool poppler-utils jpegoptim optipng jhead wkhtmltopdf
```

### Python packages (optional, per script)

Only install what you need:

```bash
# Conference / recording (stdlib only — ffmpeg must be on PATH)
python3 python/video_segment_and_extract.py --help

# Video analysis & plots
pip install numpy matplotlib librosa

# Musicalgestures video analysis
pip install musicalgestures

# PDF tools
pip install PyPDF2 reportlab fpdf2

# AI alt-text generation / image grid overlays
pip install pillow
pip install transformers torch requests tqdm

# Audio annotation (nothing to install -- the scripts build their own venv on first run)
python3 python/annotate_audio_folder_english.py --help
```

## Repository layout

```
arj_scripts/
├── bash/                   # Shell scripts (batch-oriented)
│   └── legacy-utilities/   # Small helpers from 2015–2019 (date-prefix, byzanz, pdfcrop, etc.)
├── python/                 # Python scripts (CLI-oriented)
└── LICENSE                 # GPLv3
```

## Conference / recording pipeline

Scripts for splitting long streams (talks, symposiums) and extracting representative stills.

| Script | Description |
|--------|-------------|
| [`python/video_split_on_silence.py`](python/video_split_on_silence.py) | Split a recording at long silent gaps |
| [`python/video_extract_salient_frames.py`](python/video_extract_salient_frames.py) | Extract stills at slide/camera changes |
| [`python/video_segment_and_extract.py`](python/video_segment_and_extract.py) | **Combined**: segment with audio+video cues, then extract frames per segment |

Typical workflow:

```bash
# Preview segmentation and frame counts
python3 python/video_segment_and_extract.py recording.mp4 --detect-from-audio --dry-run

# Full analysis: segment videos + per-segment frames
python3 python/video_segment_and_extract.py recording.mp4 --detect-from-audio -o analysis/

# Or use the individual tools
python3 python/video_split_on_silence.py recording.mp4 --detect-from-audio -o segments/
python3 python/video_extract_salient_frames.py recording.mp4 -o frames/
```

**Segmentation signals**

- **Audio**: long silences (breaks between talks/sessions)
- **Audio + video**: shorter silences paired with a nearby scene change (talk handoffs)
- **Frames**: scene changes within each segment, plus periodic samples during static stretches

## Bash scripts

### Video — merge, transcode, export

| Script | Description |
|--------|-------------|
| `video_merge_files.sh` | Concatenate videos in cwd → `output.mp4` |
| `video_merge_files_gpu.sh` | Merge with optional GPU re-encode (`--gpu`, `--reencode`) |
| `video_merge_files_compress_h265.sh` | Merge to a single H.265 file |
| `video_resize_hd.sh` | Resize all `.mp4` in cwd to 1080p/25fps (NVENC) |
| `video_normalize_audio.sh` | Level the speakers, then loudness-normalize audio → `*_norm.mp4`; `-p` for normalisation only, `-t` for another target |
| `video_audio_export.sh` | Extract audio from each `.mp4` → `.aac` |
| `split_video_left_right.sh` | Split one video into left/right halves |
| `avi2mp4.sh` | Recursively convert `.avi` files to `.mp4` with GPU acceleration (`-f` to overwrite) |
| `avi2mp4_cleanup.sh` | Verify `.avi`/`.mp4` pairs (resolution & duration) and delete matched `.avi` files (`--delete`) |

### Video — 360° / fisheye / Insta360

| Script | Description |
|--------|-------------|
| `insta360-to-equirectangular.sh` | Convert Insta360 `.insp` to equirectangular JPG |
| `insp_timelapse.sh` | Build timelapse MP4 from `.insp` folder |
| `insta360_timelapse.sh` | Rectilinear-cropped timelapse from `.insp` files ordered by EXIF date (`-t` preview, `-g` NVENC) |
| `stitch360.sh` | Flatten GoPro Max `.360` or Insta360 `.insv` recordings to equirectangular MP4 |
| `tune-insta360-fov.sh` | Measure seam mismatch across FOV values to calibrate `stitch360.sh -f` |
| `defisheye_views.sh` | Generate rectilinear views from fisheye video |

### Images

| Script | Description |
|--------|-------------|
| `resize-images.sh` | Resize JPGs in a folder to 640px width |
| `images_resize_1920px-rename.sh` | Resize to max 1920px → `*_optimized` copies |
| `images_resize_1920px-overwrite.sh` | Same, but overwrites originals |
| `compress-images.sh` | Optimize PNGs with optipng |
| `images_rename_exif_date.sh` | Rename JPEGs to `YYYYMMDD_HHMMSS` from EXIF |
| `create_collage.sh` | Build PNG collages (5×8 grid) from a folder |

Image folder scripts accept an optional directory argument (default: current directory):

```bash
bash/images_resize_1920px-rename.sh ~/Pictures/event
```

### Audio

| Script | Description |
|--------|-------------|
| `audio_convert_flac.sh` | Concatenate WAVs in cwd → single 48 kHz FLAC |

### PDF / documents

| Script | Description |
|--------|-------------|
| `count_words_pdf.sh` | Word count per PDF in a folder |
| `html-to-pdf.sh` | Convert HTML files in a folder and merge to one PDF |
| `extract_images.sh` | Extract embedded images from a PDF |

### Archive maintenance

| Script | Description |
|--------|-------------|
| `archive_cleanup.sh` | Scan for OS, Dropbox, and temp junk on an archive drive (dry-run by default; `--delete` to remove) |
| `archive_dedup.sh` | Find byte-identical duplicates across a folder (report, `--hardlink`, or `--delete`) |
| `archive_large_files.sh` | Report large files and flag older/high-bitrate videos as re-encode candidates |
| `archive_triage.sh` | Report (or `--move`) cold files unmodified for N days (default 5 years) |
| `archive_wav2flac.sh` | Recursively convert integer WAV/AIFF to lossless FLAC (optional verified `--delete-originals`) |

### Filesystem / web

| Script | Description |
|--------|-------------|
| `folder_report.sh` | File counts, sizes, and owners by media type |
| `file_types.sh` | Count files by extension under a directory |
| `web_video_download.sh` | Scrape video URLs from a page and download with wget |

## Python scripts

### Audio annotation / transcription

| Script | Description | Packages |
|--------|-------------|----------|
| `annotate_audio_folder_english.py` | Annotate every audio/video file in a folder on the GPU: transcript (`.txt`, `.srt`), speech and laughter tiers (`.eaf`, `.TextGrid`), JSON sidecar. English-pinned; `--language auto` for mixed material | self-installing — creates its own venv (`~/.venvs/annotate-audio`) on first run |
| `annotate_audio_folder_norwegian.py` | The same, pinned to Norwegian | self-installing (shares the venv) |

Both are single-file and standalone: copy one anywhere, run it with a folder, and the
first run installs Whisper (faster-whisper, GPU), silero-vad and PANNs into a private
venv. Transcripts keep a linear clock and every segment must overlap an independent
speech detection, which removes the phrases a transcriber invents over silence; stereo
channels are correlation-checked before any downmix; laughter thresholds come from each
file's own score distribution.

### Video analysis

| Script | Description | Packages |
|--------|-------------|----------|
| `video_timeline_plot.py` | Videogram + waveform timeline plot | numpy, matplotlib, librosa |
| `videoanalysis.py` | Musicalgestures visualizations (directograms, motion, etc.) | musicalgestures |
| `spectrogram-folder.py` | Mel spectrogram PNGs for audio files in cwd | librosa, matplotlib, pydub |

### PDF / documents

| Script | Description | Packages |
|--------|-------------|----------|
| `word_count_pdf.py` | Rank PDFs in a folder by word count | PyPDF2 |
| `text_to_pdf.py` | Compile text files in a folder into one PDF with TOC | reportlab |
| `folder_report_pdf.py` | PDF folder inventory with pie charts | matplotlib, fpdf |

### Filesystem

| Script | Description |
|--------|-------------|
| `folder_report.py` | Text folder inventory (Python version of `folder_report.sh`) |

### Images / web

| Script | Description | Packages |
|--------|-------------|----------|
| `image_add_grid.py` | Copy images with 3×3 (or NxM) composition gridlines and center crosshair | pillow |
| `generate_alt_text.py` | AI image captions for Hugo markdown | transformers, torch |
| `transparent-circle.py` | Pillow example snippet (circular alpha mask) — not a CLI tool |

## Conventions

All scripts follow a small set of shared patterns:

| Pattern | Bash | Python |
|---------|------|--------|
| **Folder input** | Optional `[directory]` argument, default `.` | Optional positional `folder`, default `.` |
| **Cwd batch** | Process `*.ext` in current directory (video merge/export scripts) | — |
| **Single-file input** | Two required args or `-i` flag (extract PDF images, fisheye tools) | One required video/recording path |
| **Help** | `# Usage: script.sh [args]` at top of file | `argparse` with `--help` |
| **Validation** | Check directory/file exists; exit 1 with message on stderr | Same via `Path.is_dir()` / `is_file()` |
| **Preview** | Some merge scripts support dry-run (`-n`) | Conference scripts support `--dry-run` |

- **ffmpeg** is used throughout; GPU scripts need appropriate drivers (NVENC, VAAPI, etc.).
- Several bash/Python pairs overlap (`folder_report`, PDF word counts) — use whichever fits your workflow.
- Optional Python dependencies are imported lazily so `--help` works without every package installed.

## License

GPLv3 — see [LICENSE](LICENSE).
