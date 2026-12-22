# Ba video "quá trình xử lý từ đầu đến cuối" (đếm quả sầu riêng)

Mỗi video kể trọn một lần chạy: video điện thoại → tách khung → SAM 3 tìm quả → Pi4 dựng 3D → gộp quả trong 3D (khử trùng) → số quả cuối, bằng chứng, giới hạn.

**Không chạy lại SAM 3, Pi4 hay 3DGS** và không dùng GPU. Mọi số, mặt nạ, đường máy, đám điểm, vị trí quả đều đọc từ kết quả đã có; hình được vẽ bằng CPU (numpy + OpenCV + PIL, ghép bằng ffmpeg). Mã ở `work/cf_demo/tools/` (`render_process.py` là bộ dựng chính). Chạy lại: `.venv/bin/python work/cf_demo/tools/render_process.py <1|2|3>`.

## Thông số chung

| | |
|---|---|
| Khung hình | 1920×1080, 30 fps, H.264 (High) yuv420p, `+faststart` |
| Độ dài | 84,0 s mỗi video (mở đầu 4 · tách khung 11 · SAM 3 18 · Pi4 16 · gộp 18 · kết quả 8 · giới hạn 9) |
| Bố cục | trái: khung dọc từ video điện thoại (kèm mặt nạ); phải: kết quả bước hiện tại; trên: thanh 5 bước; dưới: câu chú thích lớn + "nhật ký thật" trượt |
| Chữ | Noto Sans (giao diện), DejaVu Sans Mono (nhật ký). Mỗi khung một câu + một việc |

## Tệp

| Video | Dung lượng | Độ dài | Contact sheet |
|---|---|---|---|
| `process_1_cay_that_co_qua.mp4` | 37,8 MB | 84,0 s | `process_1_cay_that_co_qua_contact_sheet.png` |
| `process_2_cay_gia_lap_co_qua.mp4` | 29,4 MB | 84,0 s | `process_2_cay_gia_lap_co_qua_contact_sheet.png` |
| `process_3_cay_khong_qua.mp4` | 39,8 MB | 84,0 s | `process_3_cay_khong_qua_contact_sheet.png` |

Tổng 107 MB (mỗi video dưới 60 MB).

---

## Video 1 · Cây thật có quả (video 21, iPhone, 38,8 s)

Kết quả hiện trên video: **máy đếm 8 quả**; người đếm tay 7–8; khoảng máy ước lượng 8–9; thấy từ 3 khung trở lên: 8. Chuỗi gộp: 784 mặt nạ SAM 3 → 460 quan sát 3D → 8 quả.

| Bước | Tệp nguồn (đường dẫn từ gốc dự án) | Số/ảnh lấy ở đâu |
|---|---|---|
| Khung trái | `twin/data/trees/v21/frames/m_f_NNNN.jpg` (233 khung 540×960, 6 khung/giây) | khung do pipeline tách; video gốc `videos/Device 1/21.MOV` chỉ đọc, không giải mã lại (HEVC 4K HLG) |
| 1 Tách khung | `work/e2e/v21/times.tsv`, `twin/data/trees/v21/frames/` | **27 s** là giờ của lần chạy thử 10/12 trên cùng video (ghi rõ "chạy thử 10/12" trên hình) |
| 2 SAM 3 | `work/det/sam3_video.npz` (mặt nạ `labels`), `work/det/sam3.log` | 14 vật thể, 784 mặt nạ (đếm từ `det_frame`), 372 s, VRAM 4,1 GB; dòng nhật ký là dòng thật của `sam3.log` |
| 3 Pi4 | `work/recon/pi4_stream.npz` (windows/residuals/seconds), `work/recon/pi4_stream.frames.json`, `twin/data/trees/v21/cloud.ply`, `twin/data/trees/v21/twin.json` (233 camera) | 176 s. Dòng nhật ký Pi4 **dựng lại theo khuôn nhật ký từ mảng trong npz** và đề nhãn "SỐ LIỆU THẬT" (không có tệp nhật ký Pi4 gốc của lần chạy này) |
| 4 Gộp | `scripts/fruitcount.py` (`load`, `observations`: nâng mặt nạ lên 3D), `work/fused/pi4_stream/fruits.json`, `work/fused_stream.log`, `twin/data/trees/v21/twin.json` | 460 quan sát = `n_obs` trong `fruits.json` (khớp); 455/460 quan sát được gán vào quả; đổi hệ fused → twin bằng phép đồng dạng khớp tâm quả, sai số 0,0000 m; thời gian bước này **không được ghi** (hiện "không ghi giờ") |
| 5 Kết quả | `twin/data/trees/v21/twin.json` (`fruit_summary`, đường kính, số khung), ảnh cận `twin/data/trees/v21/fruits/NN/crop_*.jpg` | 8 ô ảnh cận (mỗi quả lấy ảnh sáng nhất trong các crop) kèm Ø và số khung thấy |
| "Người đếm tay 7–8" | nêu trong yêu cầu giao việc; ghi tại `plans/plan_thay_pi4.md` (dòng 22) và `experiments/problem_4_3d_association_tracking/124_scale_free_fruit_merge_rule/README.md` (dòng 47) | **không có tệp kết quả đếm tay gốc**; hình chỉ dùng để so sánh |

