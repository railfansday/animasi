import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw

VIDEO_URL = os.environ.get("YT_VIDEO_URL", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
DURATION_SEC = int(os.environ.get("ANIM_DURATION_SEC", "300"))  # Default 5 menit (300 detik)
FPS = int(os.environ.get("ANIM_FPS", "20"))
WIDTH, HEIGHT = 1280, 720
SAMPLE_RATE = 22050

RAW_AUDIO = "temp_5min.raw"
OUT_VIDEO = "animasi_5_menit.mp4"


def extract_audio_raw(url: str, duration: int, out_raw: str) -> None:
    cmd = (
        f'yt-dlp -f "bestaudio/best" --no-playlist -o - "{url}" | '
        f'ffmpeg -loglevel error -t {duration} -i pipe:0 '
        f'-f s16le -ac 1 -ar {SAMPLE_RATE} "{out_raw}"'
    )
    subprocess.run(cmd, shell=True, check=False)


def render_animation(audio_samples: np.ndarray, out_mp4: str) -> None:
    total_frames = DURATION_SEC * FPS
    samples_per_frame = max(1, len(audio_samples) // total_frames)

    cmd_encode = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24",
        "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
        "-pix_fmt", "yuv420p", out_mp4
    ]

    proc = subprocess.Popen(cmd_encode, stdin=subprocess.PIPE)
    cx, cy = WIDTH // 2, HEIGHT // 2

    try:
        for frame_idx in range(total_frames):
            start = frame_idx * samples_per_frame
            chunk = audio_samples[start:start + samples_per_frame]
            amp = float(np.mean(np.abs(chunk))) if len(chunk) > 0 else 0.0

            img = Image.new("RGB", (WIDTH, HEIGHT), (12, 16, 28))
            draw = ImageDraw.Draw(img)

            radius = int(60 + min(1.0, amp * 3.0) * 220)
            hue_shift = int((frame_idx / max(1, total_frames)) * 255)
            ring_color = (56 + (hue_shift % 180), 189 - (hue_shift % 120), 248)
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=ring_color, width=6)

            num_bars = 32
            bar_w = 18
            gap = 8
            total_w = num_bars * (bar_w + gap)
            start_x = cx - total_w // 2
            step = max(1, len(chunk) // num_bars) if len(chunk) > 0 else 1

            for b in range(num_bars):
                seg = chunk[b * step:(b + 1) * step] if len(chunk) > 0 else np.array([0.0])
                val = min(1.0, float(np.mean(np.abs(seg))) * 3.5)
                bar_h = max(10, int(val * 220))
                x0 = start_x + b * (bar_w + gap)
                y0 = cy - bar_h // 2
                draw.rounded_rectangle((x0, y0, x0 + bar_w, y0 + bar_h), radius=6, fill=(59, 130, 246))

            proc.stdin.write(img.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()


def main():
    extract_audio_raw(VIDEO_URL, DURATION_SEC, RAW_AUDIO)
    if os.path.exists(RAW_AUDIO) and os.path.getsize(RAW_AUDIO) > 0:
        audio = np.fromfile(RAW_AUDIO, dtype=np.int16).astype(np.float32)
        peak = np.max(np.abs(audio))
        if peak > 0:
            audio = audio / peak
    else:
        audio = np.zeros(SAMPLE_RATE * DURATION_SEC, dtype=np.float32)

    render_animation(audio, OUT_VIDEO)
    if os.path.exists(RAW_AUDIO):
        os.remove(RAW_AUDIO)
    print(f"Selesai membuat {OUT_VIDEO} ({DURATION_SEC}s @ {FPS}fps)")


if __name__ == "__main__":
    main()
