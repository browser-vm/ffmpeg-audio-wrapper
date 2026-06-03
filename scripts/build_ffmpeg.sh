set -e

# Target output directory for build files
BUILD_DIR="./ffmpeg_sources"
OUTPUT_DIR="./ffmpeg_audio/bin"
mkdir -p "$BUILD_DIR"
mkdir -p "$OUTPUT_DIR"

echo "Downloading FFmpeg source..."
cd "$BUILD_DIR"
if [ ! -d "ffmpeg" ]; then
    git clone --depth 1 https://git.ffmpeg.org/ffmpeg.git ffmpeg
fi
cd ffmpeg

echo "Configuring minimal audio-only build..."

# Configuration designed to maximize audio format support while stripping out
# all video, image, network, device, and debug overhead.
./configure \
  --prefix="./dist" \
  --disable-shared \
  --enable-static \
  --pkg-config-flags="--static" \
  --disable-all \
  --enable-ffmpeg \
  --enable-avcodec \
  --enable-avformat \
  --enable-swresample \
  --enable-avfilter \
  --disable-doc \
  --disable-htmlpages \
  --disable-manpages \
  --disable-podpages \
  --disable-txtpages \
  --disable-appkit \
  --disable-avfoundation \
  --disable-coreimage \
  --disable-securetransport \
  --disable-iconv \
  --disable-sndio \
  --disable-schannel \
  --disable-securetransport \
  --disable-videotoolbox \
  --disable-vaapi \
  --disable-vdpau \
  --disable-dxva2 \
  --disable-d3d11va \
  --disable-cuda \
  --disable-cuvid \
  --disable-nvdec \
  --disable-nvenc \
  --disable-libxcb \
  --disable-lzma \
  --disable-zlib \
  --disable-bzlib \
  \
  --enable-protocol=file,pipe \
  \
  --enable-demuxer=aac,mp3,flac,ogg,wav,m4a,mov,asf,ape,aiff,pcm_s16le,pcm_s24le \
  --enable-muxer=adts,mp3,flac,ogg,wav,ipod,opus,aiff,pcm_s16le,pcm_s24le \
  \
  --enable-decoder=aac,mp3,flac,vorbis,opus,alac,ape,pcm_s16le,pcm_s24le,pcm_s32le,pcm_f32le,pcm_alaw,pcm_mulaw \
  --enable-encoder=aac,flac,opus,alac,pcm_s16le,pcm_s24le,pcm_s32le,pcm_f32le,pcm_alaw,pcm_mulaw \
  \
  --enable-parser=aac,mpegaudio,flac,opus,vorbis \
  \
  --enable-filter=aresample,volume,pan,silencedetect,channelsplit,join,asendcmd,amix,adelay,aecho

echo "Compiling..."
make -j$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 2)

echo "Optimizing binary size via stripping symbols..."
strip ffmpeg

echo "Build complete! Custom audio-only FFmpeg binary located at: $(pwd)/ffmpeg"