Giới hạn ghi trên video: video chỉ phủ 57° quanh cây (mặt khuất có thể còn quả); thang đo 3D có thể lệch ±10%; mới 1 cây, 1 video.

## Video 2 · Cây giả lập (Unity) có quả, qua pipeline app thật

Kết quả hiện trên video: **máy đếm 48 quả, đáp án Unity 32: trúng 32, sót 0, ĐẾM THỪA 16 QUẢ.** Chuỗi gộp: 1995 mặt nạ SAM 3 → 1238 quan sát 3D → 48 quả.

Gốc ca: `work/sim_unity/bo2/app/cay1_dao_nang_sang_12fps` (viết tắt `S1`), cây ở `…/tmp/sim_cay1_dao_nang_sang_12fps/` (`T1`), twin ở `S1/build/fruit_attach/sim_cay1_dao_nang_sang_12fps_qua/` (`FA`).

| Bước | Tệp nguồn | Số/ảnh lấy ở đâu |
|---|---|---|
| Khung trái | `work/sim_unity/bo2/app/trees/sim_cay1_dao_nang_sang_12fps/frames/m_f_NNNN.jpg` (100 khung) | video Unity `work/sim_unity/bo2/quay/cay1_dao_nang_sang_12fps/video.mp4` (1080×1920, 45,2 s) |
| 1 Tách khung | `S1/build/frames.log` | 2,21 khung/giây, 100 khung, **1 s** |
| 2 SAM 3 | `T1/outer/sam3.npz`, `S1/build/wood.log` | 1995 mặt nạ trên 100 khung; **44 s** là lượt chung (thân, cành, quả cùng một lần chạy) |
| 3 Pi4 | `T1/outer/pi4_stream.npz`, `T1/outer/pi4_stream.frames.json`, `FA/cloud.ply` (400 nghìn điểm), `FA/twin.json` (100 camera), `S1/build/pi4.log`, `S1/thoi_gian.json` | **49 s** (app) |
| 4 Gộp | `scripts/fruitcount.py`, `T1/outer_fruit/fused/fruits.json`, `S1/build/fruits.log` | 1238 quan sát = `n_obs`; 1145/1238 được gán vào quả; **21 s** (gộp + gắn quả vào cây) |
| 5 Kết quả | `S1/cham.json` (chấm với đáp án Unity), `S1/qua.jpg` (48 ô ảnh cận), `S1/qua_that.jpg`, `S1/phan_tich_qua.json`, `S1/thoi_gian.json` | viền xanh 32 ô = quả có thật, viền đỏ 16 ô = quả đếm thừa (chương trình kiểm số ô xanh = `qua_trung`) |

Giới hạn ghi trên video: 16 quả thừa chỉ thấy rất ít khung (trung vị 3, nhiều nhất 12) so với quả trúng (trung vị 35); máy báo quả to hơn thật 10,8%; đây là cây giả lập, chưa phải cây thật.

## Video 3 · Cây thật không quả (Cây 3, vườn 29/11)

**Lý do chọn cây thật (không dùng cây giả lập ra hoa):** Cây 3 có đủ khung, đám điểm, camera và nhật ký thật của SAM 3, Pi4 và gộp; vườn 29/11 chưa có trái lúc quay nên đáp án 0 quả là đúng.

Kết quả hiện trên video: **0 quả.** SAM 3 xem 240 khung: 0 mặt nạ, 0 phát hiện.

