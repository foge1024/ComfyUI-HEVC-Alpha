import os
import urllib.request
import zipfile


def download_progress_hook(block_num, block_size, total_size):
    """Download progress callback function"""
    downloaded = block_num * block_size
    if total_size > 0:
        percent = downloaded * 100.0 / total_size
        print(f"\r[ComfyUI-HEVC-Alpha] Downloading: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='', flush=True)


def ensure_ffmpeg():
    """Ensure ffmpeg exists, download if not found"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    ffmpeg_dir = os.path.join(current_dir, 'ffmpeg')
    ffmpeg_path = os.path.join(ffmpeg_dir, 'ffmpeg.exe')
    
    if os.path.exists(ffmpeg_path):
        print(f"[ComfyUI-HEVC-Alpha] FFmpeg already exists: {ffmpeg_path}")
        return
    
    print(f"[ComfyUI-HEVC-Alpha] FFmpeg not found, downloading...")
    
    os.makedirs(ffmpeg_dir, exist_ok=True)
    
    download_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
    zip_path = os.path.join(ffmpeg_dir, "ffmpeg.zip")
    
    try:
        if os.path.exists(zip_path):
            print(f"[ComfyUI-HEVC-Alpha] FFmpeg zip already exists: {zip_path}")
            print(f"[ComfyUI-HEVC-Alpha] Using existing zip file, skipping download...")
        else:
            print(f"[ComfyUI-HEVC-Alpha] Downloading from: {download_url}")
            urllib.request.urlretrieve(download_url, zip_path, reporthook=download_progress_hook)
            print()
            print(f"[ComfyUI-HEVC-Alpha] Downloaded to: {zip_path}")
        
        print("[ComfyUI-HEVC-Alpha] Extracting FFmpeg...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for member in zip_ref.namelist():
                if member.startswith('ffmpeg-master-latest-win64-gpl/bin/') and not member.endswith('/'):
                    new_filename = member.replace('ffmpeg-master-latest-win64-gpl/bin/', '')
                    target_path = os.path.join(ffmpeg_dir, new_filename)
                    print(f"[ComfyUI-HEVC-Alpha] Extracting: {new_filename} to {target_path}")
                    with zip_ref.open(member) as source:
                        with open(target_path, 'wb') as target:
                            target.write(source.read())
        
        print("[ComfyUI-HEVC-Alpha] Cleaning up...")
        os.remove(zip_path)
        
        print(f"[ComfyUI-HEVC-Alpha] FFmpeg installed successfully: {ffmpeg_path}")
    except Exception as e:
        print(f"[ComfyUI-HEVC-Alpha] Failed to download FFmpeg: {e}")


ensure_ffmpeg()

from .nodes_map import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']
