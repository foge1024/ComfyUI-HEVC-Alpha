# ComfyUI HEVC Alpha Video Plugin

A ComfyUI custom plugin for generating videos with alpha channel support using ProRes 4444 and HEVC codecs.

## Features

- **ProRes 4444 Video Generation**: Create high-quality ProRes 4444 videos with alpha channel support from image sequences
- **HEVC Alpha Video Generation**: Generate HEVC videos with alpha channel directly from images
- **ProRes to HEVC Conversion**: Convert ProRes 4444 videos to HEVC Alpha format
- **Video Preview**: Built-in video preview functionality for generated videos
- **Auto FFmpeg Download**: Automatically downloads and manages FFmpeg with alpha channel support

## Installation

1. Copy the `ComfyUI-HEVC-Alpha` folder to your ComfyUI `custom_nodes` directory
2. Restart ComfyUI
3. The plugin will automatically download FFmpeg if not present

## Nodes

### 1. ProRes 4444 Video (Images)

Generate ProRes 4444 videos from image tensors with alpha channel support.

**Inputs:**
- `images` (IMAGE): Image tensor sequence
- `fps` (FLOAT): Frame rate (1-120, default: 30)
- `filename_prefix` (STRING): Output filename prefix (auto-appends timestamp)
- `output_path` (STRING): Output directory (relative to ComfyUI/output, default: "prores_videos")
- `profile` (STRING): ProRes profile - "4444", "422", "422 HQ", "422 LT", "422 Proxy" (default: "4444")
- `quantization` (STRING): Bit depth - "12-bit", "10-bit" (default: "12-bit")
- `audio_path` (STRING, optional): Audio file path
- `audio` (AUDIO, optional): Audio input

**Outputs:**
- `output_file` (STRING): Path to generated ProRes 4444 video file

**Supported Profiles:**
- **4444**: 4:4:4:4 with alpha channel (12-bit or 10-bit)
- **422**: 4:2:2 without alpha channel
- **422 HQ**: 4:2:2 HQ without alpha channel
- **422 LT**: 4:2:2 LT without alpha channel
- **422 Proxy**: 4:2:2 Proxy without alpha channel

### 2. HEVC Alpha Video (Images)

Generate HEVC videos with alpha channel directly from image tensors.

**Inputs:**
- `images` (IMAGE): Image tensor sequence
- `fps` (FLOAT): Frame rate (1-120, default: 30)
- `filename_prefix` (STRING): Output filename prefix (auto-appends timestamp)
- `output_path` (STRING): Output directory (relative to ComfyUI/output, default: "hevc_alpha_videos")
- `crf` (INT): Quality parameter (0-51, lower is better, default: 23)
- `pixel_format` (STRING): Pixel format - "yuva420p", "yuva420p10le", "yuva444p", "yuva444p10le" (default: "yuva420p")
- `audio_path` (STRING, optional): Audio file path
- `audio` (AUDIO, optional): Audio input

**Outputs:**
- `output_file` (STRING): Path to generated HEVC Alpha video file

**Supported Pixel Formats:**
- **yuva420p**: 8-bit 4:2:0 with alpha channel
- **yuva420p10le**: 10-bit 4:2:0 with alpha channel
- **yuva444p**: 8-bit 4:4:4 with alpha channel
- **yuva444p10le**: 10-bit 4:4:4 with alpha channel

### 3. ProRes 4444 to HEVC Alpha

Convert ProRes 4444 videos to HEVC Alpha format.

**Inputs:**
- `prores_video_path` (STRING): Path to ProRes 4444 video file
- `filename_prefix` (STRING): Output filename prefix (auto-appends timestamp)
- `output_path` (STRING): Output directory (relative to ComfyUI/output, default: "hevc_alpha_videos")
- `crf` (INT): Quality parameter (0-51, lower is better, default: 23)

**Outputs:**
- `output_file` (STRING): Path to generated HEVC Alpha video file

## Workflow Examples

