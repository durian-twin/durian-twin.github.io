// NỘI DUNG CHỮ của 3 video quy trình. Sửa chữ ở đây rồi tải lại index.html (F5).
// Mỗi ca có danh sách "canh" (cảnh) chạy lần lượt: mo → buoc 1..4 → ket_qua → gioi_han.
// "video": tên tệp trong thư mục video/. "giay": số giây cảnh chữ đứng yên khi tự chạy.
// mau: "" trắng · "xanh" · "do" · "cam". Xoá một cảnh = xoá cả khối { ... } của nó.
window.NOI_DUNG = {
 "1": {
  "ten": "Cây thật có quả · video 21",
  "video_goc": "quytrinh_raw_ca1_cay_that_co_qua_0_video_goc.mov",
  "video_goc_ghi_chu": "Video gốc điện thoại (HEVC 4K HDR, .MOV): đã bỏ tiếng và siêu dữ liệu. Chrome/Firefox trên Windows/Linux có thể không phát được, mở bằng VLC.",
  "canh": [
   {
    "loai": "mo",
    "tieu_de": "Cây thật có quả · video 21",
    "dong": [
     "Từ video điện thoại đến số quả: 5 bước.",
     "Đây là ghi lại lần chạy thật của chương trình."
    ],
    "video": "quytrinh_raw_ca1_cay_that_co_qua_1_khung.mp4",
    "giay": 7
   },
   {
    "loai": "buoc",
    "so": 1,
    "tieu_de": "Bước 1: cắt video thành các khung ảnh.",
    "phu": "Mỗi ô nhỏ là một khung ảnh vừa được tách ra.",
    "ghi_chu": "",
    "thoi_gian": "27 s (chạy thử 10/12, cùng video)",
    "video": "quytrinh_raw_ca1_cay_that_co_qua_1_khung.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "video 21.MOV 38.833333s fps 6",
     "== 1_tach_khung",
     "1_tach_khung: 27.37 s · RAM đỉnh 1666 MB · mã thoát 0",
     "(lần chạy thử 10/12 cùng video này, ffmpeg tách 6 khung/giây)"
    ]
   },
   {
    "loai": "buoc",
    "so": 2,
    "tieu_de": "Bước 2: SAM 3 tô màu lên từng quả nó thấy.",
    "phu": "Mỗi màu là một mặt nạ quả.",
    "ghi_chu": "",
    "thoi_gian": "372 s",
    "video": "quytrinh_raw_ca1_cay_that_co_qua_2_sam3.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "233 frames at 540x960",
     "Loading weights: 100% (nạp trọng số SAM 3 xong)",
     "propagate in video: 0/90 [00:00<?, ?it/s]",
     "propagate in video: 15/90 [00:14<01:15,  1.01s/it]",
     "propagate in video: 30/90 [00:32<01:12,  1.20s/it]",
     "propagate in video: 45/90 [00:52<01:01,  1.36s/it]",
     "propagate in video: 60/90 [01:13<00:46,  1.56s/it]",
     "propagate in video: 75/90 [01:36<00:24,  1.63s/it]",
     "propagate in video: 90/90 [02:01<00:00,  1.66s/it]",
     "propagate in video: 90/90 [02:01<00:00,  1.35s/it]",
     "chunk 0-90: 9 objects, 0 stitched to previous",
     "propagate in video: 0/90 [00:00<?, ?it/s]",
     "propagate in video: 15/90 [00:15<01:25,  1.14s/it]",
     "propagate in video: 30/90 [00:35<01:26,  1.45s/it]",
     "propagate in video: 45/90 [00:57<01:05,  1.47s/it]",
     "propagate in video: 60/90 [01:19<00:44,  1.49s/it]",
     "propagate in video: 75/90 [01:44<00:24,  1.62s/it]",
     "propagate in video: 90/90 [02:08<00:00,  1.68s/it]",
     "propagate in video: 90/90 [02:08<00:00,  1.43s/it]",
     "chunk 78-168: 8 objects, 5 stitched to previous",
     "propagate in video: 0/77 [00:00<?, ?it/s]",
     "propagate in video: 15/77 [00:15<01:13,  1.18s/it]",
     "propagate in video: 30/77 [00:33<00:59,  1.26s/it]",
     "propagate in video: 45/77 [00:52<00:39,  1.24s/it]",
     "propagate in video: 60/77 [01:11<00:21,  1.24s/it]",
     "propagate in video: 75/77 [01:30<00:02,  1.28s/it]",
     "propagate in video: 77/77 [01:32<00:00,  1.28s/it]",
     "propagate in video: 77/77 [01:32<00:00,  1.20s/it]",
     "chunk 156-233: 6 objects, 4 stitched to previous",
     "done in 372s, 14 tracked objects, 784 detections, peak VRAM 4.1 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 3,
    "tieu_de": "Bước 3: Pi4 dựng cây thành đám điểm 3D.",
    "phu": "Đường xanh là đường đi của điện thoại.",
    "ghi_chu": "",
    "thoi_gian": "176 s",
    "video": "quytrinh_raw_ca1_cay_that_co_qua_3_pi4.mp4",
    "nhat_ky_tieu_de": "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh",
    "nhat_ky": [
     "window   0- 47 (  0.0-  7.8s): overlap residual 0.0 cm",
     "window  32- 79 (  5.3- 13.2s): overlap residual 0.6 cm",
     "window  64-111 ( 10.7- 18.5s): overlap residual 1.6 cm",
     "window  96-143 ( 16.0- 23.8s): overlap residual 1.1 cm",
     "window 128-175 ( 21.3- 29.2s): overlap residual 2.0 cm",
     "window 160-207 ( 26.7- 34.5s): overlap residual 2.0 cm",
     "window 192-232 ( 32.0- 38.7s): overlap residual 0.6 cm",
     "pi4 streaming: 233 frames in 176s (1.3 fps), peak VRAM 3.7 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 4,
    "tieu_de": "Bước 4: gộp các lần thấy thành từng quả trong 3D.",
    "phu": "Nhiều chấm cùng một chỗ là một quả.",
    "ghi_chu": "",
    "thoi_gian": "không ghi giờ",
    "video": "quytrinh_raw_ca1_cay_that_co_qua_4_gop_qua.mp4",
    "nhat_ky_tieu_de": "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh",
    "nhat_ky": [
     "pi4_stream: 14 tracks -> 8 fruits (8 seen in >=3 views); median disp 0.041039154770576916, median diam 0.1417773803714427; ATE 0.04112330824136734",
     "n_tracks 14 · n_obs 460 · n_tracklets 34 · n_units 24 · n_fruits 8",
     "gộp same-position: track [9] + track [10] (cách 1.2 cm)",
     "gộp same-position: track [5] + track [5] (cách 2.8 cm)",
     "gộp same-position: track [3] + track [14] (cách 3.3 cm)",
     "gộp same-position: track [12] + track [3] (cách 4.0 cm)",
     "gộp same-position: track [3] + track [3] (cách 4.8 cm)",
     "gộp same-position: track [7] + track [11] (cách 5.4 cm)",
     "gộp same-position: track [9] + track [13] (cách 5.8 cm)",
     "gộp same-position: track [7, 11] + track [12] (cách 6.1 cm)",
     "gộp same-position: track [1] + track [9, 10] (cách 7.6 cm)",
     "gộp same-position: track [3] + track [3, 14] (cách 8.3 cm)",
     "gộp same-position: track [3] + track [3, 12] (cách 8.7 cm)",
     "gộp same-position: track [9, 13] + track [13] (cách 11.3 cm)",
     "gộp same-position: track [4] + track [10] (cách 11.8 cm)",
     "gộp same-position: track [6] + track [9, 13] (cách 12.5 cm)",
     "gộp same-position: track [2] + track [3, 12] (cách 15.4 cm)",
     "loại: off-tree, track [7], 5 khung"
    ]
   },
   {
    "loai": "ket_qua",
    "so": 8,
    "so_loai": "quả máy đếm",
    "mau_so": "xanh",
    "dong": [
     {
      "chu": "Người đếm tay: 7–8 quả",
      "mau": ""
     },
     {
      "chu": "Khoảng máy ước lượng: 8–9 quả",
      "mau": ""
     },
     {
      "chu": "Thấy từ 3 khung trở lên: 8 quả",
      "mau": ""
     }
    ],
    "ket": "Kết quả: máy đếm được 8 quả.",
    "ket2": "Người đếm tay: 7–8 quả. Khoảng máy ước lượng: 8–9 quả.",
    "bang_chung": "Bằng chứng: ảnh cận từng quả máy cắt từ video (viền màu = số thứ tự quả)",
    "anh": [
     {
      "src": "anh/ca1_qua_01.jpg",
      "nhan": "1 · Ø 16 cm · 73 khung",
      "vien": "#ff595e"
     },
     {
      "src": "anh/ca1_qua_02.jpg",
      "nhan": "2 · Ø 15 cm · 82 khung",
      "vien": "#ffca3a"
     },
     {
      "src": "anh/ca1_qua_03.jpg",
      "nhan": "3 · Ø 17 cm · 54 khung",
      "vien": "#8ac926"
     },
     {
      "src": "anh/ca1_qua_04.jpg",
      "nhan": "4 · Ø 13 cm · 93 khung",
      "vien": "#1982c4"
     },
     {
      "src": "anh/ca1_qua_05.jpg",
      "nhan": "5 · Ø 14 cm · 71 khung",
      "vien": "#c77dff"
     },
     {
      "src": "anh/ca1_qua_06.jpg",
      "nhan": "6 · Ø 12 cm · 51 khung",
      "vien": "#ff924c"
     },
     {
      "src": "anh/ca1_qua_07.jpg",
      "nhan": "7 · Ø 9 cm · 24 khung",
      "vien": "#2ec4b6"
     },
     {
      "src": "anh/ca1_qua_08.jpg",
      "nhan": "8 · Ø 14 cm · 7 khung",
      "vien": "#f15bb5"
     }
    ],
    "ghi_chu": "Mỗi quả có ảnh cận và số khung thấy được; số của người đếm tay (7–8) chỉ để so sánh.",
    "nhat_ky_tieu_de": "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh",
    "nhat_ky": [
     "Quả 1: đường kính 0,162 m · 73 khung · độ tin cậy vừa",
     "Quả 2: đường kính 0,146 m · 82 khung · độ tin cậy vừa",
     "Quả 3: đường kính 0,171 m · 54 khung · độ tin cậy cao",
     "Quả 4: đường kính 0,131 m · 93 khung · độ tin cậy cao",
     "Quả 5: đường kính 0,142 m · 71 khung · độ tin cậy vừa",
     "Quả 6: đường kính 0,125 m · 51 khung · độ tin cậy cao",
     "Quả 7: đường kính 0,094 m · 24 khung · độ tin cậy cao",
     "Quả 8: đường kính 0,142 m · 7 khung · độ tin cậy vừa",
     "thấy 8 · nhiều góc 8 · ước lượng 8–9 quả"
    ],
    "giay": 12
   },
   {
    "loai": "gioi_han",
    "tieu_de": "Giới hạn cần nhớ",
    "dong": [
     "Video chỉ phủ 57° quanh cây: mặt khuất có thể còn quả chưa đếm.",
     "Thang đo 3D có thể lệch khoảng ±10%.",
     "Mới 1 cây, 1 video: chưa nói được độ chính xác chung."
    ],
    "minh_hoa": [
     "Bước 4: hình cầu quả vẽ to gấp 2,4 lần bán kính máy đo (ít nhất 10 cm) cho dễ thấy."
    ],
    "giay": 12
   }
  ]
 },
 "2": {
  "ten": "Cây giả lập (Unity) có quả",
  "video_goc": "cay1_dao_nang_sang_12fps.mp4",
  "video_goc_ghi_chu": "Video gốc quay trong Unity, đúng tệp đi vào pipeline.",
  "canh": [
   {
    "loai": "mo",
    "tieu_de": "Cây giả lập (Unity) có quả",
    "dong": [
     "Từ video điện thoại đến số quả: 5 bước.",
     "Đây là ghi lại lần chạy thật của chương trình."
    ],
    "video": "quytrinh_raw_ca2_cay_gia_lap_co_qua_1_khung.mp4",
    "giay": 7
   },
   {
    "loai": "buoc",
    "so": 1,
    "tieu_de": "Bước 1: cắt video thành các khung ảnh.",
    "phu": "Mỗi ô nhỏ là một khung ảnh vừa được tách ra.",
    "ghi_chu": "",
    "thoi_gian": "1 s",
    "video": "quytrinh_raw_ca2_cay_gia_lap_co_qua_1_khung.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "app frames xong 1s",
     "$ ffmpeg … -vf fps=2.21,scale=1080:-2 …",
     "fps 2.21 · 100 khung · 45.2 s",
     "RAM đỉnh: tiến trình bước 70 MB, tiến trình con lớn nhất 538 MB"
    ]
   },
   {
    "loai": "buoc",
    "so": 2,
    "tieu_de": "Bước 2: SAM 3 tô màu lên từng quả nó thấy.",
    "phu": "Mỗi khung có nhiều mặt nạ; mỗi màu là một mặt nạ.",
    "ghi_chu": "",
    "thoi_gian": "44 s (cùng lượt tìm thân/cành)",
    "video": "quytrinh_raw_ca2_cay_gia_lap_co_qua_2_sam3.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "1/100  3s",
     "61/100  28s",
     "quả: 1995 mặt nạ trên 100 khung",
     "khung có người: 0 / 34",
     "done 100 ảnh (34 gỗ, 34 người) in 44s, peak VRAM 2.5 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 3,
    "tieu_de": "Bước 3: Pi4 dựng cây thành đám điểm 3D.",
    "phu": "Đường xanh là đường đi của điện thoại.",
    "ghi_chu": "",
    "thoi_gian": "49 s",
    "video": "quytrinh_raw_ca2_cay_gia_lap_co_qua_3_pi4.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "app pi4 xong 49s",
     "window   0- 47 (  0.0- 21.3s): scale 1.000, overlap residual 0.0 cm",
     "window  32- 79 ( 14.5- 35.7s): scale 0.784, overlap residual 5.5 cm",
     "window  64- 99 ( 29.0- 44.8s): scale 0.908, overlap residual 4.2 cm",
     "pi4 streaming: 100 frames in 42s (2.4 fps), peak VRAM 3.7 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 4,
    "tieu_de": "Bước 4: gộp các lần thấy thành từng quả trong 3D.",
    "phu": "Nhiều chấm cùng một chỗ là một quả; chấm lẻ bị loại.",
    "ghi_chu": "",
    "thoi_gian": "21 s (gộp + gắn quả vào cây)",
    "video": "quytrinh_raw_ca2_cay_gia_lap_co_qua_4_gop_qua.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "frames: 100 khung",
     "$ python scripts/fuse.py …",
     "pi4_stream: 1238 tracks -> 48 fruits (40 seen in >=3 views); median disp 0.06229594349861145, median diam 0.17227216897624226; ATE None",
     "  quả 1: 8 ảnh cận, 55 view",
     "  quả 2: 8 ảnh cận, 51 view",
     "  quả 3: 8 ảnh cận, 55 view",
     "  quả 4: 8 ảnh cận, 43 view",
     "  quả 5: 8 ảnh cận, 38 view",
     "  quả 6: 8 ảnh cận, 37 view",
     "  quả 7: 8 ảnh cận, 35 view",
     "  quả 8: 8 ảnh cận, 39 view",
     "  quả 9: 8 ảnh cận, 33 view",
     "  quả 10: 8 ảnh cận, 46 view",
     "  quả 11: 8 ảnh cận, 32 view",
     "  quả 12: 8 ảnh cận, 53 view",
     "  quả 13: 8 ảnh cận, 39 view",
     "  quả 14: 8 ảnh cận, 34 view",
     "  quả 15: 8 ảnh cận, 37 view",
     "  quả 16: 8 ảnh cận, 35 view",
     "  quả 17: 8 ảnh cận, 36 view",
     "  quả 18: 8 ảnh cận, 38 view",
     "  quả 19: 8 ảnh cận, 37 view",
     "  quả 20: 8 ảnh cận, 34 view",
     "  quả 21: 8 ảnh cận, 26 view",
     "  quả 22: 8 ảnh cận, 34 view",
     "  quả 23: 8 ảnh cận, 25 view",
     "  quả 24: 8 ảnh cận, 44 view",
     "  quả 25: 7 ảnh cận, 19 view",
     "  quả 26: 8 ảnh cận, 25 view",
     "  quả 27: 8 ảnh cận, 23 view",
     "  quả 28: 6 ảnh cận, 26 view",
     "  quả 29: 8 ảnh cận, 26 view",
     "  quả 30: 6 ảnh cận, 12 view",
     "  quả 31: 3 ảnh cận, 7 view",
     "  quả 32: 4 ảnh cận, 6 view",
     "  quả 33: 4 ảnh cận, 5 view",
     "  quả 34: 5 ảnh cận, 7 view",
     "  quả 35: 2 ảnh cận, 9 view",
     "  quả 36: 4 ảnh cận, 6 view",
     "  quả 37: 3 ảnh cận, 10 view",
     "  quả 38: 1 ảnh cận, 3 view",
     "  quả 39: 1 ảnh cận, 2 view",
     "  quả 40: 3 ảnh cận, 5 view",
     "  quả 41: 1 ảnh cận, 2 view",
     "  quả 42: 2 ảnh cận, 3 view",
     "  quả 43: 1 ảnh cận, 2 view",
     "  quả 44: 2 ảnh cận, 2 view",
     "  quả 45: 1 ảnh cận, 2 view",
     "  quả 46: 2 ảnh cận, 2 view",
     "  quả 47: 1 ảnh cận, 2 view",
     "  quả 48: 1 ảnh cận, 2 view",
     "twin sim_cay1_dao_nang_sang_12fps_qua: 48 quả, cao 6.06 m, tán r=1.66 m, cung 354°",
     "gắn 48 quả vào sim_cay1_dao_nang_sang_12fps; 7835 điểm lớp quả",
     "RAM đỉnh: tiến trình bước 424 MB, tiến trình con lớn nhất 481 MB"
    ]
   },
   {
    "loai": "ket_qua",
    "so": 48,
    "so_loai": "quả máy đếm",
    "mau_so": "cam",
    "dong": [
     {
      "chu": "Đáp án trong Unity: 32 quả",
      "mau": ""
     },
     {
      "chu": "Trúng 32 · Sót 0",
      "mau": "xanh"
     },
     {
      "chu": "ĐẾM THỪA 16 QUẢ",
      "mau": "do"
     }
    ],
    "ket": "Kết quả: máy đếm 48 quả, đáp án 32: đếm thừa 16 quả.",
    "ket2": "Đáp án lấy từ Unity, nơi biết sẵn số quả thật.",
    "bang_chung": "Bằng chứng: ảnh cận 48 quả máy đếm. Viền xanh = trúng quả thật · viền ĐỎ = đếm thừa",
    "anh": [
     {
      "src": "anh/ca2_qua_01.jpg",
      "nhan": "Quả 1 · 55 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_02.jpg",
      "nhan": "Quả 2 · 51 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_03.jpg",
      "nhan": "Quả 3 · 55 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_04.jpg",
      "nhan": "Quả 4 · 43 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_05.jpg",
      "nhan": "Quả 5 · 38 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_06.jpg",
      "nhan": "Quả 6 · 37 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_07.jpg",
      "nhan": "Quả 7 · 35 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_08.jpg",
      "nhan": "Quả 8 · 39 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_09.jpg",
      "nhan": "Quả 9 · 33 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_10.jpg",
      "nhan": "Quả 10 · 46 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_11.jpg",
      "nhan": "Quả 11 · 32 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_12.jpg",
      "nhan": "Quả 12 · 53 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_13.jpg",
      "nhan": "Quả 13 · 39 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_14.jpg",
      "nhan": "Quả 14 · 34 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_15.jpg",
      "nhan": "Quả 15 · 37 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_16.jpg",
      "nhan": "Quả 16 · 35 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_17.jpg",
      "nhan": "Quả 17 · 36 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_18.jpg",
      "nhan": "Quả 18 · 38 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_19.jpg",
      "nhan": "Quả 19 · 37 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_20.jpg",
      "nhan": "Quả 20 · 34 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_21.jpg",
      "nhan": "Quả 21 · 26 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_22.jpg",
      "nhan": "Quả 22 · 34 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_23.jpg",
      "nhan": "Quả 23 · 25 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_24.jpg",
      "nhan": "Quả 24 · 44 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_25.jpg",
      "nhan": "Quả 25 · 19 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_26.jpg",
      "nhan": "Quả 26 · 25 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_27.jpg",
      "nhan": "Quả 27 · 23 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_28.jpg",
      "nhan": "Quả 28 · 26 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_29.jpg",
      "nhan": "Quả 29 · 26 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_30.jpg",
      "nhan": "Quả 30 · 12 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_31.jpg",
      "nhan": "Quả 31 · 7 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_32.jpg",
      "nhan": "Quả 32 · 6 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_33.jpg",
      "nhan": "Quả 33 · 5 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_34.jpg",
      "nhan": "Quả 34 · 7 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_35.jpg",
      "nhan": "Quả 35 · 9 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_36.jpg",
      "nhan": "Quả 36 · 6 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_37.jpg",
      "nhan": "Quả 37 · 10 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_38.jpg",
      "nhan": "Quả 38 · 3 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_39.jpg",
      "nhan": "Quả 39 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_40.jpg",
      "nhan": "Quả 40 · 5 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_41.jpg",
      "nhan": "Quả 41 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_42.jpg",
      "nhan": "Quả 42 · 3 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_43.jpg",
      "nhan": "Quả 43 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_44.jpg",
      "nhan": "Quả 44 · 2 khung",
      "vien": "#3ddc84"
     },
     {
      "src": "anh/ca2_qua_45.jpg",
      "nhan": "Quả 45 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_46.jpg",
      "nhan": "Quả 46 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_47.jpg",
      "nhan": "Quả 47 · 2 khung",
      "vien": "#ff5a5f"
     },
     {
      "src": "anh/ca2_qua_48.jpg",
      "nhan": "Quả 48 · 2 khung",
      "vien": "#ff5a5f"
     }
    ],
    "ghi_chu": "32 ô viền xanh: quả có thật · 16 ô viền đỏ: quả không có thật, máy đếm thừa.",
    "nhat_ky_tieu_de": "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh",
    "nhat_ky": [
     "số quả thật 32 · máy đếm 48 · trúng 32 · thừa 16 · sót 0",
     "quả thật có trong đám điểm: 32/32",
     "trúng trong 20 cm: 31 · trong 40 cm: 32",
     "kích thước máy báo so với thật: 1.108",
     "cả pipeline app: 207 s · tới lúc có số quả: 129 s"
    ],
    "giay": 12
   },
   {
    "loai": "gioi_han",
    "tieu_de": "Giới hạn cần nhớ",
    "dong": [
     "Đếm thừa 16 quả: quả thừa thấy rất ít khung (trung vị 3, nhiều nhất 12) so với quả trúng (trung vị 35).",
     "Thang 3D lệch: máy báo quả to hơn thật 10,8%.",
     "Đây là cây giả lập (Unity), chưa phải cây thật."
    ],
    "minh_hoa": [
     "Bước 4: hình cầu quả vẽ to gấp 2,4 lần bán kính máy đo (ít nhất 10 cm) cho dễ thấy."
    ],
    "giay": 12
   }
  ]
 },
 "3": {
  "ten": "Cây thật không quả · Cây 3 (vườn 29/11)",
  "video_goc": "quytrinh_raw_ca3_cay_that_khong_qua_0_video_goc.mp4",
  "video_goc_ghi_chu": "Video gốc điện thoại: đã bỏ tiếng, toạ độ GPS và siêu dữ liệu.",
  "canh": [
   {
    "loai": "mo",
    "tieu_de": "Cây thật không quả · Cây 3 (vườn 29/11)",
    "dong": [
     "Từ video điện thoại đến số quả: 5 bước.",
     "Đây là ghi lại lần chạy thật của chương trình."
    ],
    "video": "quytrinh_raw_ca3_cay_that_khong_qua_1_khung.mp4",
    "giay": 7
   },
   {
    "loai": "buoc",
    "so": 1,
    "tieu_de": "Bước 1: cắt video thành các khung ảnh.",
    "phu": "Mỗi ô nhỏ là một khung ảnh vừa được tách ra.",
    "ghi_chu": "",
    "thoi_gian": "không ghi giờ",
    "video": "quytrinh_raw_ca3_cay_that_khong_qua_1_khung.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "$ ffmpeg … -vf fps=3.97,scale=1080:-2 …",
     "outer: fps 3.97 · 240 khung · 60.41 s"
    ]
   },
   {
    "loai": "buoc",
    "so": 2,
    "tieu_de": "Bước 2: SAM 3 tìm quả trong từng khung.",
    "phu": "Kết quả: không có mặt nạ quả nào.",
    "ghi_chu": "Không có mặt nạ quả nên không có video riêng cho bước này; hình đang chiếu là các khung của bước 1.",
    "thoi_gian": "131 s",
    "video": "quytrinh_raw_ca3_cay_that_khong_qua_1_khung.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "240 frames at 540x960",
     "Loading weights: 100% (nạp trọng số SAM 3 xong)",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:06<00:01,  2.97it/s]",
     "propagate in video: 20/20 [00:07<00:00,  3.00it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.53it/s]",
     "chunk 0-20: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.98it/s]",
     "propagate in video: 20/20 [00:06<00:00,  3.00it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.99it/s]",
     "chunk 14-34: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.95it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.96it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.95it/s]",
     "chunk 28-48: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.87it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.90it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.89it/s]",
     "chunk 42-62: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.96it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.96it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.94it/s]",
     "chunk 56-76: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.92it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "chunk 70-90: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.93it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.87it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "chunk 84-104: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.90it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.91it/s]",
     "chunk 98-118: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.93it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.94it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "chunk 112-132: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.92it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "chunk 126-146: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.91it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.92it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.90it/s]",
     "chunk 140-160: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.89it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.86it/s]",
     "propagate in video: 20/20 [00:06<00:00,  2.88it/s]",
     "chunk 154-174: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.82it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.81it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.80it/s]",
     "chunk 168-188: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.85it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.80it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.83it/s]",
     "chunk 182-202: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.80it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.73it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.79it/s]",
     "chunk 196-216: 0 objects, 0 stitched to previous",
     "propagate in video: 0/20 [00:00<?, ?it/s]",
     "propagate in video: 15/20 [00:05<00:01,  2.83it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.85it/s]",
     "propagate in video: 20/20 [00:07<00:00,  2.81it/s]",
     "chunk 210-230: 0 objects, 0 stitched to previous",
     "propagate in video: 0/16 [00:00<?, ?it/s]",
     "propagate in video: 15/16 [00:05<00:00,  2.77it/s]",
     "propagate in video: 16/16 [00:05<00:00,  2.80it/s]",
     "propagate in video: 16/16 [00:05<00:00,  2.81it/s]",
     "chunk 224-240: 0 objects, 0 stitched to previous",
     "done in 131s, 0 tracked objects, 0 detections, peak VRAM 2.1 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 3,
    "tieu_de": "Bước 3: Pi4 dựng cây thành đám điểm 3D.",
    "phu": "Đường xanh là đường đi của điện thoại.",
    "ghi_chu": "",
    "thoi_gian": "116 s (video đi vòng, 240 khung)",
    "video": "quytrinh_raw_ca3_cay_that_khong_qua_3_pi4.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "$ python scripts/stream_recon.py …",
     "window   0- 47 (  0.0- 11.8s): scale 1.000, overlap residual 0.0 cm",
     "window  32- 79 (  8.1- 19.9s): scale 0.991, overlap residual 3.9 cm",
     "window  64-111 ( 16.1- 28.0s): scale 0.870, overlap residual 2.0 cm",
     "window  96-143 ( 24.2- 36.0s): scale 0.834, overlap residual 1.7 cm",
     "window 128-175 ( 32.2- 44.1s): scale 0.998, overlap residual 1.2 cm",
     "window 160-207 ( 40.3- 52.1s): scale 0.830, overlap residual 2.9 cm",
     "window 192-239 ( 48.4- 60.2s): scale 0.774, overlap residual 2.7 cm",
     "pi4 streaming: 240 frames in 116s (2.1 fps), peak VRAM 3.7 GB"
    ]
   },
   {
    "loai": "buoc",
    "so": 4,
    "tieu_de": "Bước 4: không có mặt nạ nào để gộp.",
    "phu": "Số quả giữ nguyên là 0.",
    "ghi_chu": "Không có mặt nạ quả nên không có video riêng cho bước này; hình đang chiếu là đám điểm của bước 3.",
    "thoi_gian": "không ghi giờ",
    "video": "quytrinh_raw_ca3_cay_that_khong_qua_3_pi4.mp4",
    "nhat_ky_tieu_de": "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật",
    "nhat_ky": [
     "pi4_stream: 0 tracks -> 0 fruits (0 seen in >=3 views); median disp None, median diam None; ATE None",
     "twin t03_20261129_full: 0 quả, cao 4.64 m, tán r=4.12 m, cung 260°",
     "frames: 240 khung",
     "t03_20261129_full: 1120127 điểm (lá 360765, gỗ 456349, đất 303013), cao ≥4.659848142586649, tán r 3.9849986549126726, ghép 2/2"
    ]
   },
   {
    "loai": "ket_qua",
    "so": 0,
    "so_loai": "quả máy đếm",
    "mau_so": "xanh",
    "dong": [
     {
      "chu": "SAM 3 xem 240 khung: 0 mặt nạ quả",
      "mau": ""
     },
     {
      "chu": "Theo ghi chú vườn 29/11: cây chưa có trái",
      "mau": ""
     },
     {
      "chu": "Vậy 0 quả là đúng",
      "mau": "xanh"
     }
    ],
    "ket": "Kết quả: 0 quả. Cây chưa có trái lúc quay.",
    "ket2": "SAM 3 không tìm thấy quả nào trong cả 240 khung.",
    "bang_chung": "Bằng chứng: 12 khung đều nhau trong video, không thấy quả nào",
    "anh": [
     {
      "src": "anh/ca3_khung_01.jpg",
      "nhan": "khung 1/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_02.jpg",
      "nhan": "khung 22/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_03.jpg",
      "nhan": "khung 44/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_04.jpg",
      "nhan": "khung 66/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_05.jpg",
      "nhan": "khung 87/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_06.jpg",
      "nhan": "khung 109/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_07.jpg",
      "nhan": "khung 131/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_08.jpg",
      "nhan": "khung 153/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_09.jpg",
      "nhan": "khung 174/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_10.jpg",
      "nhan": "khung 196/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_11.jpg",
      "nhan": "khung 218/240",
      "vien": "#46596e"
     },
     {
      "src": "anh/ca3_khung_12.jpg",
      "nhan": "khung 240/240",
      "vien": "#46596e"
     }
    ],
    "ghi_chu": "Chưa thấy quả trong các khung này. Đây là bằng chứng ảnh; số 0 lấy từ tệp kết quả (0 mặt nạ, 0 quả).",
    "nhat_ky_tieu_de": "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh",
    "nhat_ky": [
     "thấy 0 · nhiều góc 0 · ước lượng 0–0 quả",
     "video phủ 238° quanh cây · 240 khung",
     "SAM 3: 0 vật thể, 0 phát hiện, trên cả 240 khung"
    ],
    "giay": 12
   },
   {
    "loai": "gioi_han",
    "tieu_de": "Giới hạn cần nhớ",
    "dong": [
     "0 mặt nạ chưa chứng minh 0 quả: quả nhỏ hoặc bị lá che có thể sót.",
     "Video phủ khoảng 238° quanh cây: mặt khuất chưa xem.",
     "Mới thử 1 cây không quả: chưa nói được tỉ lệ báo nhầm chung."
    ],
    "minh_hoa": [],
    "giay": 12
   }
  ]
 }
};
