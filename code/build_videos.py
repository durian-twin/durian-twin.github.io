#!/usr/bin/env python3
"""Dựng videos.html (trang xem video, mở offline) từ các tệp trong assets/video/. Chạy ở thư mục gốc gói: python3 code/build_videos.py"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "assets/video"
GROUPS = [
    ("gia_lap_goc", "Video giả lập (GỐC, không edit)",
     "Video quay trong thế giới Unity, 1080×1920 (dọc), 12 khung/giây, đúng tệp đi vào pipeline. Tên tệp ghi cây, giai đoạn và đáp án quả. Không cắt, không nén, không chữ chồng."),
    ("quy_trinh", "Ba video quy trình từ đầu đến cuối pipeline",
     "1920×1080, 84 s. Dựng bằng CPU từ kết quả đã có của một lần chạy (nhật ký và ảnh thật); chỗ minh hoạ có nhãn MINH HOẠ. Mã dựng: code/quy_trinh_video/."),
    ("ket_qua_twin", "Ba video kết quả trên Durian Twin",
     "Quay màn hình Twin công khai: bấm từng quả (tự bay tới), khung Mặt nạ, bản 3DGS. Chữ chú thích do script chèn (code/quay_twin/quay_twin.js)."),
    ("vuon_unity", "Toàn cảnh vườn Unity",
     "12 cây, mỗi cây một giai đoạn (cây non → ra hoa → có quả) và tua thời gian một cây. Cảnh mô phỏng, không phải vườn thật."),
]
out = []
for d, title, note in GROUPS:
    fs = sorted((V / d).glob("*.mp4"))
    cards = "".join(
        f'<figure><video controls preload="metadata" playsinline src="assets/video/{d}/{escape(f.name)}"></video>'
        f'<figcaption>{escape(f.stem)}<br><span>{f.stat().st_size / 1e6:.0f} MB</span></figcaption></figure>' for f in fs)
    out.append(f'<section><h2>{escape(title)}</h2><p>{escape(note)}</p><div class="g">{cards}</div></section>')
page = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video · Durian Twin</title><style>
body{{margin:0;font:16px/1.5 'Be Vietnam Pro',Arial,sans-serif;background:#F6F3E8;color:#12261B;padding:24px 32px}}
a{{color:#277A4E}}h1{{margin:0 0 4px}}h2{{margin:32px 0 4px;color:#1F3D2C}}p{{margin:0 0 12px;color:#4D5C51;max-width:900px}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}}
figure{{margin:0;background:#fff;border:1px solid #CFC8AC;border-radius:12px;padding:10px}}
video{{width:100%;max-height:420px;background:#000;border-radius:8px}}
figcaption{{font-size:13px;word-break:break-all;margin-top:6px}}figcaption span{{color:#4D5C51}}
</style></head><body><h1>Video · Durian Twin</h1><p><a href="index.html">← về trang chính</a> · Mở bằng Chrome/Edge/Firefox; video tải khi bấm phát.</p>
{''.join(out)}</body></html>"""
(ROOT / "videos.html").write_text(page, "utf-8")
print("videos.html:", sum(len(list((V / g[0]).glob('*.mp4'))) for g in GROUPS), "video")
