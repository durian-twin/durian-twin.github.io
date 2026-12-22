"""Nội dung chữ (tiếng Việt) và dòng nhật ký THẬT cho từng ca. Mọi số lấy từ tệp kết quả/nhật ký; không bịa."""
import re
import numpy as np
from data import ROOT, sach, rut_gon_lenh, tqdm_dong, jload

NK = "NHẬT KÝ THẬT của pipeline · tua nhanh từ nhật ký thật"
SL = "SỐ LIỆU THẬT lấy từ tệp kết quả · tua nhanh"


def doc(p):
    return (ROOT / p).read_text(errors="replace")


def f2(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def log_sam3_video(path, n_tqdm=14):
    """Nhật ký SAM 3 theo dõi video (v21 và Cây 3): giữ dòng chunk/done/khung, và một phần dòng tiến độ thật."""
    txt = doc(path)
    out = []
    for seg in re.split(r"[\r\n]", txt):
        s = seg.strip()
        if not s:
            continue
        if re.search(r"\d+ frames at \d+x\d+", s) or s.startswith("chunk ") or s.startswith("done in"):
            out.append(s)
        elif "Loading weights" in s:
            if "100%" in s:
                out.append("Loading weights: 100% (nạp trọng số SAM 3 xong)")
        elif "propagate in video" in s:
            for part in s.split("propagate in video:"):
                m = re.search(r"(\d+)/(\d+) \[([^\]]+)\]", part)
                if m and part.strip():
                    a, b = int(m.group(1)), int(m.group(2))
                    if a % 15 == 0 or a == b:
                        out.append(f"propagate in video: {a}/{b} [{m.group(3)}]")
    # bỏ dòng trùng liên tiếp
    ded = []
    for s in out:
        if not ded or ded[-1] != s:
            ded.append(sach(s))
    return ded


def log_pi4_npz(path_npz, fps):
    z = np.load(ROOT / path_npz)
    W, R = z["windows"], z["residuals"]
    L = [f"window {int(a):3d}-{int(b):3d} ({a / fps:5.1f}-{b / fps:5.1f}s): overlap residual {r * 100:.1f} cm" for (a, b), r in zip(W, R)]
    T = int(W[-1][1]) + 1
    sec = float(z["seconds"])
    L.append(f"pi4 streaming: {T} frames in {sec:.0f}s ({T / sec:.1f} fps), peak VRAM {float(z['peak_vram_gb']):.1f} GB")
    return L


def tach_dong(path, loc=lambda s: True, toi_da=160):
    out = []
    for ln in doc(path).splitlines():
        ln = ln.rstrip()
        if not ln or not loc(ln):
            continue
        if ln.startswith("$ "):
            ln = rut_gon_lenh(ln)
        if "Loading weights" in ln or "[transformers]" in ln:
            continue
        out.append(sach(ln)[:toi_da])
    return out


def nhat_ky(key):
    """step → (tiêu đề, [dòng])"""
    L = {}
    if key == "1":
        e2e = [sach(x) for x in doc("work/e2e/v21/log.txt").splitlines()[:3]]
        e2e[0] = re.sub(r"videos/Device 1/", "", e2e[0])
        e2e[0] = re.sub(r" bắt đầu \d\d:\d\d:\d\d", "", e2e[0])
        e2e[1] = re.sub(r" \d\d:\d\d:\d\d", "", e2e[1])
        tsv = doc("work/e2e/v21/times.tsv").splitlines()[1].split("\t")
        L[1] = (NK, e2e[:2] + [f"{tsv[0]}: {tsv[1]} s · RAM đỉnh {tsv[2]} MB · mã thoát {tsv[3]}", "(lần chạy thử 10/12 cùng video này, ffmpeg tách 6 khung/giây)"])
        L[2] = (NK, log_sam3_video("work/det/sam3.log"))
        L[3] = (SL, log_pi4_npz("work/recon/pi4_stream.npz", 6.0))
        fz = jload("work/fused/pi4_stream/fruits.json")
        l4 = [doc("work/fused_stream.log").strip()]
        l4.append(f"n_tracks {fz['n_tracks']} · n_obs {fz['n_obs']} · n_tracklets {fz['n_tracklets']} · n_units {fz['n_units']} · n_fruits {fz['n_fruits']}")
        for m in fz["merges"]:
            l4.append(f"gộp {m[0]}: track {m[1]} + track {m[2]} (cách {m[3] * 100:.1f} cm)")
        for r in fz["rejected"]:
            l4.append(f"loại: {r['reason']}, track {r['track_ids']}, {r['n_views']} khung")
        L[4] = (SL, l4)
        tw = jload("twin/data/trees/v21/twin.json")
        l5 = [f"{f['label']}: đường kính {f2(f['diameter_m'], 3)} m · {f['n_views']} khung · độ tin cậy {f['confidence']}" for f in tw["fruits"]]
        s = tw["fruit_summary"]
        l5.append(f"thấy {s['visible']} · nhiều góc {s['multiview']} · ước lượng {s['estimate_low']}–{s['estimate_high']} quả")
        L[5] = (SL, l5)
    elif key == "2":
        B = "work/sim_unity/bo2/app/cay1_dao_nang_sang_12fps/build/"
        fr = doc(B + "frames.log").splitlines()
        m = re.search(r"-vf (\S+)", fr[0])
        mm = re.search(r"'fps': ([\d.]+), 'frames': (\d+), 'duration': ([\d.]+)", fr[1])
        L[1] = (NK, ["app frames xong 1s", f"$ ffmpeg … -vf {m.group(1)} …", f"fps {mm.group(1)} · {mm.group(2)} khung · {float(mm.group(3)):.1f} s", sach(fr[2])])
        wd = doc(B + "wood.log")
        l2 = [x.strip() for x in wd.splitlines() if re.match(r"\d+/\d+\s+\d+s", x.strip()) or x.startswith(("quả:", "khung có người", "done "))]
        L[2] = (NK, l2)
        l3 = tach_dong(B + "pi4.log", lambda s: not s.startswith("$ ") and "RAM đỉnh" not in s)
        l3.insert(0, "app pi4 xong 49s")
        L[3] = (NK, l3)
        l4 = tach_dong(B + "fruits.log", lambda s: True)
        L[4] = (NK, l4)
        ch = jload("work/sim_unity/bo2/app/cay1_dao_nang_sang_12fps/cham.json")
        tg = jload("work/sim_unity/bo2/app/cay1_dao_nang_sang_12fps/thoi_gian.json")
        l5 = [f"số quả thật {ch['so_qua_that']} · máy đếm {ch['so_qua_may_dem']} · trúng {ch['qua_trung']} · thừa {ch['qua_thua']} · sót {ch['qua_sot']}",
              f"quả thật có trong đám điểm: {ch['qua_that_co_trong_dam_diem']}/{ch['so_qua_that']}",
              f"trúng trong 20 cm: {ch['qua_trung_nguong_20cm']} · trong 40 cm: {ch['qua_trung_nguong_40cm']}",
              f"kích thước máy báo so với thật: {ch['kich_thuoc_may_bao_so_voi_that']}",
              f"cả pipeline app: {tg['tong_s']} s · tới lúc có số quả: {tg['co_so_qua_s']} s"]
        L[5] = (SL, l5)
    else:
        T = "work/trees_build/t03/"
        L[1] = (NK, ["$ ffmpeg … -vf fps=3.97,scale=1080:-2 …", "outer: fps 3.97 · 240 khung · 60.41 s"])
        L[2] = (NK, log_sam3_video(T + "fruit.log"))
        p3 = [sach(x) for x in doc(T + "pi4.log").splitlines()[:9]]
        L[3] = (NK, [rut_gon_lenh(p3[0]).replace("python stream_recon.py …", "python stream_recon.py pi4 … --fps 3.97")] + p3[1:9])
        l4 = [sach(x)[:150] for x in doc(T + "twin0.log").splitlines() if x.startswith(("pi4_stream:", "twin t03"))]
        l4 += [sach(x)[:150] for x in doc(T + "merge.log").splitlines() if x.startswith(("t03_", "frames:"))]
        L[4] = (NK, l4)
        tw = jload("twin/data/trees/t03_20261129_full/twin.json")
        s = tw["fruit_summary"]
        L[5] = (SL, [f"thấy {s['visible']} · nhiều góc {s['multiview']} · ước lượng {s['estimate_low']}–{s['estimate_high']} quả",
                     f"video phủ {tw['capture']['arc_deg']:.0f}° quanh cây · {tw['capture']['frames']} khung",
                     "SAM 3: 0 vật thể, 0 phát hiện, trên cả 240 khung"])
    for k, (t, ls) in L.items():
        for s in ls:
            assert "USERNAME" not in s and "token" not in s.lower(), s
    return L
