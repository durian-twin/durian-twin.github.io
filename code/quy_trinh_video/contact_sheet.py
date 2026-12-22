#!/usr/bin/env python
"""Contact sheet PNG (3×3) cho mỗi video quá trình: lấy 9 khung từ chính tệp MP4 đã dựng.
    .venv/bin/python work/cf_demo/tools/contact_sheet.py"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/path/to/durian")
VD = ROOT / "work/cf_demo/videos/process"
TMP = ROOT / "work/cf_demo/tmp"
VIDEOS = ["process_1_cay_that_co_qua", "process_2_cay_gia_lap_co_qua", "process_3_cay_khong_qua"]
TIMES = [2, 10, 24, 40, 56, 64, 71, 78, 83]   # giữa các cảnh: mở, b1, b2, b3, b4 (giữa/cuối), b5a, b5b
NHAN = ["Mở đầu", "Bước 1", "Bước 2", "Bước 3", "Bước 4 (chấm)", "Bước 4 (quả)", "Bước 5", "Giới hạn", "Giới hạn"]
F = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 30)

for v in VIDEOS:
    mp4 = VD / (v + ".mp4")
    if not mp4.exists():
        continue
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)]))
    ts = [min(t, dur - 0.5) for t in TIMES[:8]]
    ims = []
    for i, t in enumerate(ts):
        out = TMP / f"cs_{v}_{i}.png"
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-y", "-v", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(out)], check=True)
        ims.append(Image.open(out).convert("RGB").resize((640, 360), Image.LANCZOS))
        out.unlink()
    W = Image.new("RGB", (1920 + 8, 1080 + 8 + 60), (14, 18, 23))
    d = ImageDraw.Draw(W)
    d.text((10, 14), f"{v}.mp4 · {dur:.1f} s · 8 khung đại diện (tại giây " + ", ".join(f"{t:.0f}" for t in ts) + ")", font=F, fill=(240, 243, 247))
    for i, im in enumerate(ims):
        W.paste(im, (4 + (i % 3) * 640, 60 + 4 + (i // 3) * 360))
    # ô thứ 9: ghi chú
    d.rectangle((4 + 2 * 640, 60 + 4 + 2 * 360, 4 + 3 * 640, 60 + 4 + 3 * 360), outline=(52, 64, 78), width=2)
    d.text((4 + 2 * 640 + 20, 60 + 4 + 2 * 360 + 20), "Hình dựng bằng CPU\n(numpy/OpenCV/PIL + ffmpeg),\nkhông chạy lại SAM 3/Pi4.\nChỗ nào minh hoạ đã ghi\nchữ MINH HOẠ trên hình.", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", 26), fill=(180, 190, 200), spacing=8)
    W.save(VD / (v + "_contact_sheet.png"))
    print("ok", v)