| Bước | Tệp nguồn | Số/ảnh lấy ở đâu |
|---|---|---|
| Khung trái | `twin/data/trees/t03_20261129_full/frames/m_f_NNNN.jpg` (240 khung, 3,97 khung/giây) | video gốc `videos/Trees/tree-03_durian-mature/T03_090948_xiaomi_walk-around.mp4` (60,4 s), chỉ đọc |
| 1 Tách khung | dòng lệnh ghi lại theo tham số thật (fps 3,97, 240 khung) | **không có giờ ghi** cho bước này |
| 2 SAM 3 | `work/trees_build/t03/fruit.log` | mọi đoạn video đều "0 objects"; **131 s**; các ô đoạn lấy từ dòng nhật ký thật |
| 3 Pi4 | `work/trees_build/t03/pi4.log`, `twin/data/trees/t03_20261129_full/{cloud.ply,twin.json,frames.json}` | **116 s** (video vòng ngoài, 240 khung). Đám điểm cuối (1,12 triệu điểm) đã ghép thêm 2 video sát thân; đường xanh chỉ là video đi vòng |
| 4 Gộp | `work/trees_build/t03/twin0.log`, `work/trees_build/t03/merge.log` | 0 → 0 → 0; "không có mặt nạ nào để gộp"; **không ghi giờ** |
| 5 Kết quả | `twin.json` (`fruit_summary`: thấy 0, nhiều góc 0, ước lượng 0–0), `frames/` | 12 khung đều nhau làm bằng chứng ảnh; số 0 lấy từ tệp kết quả |

Giới hạn ghi trên video: 0 mặt nạ chưa chứng minh được 0 quả (quả nhỏ hoặc bị lá che có thể sót); video phủ khoảng 238° quanh cây; mới thử 1 cây không quả, chưa nói được tỉ lệ báo nhầm chung. Bằng chứng "cây chưa có trái" dựa trên SAM 3 và ghi chú vườn 29/11.

---

## Phần MINH HOẠ (đã ghi chữ "MINH HOẠ" hoặc ghi chú ngay trên hình)

1. **Thứ tự điểm hiện dần ở bước 3.** Đám điểm cuối cùng là thật. Thứ tự hiện là quy tắc đơn giản: một điểm hiện ở khung đầu tiên mà camera (nhìn về trục cây, nửa góc nhìn 38°, cách dưới 2,2 lần khoảng cách trung vị) thấy nó. Pi4 thật không dựng theo thứ tự này.
2. **Chuyển động chấm bay về tâm quả ở bước 4 (video 1, 2).** Vị trí chấm (quan sát đã nâng lên 3D) và vị trí tâm quả đều thật; chỉ phần chuyển động giữa hai vị trí là hoạt ảnh. Chấm không được gán vào quả nào hiện đỏ rồi mờ đi.
3. **Chấm quả vẽ to hơn quả thật** (bán kính nhân 2,4, tối thiểu 10 cm) để người xem thấy số thứ tự.
4. **Tua nhanh:** khung ảnh ở bước 1 chạy nhanh ×5 (video 1, 2) hoặc ×7 (video 3); nhật ký trượt nhanh hơn thời gian chạy thật. Dòng nhật ký có ghi "tua nhanh".
5. Đám điểm vẽ lại từ mẫu tối đa 230 nghìn điểm của `cloud.ply` (cho nhẹ máy); hình vẽ lại bằng CPU, không phải ảnh chụp từ viewer của twin.

## Giới hạn còn lại

- Khung trái là **khung pipeline đã tách (540×960)**, không phải video gốc 4K.
- Số "người đếm tay 7–8" của video 1 không có tệp gốc trong dự án; chỉ có ghi chép ở tài liệu kế hoạch và thí nghiệm 124.
- Giờ bước tách khung của video 1 lấy từ lần chạy thử 10/12; giờ bước gộp của video 1 và video 3, bước tách khung của video 3 **không được ghi** (video ghi "không ghi giờ").
- Video 1: Pi4 không có nhật ký chữ gốc; dòng nhật ký bước 3 dựng từ mảng trong `pi4_stream.npz` và đề nhãn "SỐ LIỆU THẬT".
- SAM 3 chạy khác nhau ở hai ca: video 1 dùng theo dõi trong video (`detect_sam3_video.py`), video 2 phát hiện từng khung trong bước "wood" của app.
- Trong khung của video 1 và 3 đôi lúc có người đứng nền (người làm thước đo cỡ) hoặc xe máy; không làm mờ.
- Video 3: đường xanh ở bước 3 chỉ là video vòng ngoài; đám điểm hiện ra là kết quả ghép 3 video.
- Ở video 2, 48 chấm quả nằm trong một cột hẹp nên có chấm chồng nhau ở một số góc nhìn; vị trí vẫn là thật.
- Dòng nhật ký thật giữ nguyên chữ gốc (kể cả số thập phân dài, "None"); đường dẫn máy và tên người dùng đã được loại bỏ (đã quét 261 dòng, không còn chuỗi `/home`, `/mnt`, tên người dùng, token, GPS).
