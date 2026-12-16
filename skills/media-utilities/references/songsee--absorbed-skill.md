# Absorbed skill: songsee

Generate spectrograms and multi-panel audio feature visualizations from audio files.

## Install

```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

Optional: `ffmpeg` for formats beyond WAV/MP3.

## Commands

```bash
songsee track.mp3
songsee track.mp3 -o spectrogram.png
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg
cat track.mp3 | songsee - --format png -o out.png
```

Visualization types: `spectrogram`, `mel`, `chroma`, `hpss`, `selfsim`, `loudness`, `tempogram`, `mfcc`, `flux`.

Useful flags: `--viz`, `--style`, `--width`, `--height`, `--window`, `--hop`, `--min-freq`, `--max-freq`, `--start`, `--duration`, `--format`, `-o`.
