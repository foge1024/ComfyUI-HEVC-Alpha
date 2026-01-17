import os
import subprocess
from datetime import datetime


def get_comfyui_output_dir():
    """Get ComfyUI output directory"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    comfyui_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
    output_dir = os.path.join(comfyui_root, 'output')
    return output_dir


def resolve_output_path(output_path):
    """Resolve output path, if relative path then relative to ComfyUI/output directory"""
    output_path = output_path.strip()
    
    if os.path.isabs(output_path):
        return os.path.abspath(output_path)
    
    comfyui_output = get_comfyui_output_dir()
    return os.path.join(comfyui_output, output_path)


def generate_timestamp_filename(filename_prefix):
    """Generate filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{filename_prefix}_{timestamp}"


def get_ffmpeg_path():
    """Get ffmpeg path"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    ffmpeg_dir = os.path.join(current_dir, '..', 'ffmpeg')
    ffmpeg_dir = os.path.abspath(ffmpeg_dir)
    ffmpeg_path = os.path.join(ffmpeg_dir, 'ffmpeg.exe')
    
    if os.path.exists(ffmpeg_path):
        return ffmpeg_path
    else:
        return None


class ProRes4444ToHEVCAlpha:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "prores_video_path": ("STRING", {"default": ""}),
                "filename_prefix": ("STRING", {"default": "hevc_alpha_video"}),
                "output_path": ("STRING", {"default": "hevc_alpha_videos"}),
                "crf": ("INT", {
                    "default": 23,
                    "min": 0,
                    "max": 51,
                    "step": 1,
                    "display": "number",
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("output_file",)
    FUNCTION = "convert_prores_to_hevc_alpha"
    OUTPUT_NODE = True
    CATEGORY = "🎥HEVC Alpha"

    def convert_prores_to_hevc_alpha(self, prores_video_path, filename_prefix, output_path, crf):
        try:
            if isinstance(prores_video_path, tuple):
                prores_video_path = prores_video_path[0]
            
            prores_video_path = str(prores_video_path).strip()
            
            if not prores_video_path:
                raise ValueError("prores_video_path cannot be empty")
            
            if not os.path.exists(prores_video_path):
                raise ValueError(f"prores_video_path does not exist: {prores_video_path}")

            output_path = resolve_output_path(output_path)

            if not os.path.exists(output_path):
                os.makedirs(output_path, exist_ok=True)

            filename_with_timestamp = generate_timestamp_filename(filename_prefix)
            output_file = os.path.join(output_path, f"{filename_with_timestamp}.mov")

            ffmpeg_path = get_ffmpeg_path()
            
            if ffmpeg_path is None:
                raise ValueError("FFmpeg not found. Please check if ffmpeg exists in ComfyUI-HEVC-Alpha/ffmpeg/ directory")
            
            result_version = subprocess.run([ffmpeg_path, '-version'], capture_output=True, text=True)
            print(f"FFmpeg version: {result_version.stdout.split(chr(10))[0]}")

            cmd = [
                ffmpeg_path,
                '-i', prores_video_path,
                '-c:v', 'libx265',
                '-pix_fmt', 'yuva420p',
                '-crf', str(crf),
                '-c:a', 'copy',
                '-y', output_file
            ]

            print(f"Executing FFmpeg command: {' '.join(cmd)}")

            result = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

            print(f"FFmpeg stdout: {result.stdout}")
            print(f"FFmpeg stderr: {result.stderr}")

            if result.returncode != 0:
                print(f"FFmpeg Error: {result.stderr}")
                raise ValueError(f"FFmpeg Error: {result.stderr}")
            else:
                print(f"Successfully created HEVC with Alpha: {output_file}")

            result_probe = subprocess.run(
                [ffmpeg_path, '-i', output_file, '-f', 'null', '-'],
                stderr=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True
            )

            import re
            fps_match = re.search(r'(\d+(\.\d+)?)\s*fps', result_probe.stderr)
            width_match = re.search(r'(\d+)x(\d+)', result_probe.stderr)
            duration_match = re.search(r'Duration:\s+(\d+):(\d+):(\d+\.\d+)', result_probe.stderr)

            fps = float(fps_match.group(1)) if fps_match else 30.0
            width = int(width_match.group(1)) if width_match else 1920
            height = int(width_match.group(2)) if width_match else 1080
            
            if duration_match:
                hours = int(duration_match.group(1))
                minutes = int(duration_match.group(2))
                seconds = float(duration_match.group(3))
                duration = hours * 3600 + minutes * 60 + seconds
            else:
                duration = 0.0

            video_info = {
                "source_fps": fps,
                "source_frame_count": int(fps * duration),
                "source_duration": duration,
                "source_width": width,
                "source_height": height,
                "loaded_fps": fps,
                "loaded_frame_count": int(fps * duration),
                "loaded_duration": duration,
                "loaded_width": width,
                "loaded_height": height,
            }

            preview = {
                "filename": os.path.basename(output_file),
                "subfolder": os.path.relpath(os.path.dirname(output_file), get_comfyui_output_dir()),
                "type": "output",
                "format": "video/hevc-alpha-mov",
                "frame_rate": fps,
                "fullpath": output_file,
            }

            return {"ui": {"gifs": [preview]}, "result": (str(output_file),)}

        except Exception as e:
            raise ValueError(e)


NODE_CLASS_MAPPINGS = {
    "ProRes4444ToHEVCAlpha": ProRes4444ToHEVCAlpha,
}
