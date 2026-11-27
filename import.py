cartoon_script = """import os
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


def draw_cartoon_human(draw: ImageDraw.Draw, cx: int, ground_y: int, beat: float, phase: float) -> None:
    # 1. Bayangan di lantai
    shadow_w = int(68 - beat * 16)
    shadow_h = int(16 - beat * 3)
    draw.ellipse(
        (cx - shadow_w, ground_y - shadow_h // 2, cx + shadow_w, ground_y + shadow_h // 2),
        fill=(15, 23, 42)
    )

    bounce = int(abs(np.sin(phase)) * (10 + beat * 28))
    sway_x = int(np.sin(phase * 0.5) * (6 + beat * 14))
    tilt = int(np.sin(phase) * (5 + beat * 10))

    hip_x = cx + sway_x
    hip_y = ground_y - 95 - bounce

    shoulder_x = hip_x + tilt
    shoulder_y = hip_y - 78

    head_x = shoulder_x + int(tilt * 0.6)
    head_y = shoulder_y - 42

    # 2. Kaki kiri & kanan (celana kartun + sepatu)
    left_foot_x = hip_x - 24 - int(np.sin(phase) * (14 + beat * 20))
    left_foot_y = ground_y - 12 - int(max(0.0, np.cos(phase)) * (12 + beat * 18))

    right_foot_x = hip_x + 24 + int(np.sin(phase) * (14 + beat * 20))
    right_foot_y = ground_y - 12 - int(max(0.0, -np.cos(phase)) * (12 + beat * 18))

    draw.line((hip_x - 12, hip_y, left_foot_x, left_foot_y), fill=(30, 64, 175), width=22)
    draw.line((hip_x + 12, hip_y, right_foot_x, right_foot_y), fill=(37, 99, 235), width=22)

    # Sepatu kiri & kanan
    draw.rounded_rectangle(
        (left_foot_x - 18, left_foot_y - 8, left_foot_x + 22, left_foot_y + 12),
        radius=6, fill=(239, 68, 68), outline=(15, 23, 42), width=3
    )
    draw.rounded_rectangle(
        (right_foot_x - 16, right_foot_y - 8, right_foot_x + 24, right_foot_y + 12),
        radius=6, fill=(239, 68, 68), outline=(15, 23, 42), width=3
    )

    # 3. Badan / kaos karakter kartun
    torso_polygon = [
        (shoulder_x - 30, shoulder_y),
        (shoulder_x + 30, shoulder_y),
        (hip_x + 24, hip_y + 6),
        (hip_x - 24, hip_y + 6),
    ]
    draw.polygon(torso_polygon, fill=(249, 115, 22), outline=(15, 23, 42))

    # 4. Lengan kiri & kanan (bergerak ekspresif mengikuti irama)
    left_hand_x = shoulder_x - 52
    left_hand_y = shoulder_y + 26 - int(np.sin(phase + 0.7) * (24 + beat * 42))

    right_hand_x = shoulder_x + 52
    right_hand_y = shoulder_y + 26 + int(np.sin(phase + 0.7) * (24 + beat * 42))

    draw.line((shoulder_x - 28, shoulder_y + 10, left_hand_x, left_hand_y), fill=(253, 186, 116), width=14)
    draw.line((shoulder_x + 28, shoulder_y + 10, right_hand_x, right_hand_y), fill=(253, 186, 116), width=14)

    # Telapak tangan bulat
    draw.ellipse((left_hand_x - 10, left_hand_y - 10, left_hand_x + 10, left_hand_y + 10),
                 fill=(254, 215, 170), outline=(15, 23, 42), width=3)
    draw.ellipse((right_hand_x - 10, right_hand_y - 10, right_hand_x + 10, right_hand_y + 10),
                 fill=(254, 215, 170), outline=(15, 23, 42), width=3)

    # 5. Kepala kartun + rambut + mata + senyum
    head_r = 34
    draw.ellipse(
        (head_x - head_r, head_y - head_r, head_x + head_r, head_y + head_r),
        fill=(254, 215, 170), outline=(15, 23, 42), width=4
    )

    # Rambut jambul kartun
    draw.pieslice(
        (head_x - head_r - 2, head_y - head_r - 10, head_x + head_r + 2, head_y + 4),
        start=180, end=360, fill=(51, 65, 85), outline=(15, 23, 42), width=3
    )

    # Mata kiri & kanan
    eye_y = head_y - 2
    draw.ellipse((head_x - 15, eye_y - 7, head_x - 3, eye_y + 7), fill=(255, 255, 255), outline=(15, 23, 42), width=2)
    draw.ellipse((head_x + 3, eye_y - 7, head_x + 15, eye_y + 7), fill=(255, 255, 255), outline=(15, 23, 42), width=2)

    pupil_dx = int(np.sin(phase * 0.5) * 3)
    draw.ellipse((head_x - 10 + pupil_dx, eye_y - 3, head_x - 6 + pupil_dx, eye_y + 3), fill=(15, 23, 42))
    draw.ellipse((head_x + 7 + pupil_dx, eye_y - 3, head_x + 11 + pupil_dx, eye_y + 3), fill=(15, 23, 42))

    # Mulut senyum / terbuka saat beat tinggi
    if beat > 0.45:
        mouth_h = int(6 + beat * 10)
        draw.ellipse((head_x - 9, head_y + 10, head_x + 9, head_y + 10 + mouth_h),
                     fill=(225, 29, 72), outline=(15, 23, 42), width=2)
    else:
        draw.arc((head_x - 11, head_y + 6, head_x + 11, head_y + 20),
                 start=15, end=165, fill=(15, 23, 42), width=3)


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
    cx = WIDTH // 2
    ground_y = int(HEIGHT * 0.78)

    try:
        for frame_idx in range(total_frames):
            start = frame_idx * samples_per_frame
            chunk = audio_samples[start:start + samples_per_frame]
            amp = float(np.mean(np.abs(chunk))) if len(chunk) > 0 else 0.0
            beat = min(1.0, amp * 3.2)
            phase = frame_idx * 0.25

            # Latar langit & panggung kartun
            img = Image.new("RGB", (WIDTH, HEIGHT), (186, 230, 253))
            draw = ImageDraw.Draw(img)

            # Awan dekoratif sederhana
            cloud_offset = int((frame_idx * 1.2) % (WIDTH + 240)) - 120
            for offset_x in [180, 620, 1020]:
                gx = ((offset_x + cloud_offset) % (WIDTH + 220)) - 110
                gy = 120 if offset_x != 620 else 90
                draw.ellipse((gx, gy, gx + 110, gy + 45), fill=(255, 255, 255))
                draw.ellipse((gx + 28, gy - 18, gx + 82, gy + 28), fill=(255, 255, 255))

            # Tanah / panggung di bagian bawah
            draw.rectangle((0, ground_y, WIDTH, HEIGHT), fill=(134, 239, 172))
            draw.line((0, ground_y, WIDTH, ground_y), fill=(22, 163, 74), width=5)

            # Karakter manusia bergaya kartun
            draw_cartoon_human(draw, cx, ground_y, beat, phase)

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
    print(f"Selesai membuat animasi kartun {OUT_VIDEO} ({DURATION_SEC}s @ {FPS}fps)")


if __name__ == "__main__":
    main()
"""

with open("yt_anim_5m.py", "w", encoding="utf-8") as f:
    f.write(cartoon_script)

compile(cartoon_script, "yt_anim_5m.py", "exec")
print("Updated yt_anim_5m.py to cartoon human style successfully!")
