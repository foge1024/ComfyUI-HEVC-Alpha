import os
import subprocess
import numpy as np
from PIL import Image
import torch
from datetime import datetime
from ..utils import tensor2pil, pil2tensor, get_image_size, generate_template_string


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


class ProRes4444VideoFromImages:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "fps": ("FLOAT", {
                    "default": 30,
                    "min": 1,
                    "max": 120,
                    "step": 1,
                    "display": "number",
                }),
                "filename_prefix": ("STRING", {"default": "prores_video"}),
                "output_path": ("STRING", {"default": "prores_videos"}),
                "profile": (["4444", "422", "422 HQ", "422 LT", "422 Proxy"], {"default": "4444",}),
            },
            "optional": {
                "audio": ("AUDIO",),
                "quantization": (["12-bit", "10-bit"], {"default": "12-bit",}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("output_file",)
    FUNCTION = "encode_images_to_prores"
    OUTPUT_NODE = True
    CATEGORY = "🎥ProRes 4444"

    def encode_images_to_prores(self, images, fps, filename_prefix, output_path, profile, audio=None, quantization="12-bit"):
        try:
            import tempfile
            import shutil

            output_path = resolve_output_path(output_path)

            if not os.path.exists(output_path):
                os.makedirs(output_path, exist_ok=True)

            final_audio_path = None
            if audio is not None:
                if hasattr(audio, '__class__') and audio.__class__.__name__ == 'LazyAudioMap':
                    final_audio_path = audio.file
                elif isinstance(audio, str):
                    final_audio_path = audio
                else:
                    final_audio_path = str(audio)

            if final_audio_path and not os.path.exists(final_audio_path):
                raise ValueError(f"audio_path: {final_audio_path} does not exist")

            profile_map = {
                "4444": "4444",
                "422": "422",
                "422 HQ": "422 HQ",
                "422 LT": "422 LT",
                "422 Proxy": "422 Proxy"
            }

            pix_fmt_map = {
                "4444": "yuva444p12le" if quantization == "12-bit" else "yuva444p10le",
                "422": "yuva422p10le",
                "422 HQ": "yuva422p10le",
                "422 LT": "yuva422p10le",
                "422 Proxy": "yuva422p10le"
            }

            profile_value = profile_map.get(profile, "4444")
            pix_fmt_value = pix_fmt_map.get(profile, "yuva444p12le")

            temp_dir = tempfile.mkdtemp(prefix="prores_video_")

            try:
                for i, img_tensor in enumerate(images):
                    img_pil = tensor2pil(img_tensor)
                    if img_pil.mode != 'RGBA':
                        img_pil = img_pil.convert('RGBA')
                    temp_path = os.path.join(temp_dir, f"frame_{i:06d}.png")
                    img_pil.save(temp_path, 'PNG')

                img_template_string = "frame_%06d.png"

                filename_with_timestamp = generate_timestamp_filename(filename_prefix)
                output_file = os.path.join(output_path, f"{filename_with_timestamp}.mov")

                ffmpeg_path = get_ffmpeg_path()
                if ffmpeg_path is None:
                    raise ValueError("FFmpeg not found. Please check if ffmpeg exists in ComfyUI-HEVC-Alpha/ffmpeg/ directory")

                if final_audio_path:
                    cmd = [
                        ffmpeg_path,
                        '-framerate', str(fps),
                        '-i', f'{temp_dir}/{img_template_string}',
                        '-i', final_audio_path,
                        '-c:v', 'prores_ks',
                        '-profile:v', profile_value,
                        '-pix_fmt', pix_fmt_value,
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        '-shortest',
                        '-y',
                        output_file
                    ]
                else:
                    cmd = [
                        ffmpeg_path,
                        '-framerate', str(fps),
                        '-i', f'{temp_dir}/{img_template_string}',
                        '-c:v', 'prores_ks',
                        '-profile:v', profile_value,
                        '-pix_fmt', pix_fmt_value,
                        '-y',
                        output_file
                    ]

                result = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

                if result.returncode != 0:
                    print(f"FFmpeg Error: {result.stderr}")
                    raise ValueError(f"FFmpeg Error: {result.stderr}")
                else:
                    alpha_support = "with Alpha" if profile == "4444" else "without Alpha"
                    print(f"Successfully created ProRes {profile} {alpha_support} ({quantization}): {output_file}")

                video_info = {
                    "source_fps": fps,
                    "source_frame_count": len(images),
                    "source_duration": len(images) / fps,
                    "source_width": images[0].shape[1],
                    "source_height": images[0].shape[0],
                    "loaded_fps": fps,
                    "loaded_frame_count": len(images),
                    "loaded_duration": len(images) / fps,
                    "loaded_width": images[0].shape[1],
                    "loaded_height": images[0].shape[0],
                }

                preview = {
                    "filename": os.path.basename(output_file),
                    "subfolder": os.path.relpath(os.path.dirname(output_file), get_comfyui_output_dir()),
                    "type": "output",
                    "format": "video/prores",
                    "frame_rate": fps,
                    "fullpath": output_file,
                }

                return {"ui": {"gifs": [preview]}, "result": (str(output_file),)}

            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)

        except Exception as e:
            raise ValueError(e)
