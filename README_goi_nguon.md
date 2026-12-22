# Durian Twin: mã nguồn HTML kèm assets (22/12/2026)

Gói gửi anh Long: slide dạng HTML thuần, trang xem video, và mã đã dùng để làm các video. Mở `index.html` bằng trình duyệt (không cần server).

## Có gì

| Thư mục/tệp | Nội dung |
|---|---|
| `index.html` | trang chính, dẫn tới mọi thứ |
| `slides.html` | trình chiếu 20 slide (một tệp; ← → · N ghi chú · F toàn màn hình · P in PDF) |
| `project/` | NGUỒN slide: `deck.json`, `deck.css`, `slides/*.html` (ảnh trỏ `../../assets/img/`) |
| `videos.html` | trang xem 17 video |
| `assets/img/` | 11 ảnh dùng trong slide (9 ảnh được dùng, 2 ảnh dự phòng) |
| `assets/video/gia_lap_goc/` | 10 video giả lập GỐC (1080×1920, 12 khung/giây), không edit/nén |
| `assets/video/quy_trinh/` | 3 video quy trình 84 s |
| `assets/video/ket_qua_twin/` | 3 video quay màn hình Durian Twin |
| `assets/video/vuon_unity/` | video toàn cảnh vườn Unity (143 s) |
| `code/build_html.py`, `code/build_videos.py` | dựng lại `slides.html`, `videos.html` (chỉ cần Python 3) |
| `code/quy_trinh_video/` | mã dựng 3 video quy trình + `README.md` (nguồn từng số) |
| `code/twin_web/` | giao diện web Twin (HTML/JS/three.js) |
| `code/quay_twin/quay_twin.js` | script chèn chú thích + tự bấm quả khi quay Twin |
| `code/demo_mau/` | `showcase_build.py`, `twin_front.py`, `showcase.json` (9 cây mẫu) |

## Lưu ý trung thực
- **Video quy trình không phải HTML.** Mã dựng là Python (numpy, OpenCV, PIL) vẽ từng khung rồi ghép bằng ffmpeg; chỉ đọc kết quả đã có của một lần chạy, không chạy lại SAM 3/Pi4/3DGS. Chỗ minh hoạ có nhãn "MINH HOẠ" trên hình. Muốn chạy lại cần cả kho dữ liệu `durian/` (đường dẫn trong `README.md` của thư mục đó).
- **Twin web cần server dữ liệu**, không mở offline được. Bản chạy sẵn: link Cloudflare (đổi mỗi lần bật lại).
- **Cây trên Twin công khai là bản sao cây đã dựng trước**, chưa chạy lại full pipeline (v21, v10 dựng 25/11; cây vườn 29/11 dựng 4/12; cây giả lập dựng 22/12). Số quả là số máy đếm; chỉ video 21 có đếm tay (7–8).
- Chữ slide dùng Be Vietnam Pro (tải từ Google Fonts khi có mạng; không có mạng thì dùng Arial).
- Video giả lập "gốc" là đúng tệp `video.mp4` mà pipeline đọc (không cắt, không nén). Dung lượng cả gói ~950 MB, phần lớn là video (hard link, không nhân đôi trên ổ đĩa).

## Dựng lại
```
python3 code/build_html.py      # project/ -> slides.html
python3 code/build_videos.py    # assets/video/ -> videos.html
```
