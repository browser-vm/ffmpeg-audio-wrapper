# Ultra-Lightweight Audio-Only FFmpeg Python Wrapper

This library provides a high-performance Python wrapper around a custom-compiled, stripped-down FFmpeg binary designed strictly for audio conversion. By compiling FFmpeg with all video, network, and hardware acceleration components disabled, we reduce the binary footprint to only a few megabytes (~3-5MB) and optimize execution speed.

**Note:** This library currently only supports **Linux x64 (x86_64/amd64)** platforms.

## Repository Structure
To support the pre-compiled binary without compiling on the fly, the project is structured to bundle the Linux-specific binary inside the wheel using standard setuptools packaging.
```
ffmpeg-audio-wrapper/
│
├── LICENSE
├── README.md
├── setup.py                    # Package builder configured to bundle the binaries
├── scripts/
│   └── build_ffmpeg.sh         # Script to compile the minimal audio FFmpeg
│
└── ffmpeg_audio/
    ├── __init__.py             # Entry point exposing API
    ├── converter.py            # Main wrapper implementation
    │
    └── bin/                    # Bundled binaries
        └── linux_x64/
            └── ffmpeg          # Custom compiled Linux x64 binary
```

## How It Works
1. **Custom Compilation:** The ```scripts/build_ffmpeg.sh``` script compiles FFmpeg from source, disabling all features except basic audio protocols, demuxers, muxers, parsers, decoders, and encoders.
2. **Platform Auto-Detection:** When the Python package is imported, ```converter.py``` verifies the user is running a support Linux x64 host OS and dynamically resolves the path to the bundled binary.
3. **Execution & Parsing:** The library leverages asynchronous/synchronous subprocesses to execute conversion tasks, piping standard output to generate rich, real-time conversion progress callbacks.

## Usage
```
from ffmpeg_audio import AudioConverter

# Initialize converter (automatically detects host architecture and selects the precompiled binary)
converter = AudioConverter()

# Basic conversion
converter.convert(
    input_path="song.wav",
    output_path="song.mp3",
    bitrate="192k"
)

# Advanced conversion with progress callback
def on_progress(percentage: float, speed: str, time_elapsed: str):
    print(f"Progress: {percentage:.1f}% | Speed: {speed} | Time: {time_elapsed}")

converter.convert(
    input_path="input.flac",
    output_path="output.opus",
    sample_rate=48000,
    channels=2,
    bitrate="96k",
    progress_callback=on_progress
)
```
