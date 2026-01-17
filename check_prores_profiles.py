import os
import subprocess

print("=== 检查 FFmpeg ProRes Profile 支持 ===\n")

cmd = [
    'ffmpeg',
    '-h',
    'encoder=prores_ks'
]

result = subprocess.run(cmd, capture_output=True, text=True)

print("ProRes 编码器支持的选项:")
print(result.stdout[:3000] if len(result.stdout) > 3000 else result.stdout)
