import os
import subprocess
import json
import torch
import numpy as np
from PIL import Image


def tensor2pil(image):
    """将 ComfyUI 图像张量转换为 PIL 图像"""
    if image.ndim == 4:
        image = image.squeeze(0)
    if image.shape[-1] == 4:
        pass
    elif image.shape[-1] == 3:
        image = np.concatenate([image, np.ones((image.shape[0], image.shape[1], 1), dtype=np.float32)], axis=-1)
    if isinstance(image, torch.Tensor):
        image = image.cpu().numpy()
    image = (image * 255.0).clip(0, 255).astype(np.uint8)
    return Image.fromarray(image)


def pil2tensor(image):
    """将 PIL 图像转换为 ComfyUI 图像张量"""
    image = np.array(image).astype(np.float32) / 255.0
    if image.ndim == 2:
        image = image[:, :, np.newaxis]
    if image.shape[-1] == 3:
        image = np.concatenate([image, np.ones((image.shape[0], image.shape[1], 1), dtype=np.float32)], axis=-1)
    return torch.from_numpy(image).unsqueeze(0)


def get_image_size(image_path):
    """获取图像尺寸"""
    with Image.open(image_path) as img:
        return img.size


def generate_template_string(filename):
    """生成 FFmpeg 图像序列模板字符串"""
    if filename.startswith('frame_'):
        return 'frame_%06d.png'
    elif filename.startswith('img_'):
        return 'img_%06d.png'
    elif filename.startswith('image_'):
        return 'image_%06d.png'
    else:
        return '%06d.png'


def getVideoInfo(video_path):
    """获取视频信息"""
    cmd = [
        'ffprobe',
        '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,r_frame_rate,duration,nb_frames',
        '-of', 'json',
        video_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Failed to get video info: {result.stderr}")

    info = json.loads(result.stdout)

    if 'streams' not in info or len(info['streams']) == 0:
        raise RuntimeError("No video stream found")

    stream = info['streams'][0]

    width = stream.get('width', 0)
    height = stream.get('height', 0)
    r_frame_rate = stream.get('r_frame_rate', '30/1')
    duration = stream.get('duration', 0)
    nb_frames = stream.get('nb_frames', 0)

    fps = eval(r_frame_rate) if '/' in r_frame_rate else float(r_frame_rate)

    return {
        'width': width,
        'height': height,
        'fps': fps,
        'duration': duration,
        'nb_frames': nb_frames
    }
