# Quy trình xử lý: HTML + video nguồn (3 ca)

Gói này để **tự sửa lại** 3 video quy trình. Chữ và hình đã tách riêng:

| Thư mục / tệp | Là gì |
|---|---|
| `index.html` | Trình phát: chạy lần lượt các cảnh như video quy trình cũ (mở đầu → bước 1–4 → kết quả → giới hạn). Mở thẳng bằng Chrome, không cần máy chủ. |
| `noi_dung.js` | **Toàn bộ chữ và số** trên màn hình. Sửa ở đây rồi bấm F5. |
| `video/` | Video nguồn, **không chữ**: mỗi bước pipeline một video + video gốc của từng ca. |
| `anh/` | Ảnh bằng chứng ở cảnh kết quả (ảnh cận quả, khung video). Không chữ. |

## Cách dùng
- Mở `index.html`. Thanh trên cùng: chọn ca 1/2/3, ◀ ▶ đổi cảnh, "Tự chạy" (cảnh bước tự sang khi hết video, cảnh chữ đứng `giay` giây).
- Phím: ← → đổi cảnh · 1 2 3 đổi ca · H ẩn/hiện thanh điều khiển · F toàn màn hình · Space dừng/chạy video.
- Muốn ra video: mở toàn màn hình, ẩn thanh (H), bấm "Từ đầu" rồi quay màn hình (OBS, Xbox Game Bar…). Khung cố định 1920×1080, tự co theo màn hình.
- Đổi tốc độ video: thêm `<script>window.TOC_DO = 2</script>` trước dòng `noi_dung.js` trong `index.html`.

## Video trong `video/`
| Tệp | Nội dung |
|---|---|
| `quytrinh_raw_ca*_1_khung.mp4` | Bước 1: khung ảnh tách từ video, đúng tốc độ khung pipeline dùng. |
| `quytrinh_raw_ca*_2_sam3.mp4` | Bước 2: cùng khung, phủ mặt nạ SAM 3 (mỗi màu một mặt nạ), không số. |
| `quytrinh_raw_ca*_3_pi4.mp4` | Bước 3: đám điểm Pi4 xoay một vòng + đường đi của điện thoại (xanh dương). 1920×1080. |
| `quytrinh_raw_ca*_4_gop_qua.mp4` | Bước 4: đám điểm mờ + các lần thấy quả, mỗi quả một màu, đỏ = bị loại; hình cầu quả vẽ to 2,4 lần cho dễ thấy. |
| `quytrinh_raw_ca1_..._0_video_goc.mov` | Video gốc ca 1 (HEVC 4K HDR): đã bỏ tiếng và siêu dữ liệu. Trình duyệt trên Windows có thể không phát, mở bằng VLC. |
| `cay1_dao_nang_sang_12fps.mp4` | Video gốc ca 2, quay trong Unity, đúng tệp đi vào pipeline. |
| `quytrinh_raw_ca3_..._0_video_goc.mp4` | Video gốc ca 3: đã bỏ tiếng, GPS và siêu dữ liệu. |

Ca 3 (cây không quả) không có video bước 2 và bước 4: SAM 3 không ra mặt nạ quả nào nên không có gì để tô và gộp.

## Nguồn số liệu
Chữ và số trong `noi_dung.js` lấy tự động từ tệp kết quả của lần chạy thật (cùng nguồn với 3 video cũ):
ca 1 video 21 (cây thật có quả, người đếm tay 7–8 quả), ca 2 cây giả lập Unity (đáp án 32 quả, máy đếm 48),
ca 3 Cây 3 vườn 29/11 (chưa có trái lúc quay). Ô "Nhật ký thật" là dòng nhật ký của chương trình, đã ẩn đường dẫn máy.
Sửa chữ thoải mái, nhưng đổi **số** thì số sẽ không còn khớp tệp kết quả.