### Example 1: Generate ProRes 4444 Video with Alpha

```
Image Generation → ProRes 4444 Video (Images) → ProRes 4444 Video
```

### Example 2: Generate HEVC Alpha Video Directly

```
Image Generation → HEVC Alpha Video (Images) → HEVC Alpha Video
```

### Example 3: Convert ProRes to HEVC Alpha

```
Image Generation → ProRes 4444 Video (Images) → ProRes 4444 to HEVC Alpha → HEVC Alpha Video
```

### Example 4: With Audio

```
Image Generation → ProRes 4444 Video (Images) + Audio Input → ProRes 4444 Video with Audio
```

## Output Directory Structure

Videos are saved to the ComfyUI output directory:

```
ComfyUI/
├── output/
│   ├── prores_videos/           # ProRes 4444 videos
│   │   └── prores_video_20260117_123456.mov
│   └── hevc_alpha_videos/        # HEVC Alpha videos
│       └── hevc_alpha_video_20260117_123456.mov
```

## FFmpeg Management

The plugin automatically manages FFmpeg installation:

- **Auto Download**: Downloads FFmpeg from GitHub if not found
- **Version**: Uses FFmpeg build with alpha channel support
- **Location**: `ComfyUI-HEVC-Alpha/ffmpeg/ffmpeg.exe`
- **Cache**: Reuses existing FFmpeg if available

## Video Formats

### ProRes 4444

- **Codec**: Apple ProRes 4444
- **Alpha**: Full 4:4:4:4 alpha channel support
- **Bit Depth**: 12-bit or 10-bit
- **Use Case**: Professional video editing, high-quality intermediate format

### HEVC Alpha

- **Codec**: H.265/HEVC
- **Alpha**: YUVA pixel formats with alpha channel
- **Bit Depth**: 8-bit or 10-bit
- **Use Case**: Web distribution, smaller file size with transparency

## Technical Details

### Alpha Channel Support

- **ProRes 4444**: Native alpha channel support in 4:4:4:4 format
- **HEVC**: Alpha channel via YUVA pixel formats (yuva420p, yuva420p10le, yuva444p, yuva444p10le)
- **Input**: Requires RGBA images with alpha channel
- **Output**: Videos with transparency preserved

### Quality Settings

- **CRF (Constant Rate Factor)**: 
  - Range: 0-51
  - Lower values = better quality, larger files
  - Higher values = lower quality, smaller files
  - Recommended: 18-28 for HEVC

### Pixel Formats

- **yuva420p**: 8-bit YUV 4:2:0 with alpha
- **yuva420p10le**: 10-bit YUV 4:2:0 with alpha
- **yuva444p**: 8-bit YUV 4:4:4 with alpha
- **yuva444p10le**: 10-bit YUV 4:4:4 with alpha

## Troubleshooting

### FFmpeg Not Found

If you see "FFmpeg not found" error:
1. Check internet connection
2. Verify write permissions in `ComfyUI-HEVC-Alpha/ffmpeg/` directory
3. Manually download FFmpeg from: https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
4. Extract `ffmpeg.exe` to `ComfyUI-HEVC-Alpha/ffmpeg/` directory

### Alpha Channel Not Preserved

If alpha channel is not preserved:
1. Ensure input images are in RGBA format
2. Check pixel format supports alpha (yuva420p, yuva444p, etc.)
3. Verify FFmpeg version supports alpha channel

### Video Preview Not Showing

If video preview doesn't appear:
1. Ensure output directory is correct
2. Check video file was created successfully
3. Verify video format is supported by browser
4. Try opening video file directly in video player

## Requirements

- ComfyUI
- Python 3.8+
- FFmpeg (auto-downloaded by plugin)
- PyTorch
- Pillow (PIL)

## License

This plugin is provided as-is for use with ComfyUI.

## Credits

- FFmpeg: https://ffmpeg.org/
- ComfyUI: https://github.com/comfyanonymous/ComfyUI
- Video Helper Suite: For video preview functionality reference
