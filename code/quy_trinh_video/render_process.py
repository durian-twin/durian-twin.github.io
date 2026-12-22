#!/usr/bin/env python
"""Dựng video "quá trình xử lý từ đầu đến cuối" cho 1 ca (CPU, không GPU).
    nice -n 10 .venv/bin/python work/cf_demo/tools/render_process.py <ca 1|2|3> [--giay N] [--chi t1,t2,..]
Chỉ đọc dữ liệu gốc; ghi ra work/cf_demo/videos/process/ và work/cf_demo/tmp/.
Hình: 1920×1080, 30 fps, H.264 yuv420p (ffmpeg qua ống rawvideo)."""
import sys, os, json, argparse, subprocess, math, time
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
from data import nap, ROOT, jload
from noidung import nhat_ky, f2, NK, SL
from view3d import Cam3D, khung_dau_tien, ve_diem, ve_duong, ve_vong_dat, ve_cau, mau_qua, MAU_QUA
from cases import CASES

W, H, FPS = 1920, 1080, 30
BG = (14, 18, 23)
PANEL = (22, 29, 37)
VIEN = (52, 64, 78)
CHU = (240, 243, 247)
XAM = (150, 162, 176)
CAM = (255, 159, 28)      # cam
XANH = (61, 220, 132)     # xanh lá
XD = (62, 199, 232)       # xanh dương nhạt
DO = (255, 90, 95)
VANG = (255, 214, 10)

FD = "/usr/share/fonts/truetype/"
_F = {}


def font(ten, px):
    k = (ten, px)
    if k not in _F:
        p = {"r": "noto/NotoSans-Regular.ttf", "b": "noto/NotoSans-Bold.ttf", "m": "dejavu/DejaVuSansMono.ttf",
             "mb": "dejavu/DejaVuSansMono-Bold.ttf", "d": "dejavu/DejaVuSans.ttf", "db": "dejavu/DejaVuSans-Bold.ttf"}[ten]
        _F[k] = ImageFont.truetype(FD + p, px)
    return _F[k]


# ------------------------------------------------------------------ bố cục
HDR = (0, 0, W, 64)
LX, LY, LW, LH = 24, 72, 427, 760           # khung video dọc bên trái
RX, RY, RW, RH = 468, 72, 1428, 760         # khung kết quả bên phải
CAP_Y = 838
LOG_Y = 952

BUOC = ["Tách khung", "SAM 3 tìm quả", "Pi4 dựng 3D", "Gộp quả trong 3D", "Kết quả"]
# (tên cảnh, giây)
CANH = [("mo", 4), ("b1", 11), ("b2", 18), ("b3", 16), ("b4", 18), ("b5a", 8), ("b5b", 9)]
BUOC_CUA_CANH = {"mo": 0, "b1": 1, "b2": 2, "b3": 3, "b4": 4, "b5a": 5, "b5b": 5}


def canh_tai(t):
    a = 0.0
    for ten, d in CANH:
        if t < a + d:
            return ten, (t - a) / d, t - a, d
        a += d
    return CANH[-1][0], 1.0, CANH[-1][1], CANH[-1][1]


def tong_giay():
    return sum(d for _, d in CANH)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ chữ
def T(d, xy, s, f, fill=CHU, anchor="la", stroke=0, sfill=(0, 0, 0)):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)


def tw(d, s, f):
    return d.textlength(s, font=f)


def ngat(d, s, f, wmax):
    """Cắt dòng theo chiều rộng (từng từ), trả danh sách dòng."""
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= wmax:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def hop(d, box, fill, outline=None, r=12, w=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)


def nhan_minh_hoa(d, x, y, s="MINH HOẠ", mau=VANG):
    f = font("b", 22)
    w = tw(d, s, f) + 24
    hop(d, (x, y, x + w, y + 34), (60, 50, 8), mau, 8, 2)
    T(d, (x + 12, y + 4), s, f, mau)
    return w


# ------------------------------------------------------------------ ảnh khung
class Khung:
    def __init__(self, ca):
        self.ca = ca
        self.cache = {}

    def doc(self, k, w=LW, h=LH):
        k = int(min(max(k, 0), self.ca.N - 1))
        key = (k, w, h)
        if key not in self.cache:
            im = cv2.imread(self.ca.frames_pat % (k + 1))
            im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
            if len(self.cache) > 40:
                self.cache.pop(next(iter(self.cache)))
            self.cache[key] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        return self.cache[key].copy()


PAL = [(255, 99, 71), (64, 224, 208), (255, 215, 0), (138, 43, 226), (50, 205, 50), (255, 105, 180), (30, 144, 255),
       (255, 140, 0), (0, 255, 127), (220, 20, 60), (173, 255, 47), (0, 191, 255)]


def phu_mat_na(img, ca, k, mau_theo, chi_oid=None, alpha=0.42, ve_so=None):
    """Tô mặt nạ SAM 3 của khung k lên img (LW×LH). mau_theo(oid) → (r,g,b) hoặc None (không tô)."""
    if ca.labels is None:
        return img
    L = cv2.resize(ca.labels[k].astype(np.int32).astype(np.float32), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    ids = [o for o in ca.det[k].keys()]
    if not ids:
        return img
    tint = np.zeros_like(img)
    msk = np.zeros(L.shape, bool)
    edge = np.zeros(L.shape, bool)
    ex = np.zeros_like(img)
    e = np.zeros(L.shape, bool)
    e[:, 1:] |= L[:, 1:] != L[:, :-1]
    e[1:, :] |= L[1:, :] != L[:-1, :]
    for o in ids:
        c = mau_theo(o)
        if c is None:
            continue
        m = L == o
        tint[m] = c
        msk |= m
        ex[m & e] = c
        edge |= (m & e)
    edge = cv2.dilate(edge.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool)
    out = img.copy()
    out[msk] = (img[msk] * (1 - alpha) + tint[msk] * alpha).astype(np.uint8)
    # viền: lấy màu theo nhãn gần nhất
    if edge.any():
        ys, xs = np.nonzero(edge)
        for o in ids:
            c = mau_theo(o)
            if c is None:
                continue
        lab_e = L[ys, xs]
        cols = np.zeros((len(ys), 3), np.uint8)
        for o in set(lab_e.tolist()):
            if o == 0:
                continue
            c = mau_theo(o)
            if c is not None:
                cols[lab_e == o] = c
        ok = lab_e > 0
        out[ys[ok], xs[ok]] = cols[ok]
    if ve_so is not None:
        for o in ids:
            r = ve_so(o)
            if r is None:
                continue
            ys, xs = np.nonzero(L == o)
            if len(ys):
                r["tam"].append((int(xs.mean()), int(ys.mean()), r["so"], r["mau"], len(ys)))
    return out


# ------------------------------------------------------------------ chuẩn bị theo ca
class Chuan:
    pass


def chuan_bi(ca):
    c = Chuan()
    c.kf = Khung(ca)
    c.nk = nhat_ky(ca.key)
    c.cam3 = Cam3D(ca.P, RW, RH - 0)
    c.first = khung_dau_tien(ca.P, ca.cams, ca.N)
    # thang màu quả
    # khung tốt nhất cho cảnh gộp: nhiều quan sát được gán nhất
    if ca.lift is not None:
        k, f = ca.lift["k"], ca.lift["fruit"]
        cnt = np.bincount(k[f >= 0], minlength=ca.N)
        c.k_best = int(cnt.argmax())
    else:
        c.k_best = ca.N // 2
    if ca.cfg.get("k_mau") is not None:
        c.k_best = int(ca.cfg["k_mau"])
    # lưới ảnh nhỏ
    c.thumbs = None
    return c


def luoi_thu_nho(N, wp, hp, gap=3):
    best = None
    for w in range(150, 30, -2):
        h = int(round(w * 16 / 9))
        cols = (wp + gap) // (w + gap)
        rows = (hp + gap) // (h + gap)
        if cols * rows >= N:
            best = (w, h, cols, rows)
            break
    return best


# ------------------------------------------------------------------ văn bản từng ca
def van_ban(ca):
    k = ca.key
    tw_ = ca.tw
    if k == "1":
        fs = tw_["fruit_summary"]
        return dict(
            so=fs["visible"], so_loai="quả máy đếm",
            dong=[("Người đếm tay: 7–8 quả", CHU), (f"Khoảng máy ước lượng: {fs['estimate_low']}–{fs['estimate_high']} quả", CHU),
                  (f"Thấy từ 3 khung trở lên: {fs['multiview']} quả", CHU)],
            ket="Kết quả: máy đếm được 8 quả.",
            ket2="Người đếm tay: 7–8 quả. Khoảng máy ước lượng: 8–9 quả.",
            gh=[f"Video chỉ phủ {tw_['capture']['arc_deg']:.0f}° quanh cây: mặt khuất có thể còn quả chưa đếm.",
                f"Thang đo 3D có thể lệch khoảng ±{tw_['tree']['scale_uncertainty_pct']}%.",
                "Mới 1 cây, 1 video: chưa nói được độ chính xác chung."],
            minh_hoa=["Thứ tự điểm hiện dần ở bước 3", "Chuyển động chấm về tâm quả ở bước 4", "Chấm quả vẽ to hơn quả thật cho dễ thấy (bước 4)"],
        )
    if k == "2":
        ch = jload(CASES["2"]["cham"])
        thua = [q["so_khung"] for q in ch["chi_tiet_qua"] if not q.get("trung_qua_that") and q.get("trung_qua_that") != 0]
        tr = [q["so_khung"] for q in ch["chi_tiet_qua"] if q.get("trung_qua_that") or q.get("trung_qua_that") == 0]
        return dict(
            so=ch["so_qua_may_dem"], so_loai="quả máy đếm",
            dong=[(f"Đáp án trong Unity: {ch['so_qua_that']} quả", CHU),
                  (f"Trúng {ch['qua_trung']} · Sót {ch['qua_sot']}", XANH),
                  (f"ĐẾM THỪA {ch['qua_thua']} QUẢ", DO)],
            ket=f"Kết quả: máy đếm {ch['so_qua_may_dem']} quả, đáp án {ch['so_qua_that']}: đếm thừa {ch['qua_thua']} quả.",
            ket2="Đáp án lấy từ Unity, nơi biết sẵn số quả thật.",
            gh=[f"Đếm thừa {ch['qua_thua']} quả: quả thừa thấy rất ít khung (trung vị {int(np.median(thua))}, nhiều nhất {max(thua)}) so với quả trúng (trung vị {int(np.median(tr))}).",
                f"Thang 3D lệch: máy báo quả to hơn thật {f2((ch['kich_thuoc_may_bao_so_voi_that'] - 1) * 100, 1)}%.",
                "Đây là cây giả lập (Unity), chưa phải cây thật."],
            minh_hoa=["Thứ tự điểm hiện dần ở bước 3", "Chuyển động chấm về tâm quả ở bước 4", "Chấm quả vẽ to hơn quả thật cho dễ thấy (bước 4)"],
            thua=thua, tr=tr, ch=ch,
        )
    fs = tw_["fruit_summary"]
    return dict(
        so=0, so_loai="quả máy đếm",
        dong=[("SAM 3 xem 240 khung: 0 mặt nạ quả", CHU),
              ("Theo ghi chú vườn 29/11: cây chưa có trái", CHU),
              ("Vậy 0 quả là đúng", XANH)],
        ket="Kết quả: 0 quả. Cây chưa có trái lúc quay.",
        ket2="SAM 3 không tìm thấy quả nào trong cả 240 khung.",
        gh=["0 mặt nạ chưa chứng minh 0 quả: quả nhỏ hoặc bị lá che có thể sót.",
            f"Video phủ khoảng {tw_['capture']['arc_deg']:.0f}° quanh cây: mặt khuất chưa xem.",
            "Mới thử 1 cây không quả: chưa nói được tỉ lệ báo nhầm chung."],
        minh_hoa=["Thứ tự điểm hiện dần ở bước 3"],
    )


CAU = {
    "1": dict(
        mo=("Từ video điện thoại đến số quả: 5 bước.", "Đây là ghi lại lần chạy thật của chương trình."),
        b1=("Bước 1: cắt video thành các khung ảnh.", "Mỗi ô nhỏ là một khung ảnh vừa được tách ra."),
        b2=("Bước 2: SAM 3 tô màu lên từng quả nó thấy.", "Mỗi màu là một mặt nạ quả."),
        b3=("Bước 3: Pi4 dựng cây thành đám điểm 3D.", "Đường xanh là đường đi của điện thoại."),
        b4=("Bước 4: gộp các lần thấy thành từng quả trong 3D.", "Nhiều chấm cùng một chỗ là một quả."),
    ),
}
CAU["2"] = dict(CAU["1"])
CAU["3"] = dict(CAU["1"])
CAU["3"] = dict(CAU["1"], b2=("Bước 2: SAM 3 tìm quả trong từng khung.", "Kết quả: không có mặt nạ quả nào."),
                b4=("Bước 4: không có mặt nạ nào để gộp.", "Số quả giữ nguyên là 0."))
CAU["2"]["b4"] = ("Bước 4: gộp các lần thấy thành từng quả trong 3D.", "Nhiều chấm cùng một chỗ là một quả; chấm lẻ bị loại.")
CAU["2"]["b2"] = ("Bước 2: SAM 3 tô màu lên từng quả nó thấy.", "Mỗi khung có nhiều mặt nạ; mỗi màu là một mặt nạ.")

THOI_GIAN = {
    "1": {1: "27 s (chạy thử 10/12, cùng video)", 2: "372 s", 3: "176 s", 4: "không ghi giờ", 5: ""},
    "2": {1: "1 s", 2: "44 s (cùng lượt tìm thân/cành)", 3: "49 s", 4: "21 s (gộp + gắn quả vào cây)", 5: ""},
    "3": {1: "không ghi giờ", 2: "131 s", 3: "116 s (video đi vòng, 240 khung)", 4: "không ghi giờ", 5: ""},
}


# ------------------------------------------------------------------ vẽ khung trái
def ve_trai(cv, ca, ch, sc, p, vb):
    """Điền khung video dọc bên trái. Trả hàm vẽ chữ (d)."""
    N = ca.N
    note = {}
    if sc == "mo":
        k = 0
        img = ch.kf.doc(k)
        note["tag"] = "Video điện thoại (đầu vào)"
    elif sc == "b1":
        pp = min(1.0, p / 0.75)
        k = int(pp * (N - 1))
        img = ch.kf.doc(k)
        note["tag"] = "Video điện thoại"
    elif sc == "b2":
        pp = min(1.0, p / 0.85)
        k = int(pp * (N - 1))
        img = ch.kf.doc(k)
        img = phu_mat_na(img, ca, k, lambda o: PAL[o % len(PAL)]) if ca.labels is not None else img
        note["tag"] = f"SAM 3: {int(ca.n_det[k])} mặt nạ trong khung này"
    elif sc == "b3":
        pp = min(1.0, p / 0.85)
        k = int(pp * (N - 1))
        img = ch.kf.doc(k)
        note["tag"] = "Ảnh đầu vào của Pi4"
    elif sc == "b4":
        if p < 0.40:
            k = int(min(1.0, p / 0.40) * (N - 1))
            img = ch.kf.doc(k)
            img = phu_mat_na(img, ca, k, lambda o: (240, 240, 240), alpha=0.25) if ca.labels is not None else img
            note["tag"] = "Mặt nạ của khung này" if ca.labels is not None else "Khung video (0 mặt nạ)"
        else:
            k = ch.k_best
            img = ch.kf.doc(k)
            tam = []
            img = fruit_mask(img, ca, k, tam) if ca.labels is not None else img
            note["so"] = tam
            note["tag"] = "Màu = quả đã gộp" if ca.labels is not None else "Không có quả để tô màu"
    else:   # b5a, b5b
        k = ch.k_best
        img = ch.kf.doc(k)
        tam = []
        img = fruit_mask(img, ca, k, tam) if ca.labels is not None else img
        note["so"] = tam
        note["tag"] = "Quả đã gộp (một khung mẫu)" if ca.labels is not None else "Một khung mẫu"
    cv[LY:LY + LH, LX:LX + LW] = img
    note["k"] = k

    def txt(d):
        hop(d, (LX - 2, LY - 2, LX + LW + 2, LY + LH + 2), None, VIEN, 4, 2)
        if note.get("so"):
            top = sorted(note["so"], key=lambda r: -r[4])[:12]
            fs_ = 34 if len(top) <= 8 else 26
            for x, y, so, mau, ar in top:
                T(d, (LX + x, LY + y), str(so), font("b", fs_), CHU, "mm", 3)
        # nhãn
        f = font("b", 24)
        w = tw(d, note["tag"], f) + 22
        hop(d, (LX + 10, LY + 10, LX + 10 + w, LY + 46), (10, 14, 18), None, 8)
        T(d, (LX + 21, LY + 13), note["tag"], f, CHU)
        # thanh thời gian ở đáy
        tsec = (note["k"] + 0.5) / ca.fps
        tong = ca.dur
        d.rectangle((LX, LY + LH - 40, LX + LW, LY + LH), fill=(10, 14, 18))
        d.rectangle((LX, LY + LH - 8, LX + int(LW * (note["k"] + 1) / ca.N), LY + LH), fill=CAM)
        T(d, (LX + 10, LY + LH - 38), f"khung {note['k'] + 1}/{ca.N} · {f2(min(tsec, tong))} s / {f2(tong)} s", font("r", 20), CHU)
    return txt


def fruit_mask(img, ca, k, tam):
    def mau(o):
        f = ca.own.get((k, o), -1)
        return mau_qua(f) if f >= 0 else None

    def so(o):
        f = ca.own.get((k, o), -1)
        return {"tam": tam, "so": f + 1, "mau": mau_qua(f)} if f >= 0 else None
    return phu_mat_na(img, ca, k, mau, alpha=0.5, ve_so=so)


# ------------------------------------------------------------------ các cảnh bên phải
def panel(cv, d_pre=None):
    cv[RY:RY + RH, RX:RX + RW] = PANEL


def tieu_de_phai(d, ca, vb, tt):
    """Dòng đầu panel: tên bước bên trái, thời gian chạy thật bên phải."""
    T(d, (RX + 24, RY + 14), tt, font("b", 40), CAM)
    s = THOI_GIAN[ca.key].get(vb)
    if s:
        txt = f"Thời gian chạy thật: {s}"
        T(d, (RX + RW - 24, RY + 22), txt, font("r", 26), XAM, "ra")


def canh_mo(cv, ca, ch, p):
    def txt(d):
        T(d, (RX + 40, RY + 40), "Đếm quả sầu riêng", font("b", 70), CHU)
        T(d, (RX + 40, RY + 124), "từ video điện thoại", font("b", 70), CHU)
        T(d, (RX + 40, RY + 218), ca.cfg["ten"], font("b", 40), CAM)
        for i, nme in enumerate(BUOC):
            a = ease((p * 4.5 - 0.2 - i * 0.3) / 0.4)
            if a <= 0:
                continue
            y = RY + 300 + i * 78
            col = tuple(int(c * a + PANEL[j] * (1 - a)) for j, c in enumerate(CHU))
            cc = tuple(int(c * a + PANEL[j] * (1 - a)) for j, c in enumerate(CAM))
            d.ellipse((RX + 44, y, RX + 44 + 56, y + 56), fill=cc)
            T(d, (RX + 72, y + 28), str(i + 1), font("b", 36), (20, 20, 20), "mm")
            T(d, (RX + 124, y + 6), nme, font("b", 44), col)
        T(d, (RX + 40, RY + RH - 56), "Chỗ nào là hình minh hoạ sẽ có nhãn MINH HOẠ.", font("r", 28), XAM)
    return txt


def canh_b1(cv, ca, ch, p, bd):
    wp, hp = RW - 48, RH - 160
    if ch.thumbs is None:
        w, h, cols, rows = luoi_thu_nho(ca.N, wp, hp)
        ch.grid = (w, h, cols, rows)
        ch.thumbs = [cv2.resize(ch.kf.doc(k, 540, 960), (w, h), interpolation=cv2.INTER_AREA) for k in range(ca.N)]
    w, h, cols, rows = ch.grid
    pp = min(1.0, p / 0.75)
    kk = int(pp * (ca.N - 1))
    gx0, gy0 = RX + 24, RY + 130
    gap = 3
    for k in range(kk + 1):
        r, c = divmod(k, cols)
        x, y = gx0 + c * (w + gap), gy0 + r * (h + gap)
        cv[y:y + h, x:x + w] = ch.thumbs[k]
        if k == kk and kk < ca.N - 1:
            cv2.rectangle(cv, (x - 1, y - 1), (x + w, y + h), CAM, 2)
    n_slots = cols * rows

    def txt(d):
        tieu_de_phai(d, ca, 1, "Bước 1 · Tách khung")
        T(d, (RX + 24, RY + 70), f"{kk + 1} / {ca.N} khung", font("b", 46), CHU)
        T(d, (RX + 24 + 370, RY + 82), f"{f2(ca.fps, 0 if ca.fps == int(ca.fps) else 2)} khung mỗi giây · video dài {f2(ca.dur)} s", font("r", 30), XAM)
        sp = ca.dur / (CANH[1][1] * 0.75)
        T(d, (RX + RW - 24, RY + 82), f"đang tua nhanh ×{sp:.0f}", font("b", 28), VANG, "ra")
        if p > 0.78:
            T(d, (RX + RW // 2, RY + RH - 30), f"Xong: {ca.N} khung ảnh, mỗi ô nhỏ là một khung.", font("b", 34), XANH, "mm")
    return txt


def bieu_do_dem(cv, ca, x0, y0, w, h, kk):
    """Biểu đồ số mặt nạ trong từng khung (đến khung kk)."""
    cv2.rectangle(cv, (x0, y0), (x0 + w, y0 + h), (16, 22, 29), -1)
    m = max(1, int(ca.n_det.max()))
    top = max(4, int(math.ceil(m / 4.0) * 4))
    for i in range(0, top + 1, max(1, top // 4)):
        yy = y0 + h - 22 - int((h - 44) * i / top)
        cv2.line(cv, (x0 + 46, yy), (x0 + w - 8, yy), (40, 52, 64), 1)
    px = lambda k: x0 + 54 + int((w - 70) * k / max(1, ca.N - 1))
    py = lambda v: y0 + h - 22 - int((h - 44) * v / top)
    pts = [(px(k), py(ca.n_det[k])) for k in range(kk + 1)]
    if len(pts) >= 2:
        poly = np.array([(pts[0][0], y0 + h - 22)] + pts + [(pts[-1][0], y0 + h - 22)], np.int32)
        ov = cv.copy()
        cv2.fillPoly(ov, [poly], XD)
        cv2.addWeighted(ov, 0.35, cv, 0.65, 0, cv)
        cv2.polylines(cv, [np.array(pts, np.int32)], False, XD, 2, cv2.LINE_AA)
    cv2.circle(cv, pts[-1], 6, CAM, -1, cv2.LINE_AA)
    return top, px, py


def mau_oid(o):
    return PAL[o % len(PAL)]


def cat_vat(ca, ch, oid):
    """Ảnh cắt quanh mặt nạ lớn nhất của vật thể oid (vuông), tô viền mặt nạ."""
    k, a = ca.obj_best[oid]
    y0, y1, x0, x1 = ca.det[k][oid][1]
    im = cv2.imread(ca.frames_pat % (k + 1))
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    L = (ca.labels[k] == oid)
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    s = int(max(y1 - y0, x1 - x0) * 1.5) + 8
    ya, xa = max(0, cy - s // 2), max(0, cx - s // 2)
    yb, xb = min(im.shape[0], ya + s), min(im.shape[1], xa + s)
    crop = im[ya:yb, xa:xb].copy()
    m = L[ya:yb, xa:xb].astype(np.uint8)
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    t = np.zeros_like(crop)
    t[m > 0] = mau_oid(oid)
    crop = np.where(m[..., None] > 0, (crop * 0.6 + t * 0.4).astype(np.uint8), crop)
    cv2.drawContours(crop, cnt, -1, mau_oid(oid), 2)
    return crop


def canh_b2(cv, ca, ch, p, bd):
    pp = min(1.0, p / 0.85)
    kk = int(pp * (ca.N - 1))
    tong = int(ca.n_det[:kk + 1].sum())
    tot = int(ca.n_det.sum())
    # --- lưới vật thể mẫu ---
    nobj = len(ca.obj_first)
    ts, cols, rows = (160, 8, 2) if nobj <= 16 else (118, 10, 3)
    gx0, gy0 = RX + 24, RY + 126
    ids_all = sorted(ca.obj_first.keys(), key=lambda o: (ca.obj_first[o], o))
    if ca.labels is not None:
        if not hasattr(ch, "tile"):
            ch.tile = {}
        ids = ids_all[:cols * rows]
        for i, o in enumerate(ids):
            if ca.obj_first[o] <= kk:
                if o not in ch.tile:
                    cr = cat_vat(ca, ch, o)
                    sq = np.full((ts, ts, 3), (10, 14, 18), np.uint8)
                    h0, w0 = cr.shape[:2]
                    sc = ts / max(h0, w0)
                    cr = cv2.resize(cr, (max(1, int(w0 * sc)), max(1, int(h0 * sc))), interpolation=cv2.INTER_AREA)
                    sq[(ts - cr.shape[0]) // 2:(ts - cr.shape[0]) // 2 + cr.shape[0], (ts - cr.shape[1]) // 2:(ts - cr.shape[1]) // 2 + cr.shape[1]] = cr
                    ch.tile[o] = sq
                r, c = divmod(i, cols)
                x, y = gx0 + c * (ts + 10), gy0 + r * (ts + 10)
                cv[y:y + ts, x:x + ts] = ch.tile[o]
        n_ids = len(ids)
    # --- biểu đồ ---
    cy0, chh = RY + RH - 214, 200
    top, px, py = bieu_do_dem(cv, ca, RX + 24, cy0, RW - 48, chh, kk)

    def txt(d):
        tieu_de_phai(d, ca, 2, "Bước 2 · SAM 3 tìm quả")
        T(d, (RX + 24, RY + 66), f"Mặt nạ đã tô: {tong}", font("b", 46), CHU)
        T(d, (RX + 24 + 520, RY + 80), f"trong khung này: {int(ca.n_det[kk])}", font("r", 32), XD)
        T(d, (RX + RW - 24, RY + 80), f"khung {kk + 1}/{ca.N}", font("r", 30), XAM, "ra")
        if ca.labels is not None:
            for i, o in enumerate(ids):
                r, c = divmod(i, cols)
                x, y = gx0 + c * (ts + 10), gy0 + r * (ts + 10)
                if ca.obj_first[o] > kk:
                    d.rectangle((x, y, x + ts, y + ts), outline=(40, 52, 64), width=2)
            if len(ids_all) > len(ids):
                T(d, (RX + RW - 24, gy0 + rows * (ts + 10) - 2), f"Chỉ hiện {len(ids)} mẫu đầu tiên; SAM 3 trả về tổng {int(ca.n_det.sum())} mặt nạ.", font("r", 22), XAM, "ra")
        else:
            # Cây 3: các đoạn (chunk) trong nhật ký thật đều "0 objects"
            chunks = [x for x in ch.nk[2][1] if x.startswith("chunk ")]
            bw, bh = 146, 96
            for i, s_ in enumerate(chunks):
                r, c = divmod(i, 9)
                x, y = gx0 + c * (bw + 6), gy0 + r * (bh + 6)
                a, b = s_.split(":")[0].replace("chunk ", "").split("-")
                on = int(a) <= kk
                hop(d, (x, y, x + bw, y + bh), (26, 36, 46) if on else (18, 24, 31), XANH if on else VIEN, 10, 2)
                T(d, (x + bw // 2, y + 26), f"{a}–{b}", font("r", 24), CHU if on else XAM, "mm")
                T(d, (x + bw // 2, y + 66), "0 vật thể" if on else "…", font("b", 28), XANH if on else XAM, "mm")
            T(d, (gx0, gy0 + 3 * (bh + 6) + 6), "Mỗi ô là một đoạn video SAM 3 đã xem (số khung từ–đến, theo nhật ký thật): đoạn nào cũng 0 vật thể.", font("r", 24), XAM)
        T(d, (RX + 24, cy0 - 30), "Số mặt nạ trong từng khung", font("r", 24), XAM)
        for i in range(0, top + 1, max(1, top // 4)):
            T(d, (RX + 24 + 40, py(i)), str(i), font("r", 20), XAM, "rm")
        T(d, (RX + RW - 24, cy0 + chh - 6), "thời gian video →", font("d", 20), XAM, "rb")
    return txt


def ve_3d(cv, ca, ch, yaw, k_hien, cam_path_k, ve_nhan=True, flash_k=6, mo_diem=1.0, zoom=1.0):
    """Vẽ đám điểm vào vùng panel bên phải. Trả (img_view, cam, pose)."""
    img = np.zeros((RH, RW, 3), np.uint8)
    img[:] = (18, 24, 31)
    cam = ch.cam3
    pose = cam.pose(yaw, 14.0, zoom)
    ve_vong_dat(img, cam, pose, float(np.percentile(np.linalg.norm(ca.P[:, [0, 2]], axis=1), 90)), y=0.0)
    if k_hien is None:
        mk = None
        fl = None
    else:
        mk = ch.first <= k_hien
        fl = (ch.first > k_hien - flash_k) & mk
    ve_diem(img, cam, pose, ca.P, ca.C, mk, fl, 2)
    if cam_path_k is not None:
        Nc = len(ca.cams)
        ic = min(Nc - 1, int(cam_path_k * Nc / ca.N))
        ve_duong(img, cam, pose, ca.cams[:ic + 1], XD, 3)
        u, v, z = cam.proj(ca.cams[ic][None], pose)
        if z[0] > 0.2:
            cv2.circle(img, (int(u[0]), int(v[0])), 11, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(img, (int(u[0]), int(v[0])), 11, XD, 3, cv2.LINE_AA)
    return img, cam, pose


def canh_b3(cv, ca, ch, p, bd):
    pp = min(1.0, p / 0.85)
    kk = int(pp * (ca.N - 1))
    ch.cam3.dy = 36
    img, cam, pose = ve_3d(cv, ca, ch, 25 + 110 * p, kk, kk, zoom=0.82)
    img[-130:] = (img[-130:] * 0.4).astype(np.uint8)
    cv[RY:RY + RH, RX:RX + RW] = img

    def txt(d):
        tieu_de_phai(d, ca, 3, "Bước 3 · Pi4 dựng 3D")
        T(d, (RX + 24, RY + 66), f"Khung {kk + 1}/{ca.N}", font("b", 44), CHU)
        T(d, (RX + 24, RY + RH - 92), f"Đám điểm cuối: {ca.n_cloud_real:,}".replace(",", " ") + f" điểm (hình vẽ lại {len(ca.P):,} điểm).".replace(",", " "), font("r", 28), CHU)
        T(d, (RX + 24, RY + RH - 56), "Chấm = điểm 3D có màu thật của ảnh · đường xanh = đường đi của điện thoại", font("r", 26), XAM)
        if ca.key == "3":
            T(d, (RX + 24, RY + RH - 128), "Đám điểm cuối đã ghép thêm 2 video sát thân; đường xanh chỉ là video đi vòng.", font("r", 24), VANG)
        nhan_minh_hoa(d, RX + RW - 24 - 480, RY + 72, "MINH HOẠ")
        T(d, (RX + RW - 24, RY + 112), "thứ tự điểm hiện dần (đám điểm cuối là thật)", font("r", 22), VANG, "ra")
    return txt


def phieu_gop(ca, ch):
    """Dữ liệu cho cảnh gộp: điểm quan sát, quả."""
    if not hasattr(ch, "gop"):
        lf = ca.lift
        order = np.argsort(lf["k"], kind="stable")
        ch.gop = dict(k=lf["k"][order], xyz=lf["xyz"][order], fruit=lf["fruit"][order], oid=lf["oid"][order])
        ch.tam = np.array([f["center"] for f in ca.fruits], np.float32)
        ch.rq = np.array([f["diameter_m"] / 2 for f in ca.fruits], np.float32)
    return ch.gop


def canh_b4(cv, ca, ch, p, bd):
    nf = len(ca.fruits)
    fz = ca.fz or {}
    n_mask = int(ca.n_det.sum())
    n_obs = int(fz.get("n_obs", 0))
    n_loai = len(fz.get("rejected", []))
    rj = {}
    for r in fz.get("rejected", []):
        rj[r["reason"]] = rj.get(r["reason"], 0) + 1
    yaw = 40 + 100 * p
    ch.cam3.dy = 100 if ca.key == "2" else 90          # cây giả lập cao 6 m: thu nhỏ để đỉnh cây khỏi chạm hộp số liệu
    img, cam, pose = ve_3d(cv, ca, ch, yaw, None, None, mo_diem=0.55, zoom=0.62 if ca.key == "2" else 0.78)
    # làm tối đám điểm: pha trộn với nền
    img = (img.astype(np.float32) * 0.55 + np.array([18, 24, 31], np.float32) * 0.45).astype(np.uint8)
    img[-130:] = (img[-130:] * 0.45).astype(np.uint8)
    nums = []
    n_show = 0
    info = {"hien": 0, "gop": 0, "loai": 0}
    if ca.lift is not None and len(ca.lift["k"]):
        g = phieu_gop(ca, ch)
        # pha A: chấm hiện theo khung
        pa = min(1.0, p / 0.40)
        k_rev = int(pa * (ca.N - 1)) if p < 0.40 else ca.N
        m = g["k"] <= k_rev
        pts = g["xyz"][m]
        fr = g["fruit"][m]
        info["hien"] = int(m.sum())
        # pha B (0.40–0.55): tô màu theo quả; chấm không thuộc quả → đỏ rồi mờ
        pb = ease((p - 0.40) / 0.15)
        # pha C (0.55–0.78): chấm bay về tâm quả
        pc = ease((p - 0.55) / 0.23)
        # pha D: quả hiện số (0.70–0.95)
        pos = pts.copy()
        has = fr >= 0
        pos[has] = pts[has] * (1 - pc) + ch.tam[fr[has]] * pc
        u, v, z = cam.proj(pos, pose)
        o = np.argsort(-z)
        for i in o:
            if z[i] < 0.2 or not (0 <= u[i] < RW and 0 <= v[i] < RH):
                continue
            if fr[i] >= 0:
                c = np.array(mau_qua(fr[i]), np.float32) * pb + np.array([255, 245, 200], np.float32) * (1 - pb)
                rad = 5 if pc < 0.6 else 4
            else:
                a = 1.0 - ease((p - 0.50) / 0.12)
                if a <= 0.02:
                    continue
                c = (np.array(DO, np.float32) * pb + np.array([255, 245, 200], np.float32) * (1 - pb)) * a + np.array([18, 24, 31], np.float32) * (1 - a)
                rad = 5
            cv2.circle(img, (int(u[i]), int(v[i])), rad, tuple(int(x) for x in c), -1, cv2.LINE_AA)
        info["loai"] = int((fr < 0).sum()) if p > 0.40 else 0
        # quả
        pd = (p - 0.62) / 0.30
        n_show = int(np.clip(pd, 0, 1) * nf + (0.999 if pd >= 1 else 0))
        n_show = min(nf, max(0, int(math.ceil(max(0, pd) * nf))))
        order = np.argsort(-cam.proj(ch.tam, pose)[2])
        for q in order:
            if q >= n_show:
                continue
            r = ve_cau(img, cam, pose, ch.tam[q], max(float(ch.rq[q]) * 2.4, 0.10), mau_qua(q), mo=0.6)
            if r is not None:
                nums.append((r[0], r[1], q + 1, r[2]))
    cv[RY:RY + RH, RX:RX + RW] = img

    def txt(d):
        tieu_de_phai(d, ca, 4, "Bước 4 · Gộp quả trong 3D")
        # phễu số
        f1, f2_, f3 = font("b", 54), font("r", 26), font("b", 54)
        x = RX + 24
        y = RY + 84
        hop(d, (x - 8, y - 6, x + 880, y + 112), (14, 20, 27), VIEN, 12, 2)
        items = [(n_mask, "mặt nạ SAM 3", CHU), (n_obs, "quan sát 3D", XD), (n_show, "quả sau khi gộp", CAM if n_show < nf else XANH)]
        xx = x + 10
        for i, (n, lab, col) in enumerate(items):
            T(d, (xx, y), str(n), f1, col)
            T(d, (xx, y + 62), lab, f2_, XAM)
            xx += 290
            if i < 2:
                T(d, (xx - 30, y + 30), "→", font("db", 50), XAM, "mm")
        for (u_, v_, so, rp) in nums:
            T(d, (RX + u_, RY + v_), str(so), font("b", max(22, min(44, rp))), CHU, "mm", 4)
        if ca.lift is not None and len(ca.lift["k"]):
            if p < 0.40:
                T(d, (RX + 24, RY + RH - 96), f"Mỗi chấm = một lần SAM 3 thấy quả ở một khung (đã có {info['hien']} chấm).", font("b", 30), CHU)
            elif p < 0.55:
                rjs = ", ".join(f"{('ngoài cây' if k == 'off-tree' else 'bằng chứng yếu' if k == 'weak-evidence' else k)} {v}" for k, v in rj.items())
                T(d, (RX + 24, RY + RH - 96), f"Chấm tô màu theo quả; chấm đỏ không vào quả nào: {info['loai']}.", font("b", 30), CHU)
            else:
                T(d, (RX + 24, RY + RH - 96), "Các chấm cùng chỗ gộp về một quả (khử trùng).", font("b", 30), CHU)
            if rj:
                rjs = " · ".join(f"{('ngoài cây' if k == 'off-tree' else 'bằng chứng yếu' if k == 'weak-evidence' else k)}: {v} cụm" for k, v in rj.items())
                T(d, (RX + 24, RY + RH - 56), f"Cụm bị loại: {rjs}", font("r", 26), XAM)
        else:
            T(d, (RX + 24, RY + RH - 96), "SAM 3 không đưa ra mặt nạ nào, nên không có gì để đưa lên 3D.", font("b", 32), CHU)
            T(d, (RX + 24, RY + RH - 56), "Đám điểm vẫn dựng bình thường; chỉ không có quả nào để gắn vào.", font("r", 26), XAM)
        nhan_minh_hoa(d, RX + RW - 24 - 175, RY + RH - 56) if (ca.lift is not None and 0.5 < p < 0.8) else None
        if ca.lift is not None and p > 0.5:
            T(d, (RX + RW - 24, RY + 78), "bay về tâm quả: minh hoạ · vị trí chấm và quả là thật", font("r", 22), VANG, "ra")
    return txt


def canh_b5a(cv, ca, ch, p, bd):
    vb = bd
    ket_so = vb["so"]
    key = ca.key
    # --- phần bằng chứng ---
    ex0, ey0 = RX + 24, RY + 330
    ew, eh = RW - 48, RH - 330 - 20
    if key == "1":
        n = 8
        ts = 150
        if not hasattr(ch, "crops"):
            ch.crops = []
            for i in range(n):
                best, bv = None, -1
                for j in range(8):
                    im = cv2.imread(str(ROOT / f"twin/data/trees/v21/fruits/{i + 1:02d}/crop_{j:02d}.jpg"))
                    if im is None:
                        continue
                    v = float(im.mean()) + 0.5 * float(im.std())
                    if v > bv:
                        best, bv = im, v
                ch.crops.append(cv2.cvtColor(best, cv2.COLOR_BGR2RGB))
        for i in range(n):
            im = ch.crops[i]
            h0, w0 = im.shape[:2]
            s_ = ts / max(h0, w0)
            im = cv2.resize(im, (int(w0 * s_), int(h0 * s_)), interpolation=cv2.INTER_AREA)
            tile = np.full((ts, ts, 3), (10, 14, 18), np.uint8)
            tile[(ts - im.shape[0]) // 2:(ts - im.shape[0]) // 2 + im.shape[0], (ts - im.shape[1]) // 2:(ts - im.shape[1]) // 2 + im.shape[1]] = im
            a = ease((p * 3.0 - i * 0.25) / 0.5)
            x, y = ex0 + i * (ts + 20), ey0 + 56
            if a > 0:
                cv[y:y + ts, x:x + ts] = (tile * a + np.array(PANEL) * (1 - a)).astype(np.uint8)
                cv2.rectangle(cv, (x, y), (x + ts, y + ts), mau_qua(i), 4)
        extra = None
    elif key == "2":
        qj = cv2.cvtColor(cv2.imread(str(ROOT / ca.cfg["qua_jpg"])), cv2.COLOR_BGR2RGB)
        gw, gh = qj.shape[1] // 6, qj.shape[0] // 8
        ts = 80
        ch_ = vb["ch"]["chi_tiet_qua"]
        n_ok_ = [0]
        cols = 17
        for i in range(48):
            r, c = divmod(i, 6)
            tile = qj[r * gh + 4: r * gh + gh - 34, c * gw + 4: c * gw + gw - 4]
            tile = cv2.resize(tile, (ts, ts), interpolation=cv2.INTER_AREA)
            q = ch_[i]
            ok = q.get("trung_qua_that") is not None
            n_ok_[0] += int(ok)
            a = ease((p * 3.0 - i * 0.03) / 0.4)
            rr, cc = divmod(i, cols)
            x, y = ex0 + cc * (ts + 4), ey0 + 50 + rr * (ts + 4)
            if a > 0:
                cv[y:y + ts, x:x + ts] = (tile * a + np.array(PANEL) * (1 - a)).astype(np.uint8)
                cv2.rectangle(cv, (x, y), (x + ts - 1, y + ts - 1), XANH if ok else DO, 3)
        extra = None
    else:
        ts_w, ts_h = 104, 185
        for i in range(12):
            k = int(i * (ca.N - 1) / 11)
            im = ch.kf.doc(k, ts_w, ts_h)
            a = ease((p * 3.0 - i * 0.12) / 0.4)
            x, y = ex0 + i * (ts_w + 8), ey0 + 56
            if a > 0:
                cv[y:y + ts_h, x:x + ts_w] = (im * a + np.array(PANEL) * (1 - a)).astype(np.uint8)
                cv2.rectangle(cv, (x, y), (x + ts_w - 1, y + ts_h - 1), (70, 90, 110), 2)

    if key == "2":
        assert n_ok_[0] == vb["ch"]["qua_trung"], (n_ok_, vb["ch"]["qua_trung"])

    def txt(d):
        tieu_de_phai(d, ca, 5, "Bước 5 · Kết quả")
        # số lớn
        f = font("b", 230)
        col = XANH if key != "2" else CAM
        T(d, (RX + 40, RY + 58), str(ket_so), f, col)
        wnum = tw(d, str(ket_so), f)
        T(d, (RX + 60 + wnum, RY + 200), vb["so_loai"], font("b", 46), CHU)
        bx = RX + RW - 24
        for i, (s_, c_) in enumerate(vb["dong"]):
            T(d, (bx, RY + 70 + i * 58), s_, font("b", 40), c_, "ra")
        T(d, (ex0, ey0 + 4), {"1": "Bằng chứng: ảnh cận từng quả máy cắt từ video (viền màu = số thứ tự quả)",
                            "2": "Bằng chứng: ảnh cận 48 quả máy đếm. Viền xanh = trúng quả thật · viền ĐỎ = đếm thừa",
                            "3": "Bằng chứng: 12 khung đều nhau trong video, không thấy quả nào"}[key], font("r", 28), CHU)
        if key == "1":
            for i, fr in enumerate(ca.fruits):
                x = ex0 + i * (150 + 20)
                T(d, (x + 6, ey0 + 56 + 6), str(i + 1), font("b", 30), CHU, "la", 4)
                T(d, (x, ey0 + 56 + 158), f"Ø {f2(fr['diameter_m'] * 100, 0)} cm", font("b", 24), CHU)
                T(d, (x, ey0 + 56 + 188), f"{fr['n_views']} khung", font("r", 22), XAM)
            T(d, (ex0, ey0 + 56 + 236), "Mỗi quả có ảnh cận và số khung thấy được; số của người đếm tay (7–8) chỉ để so sánh.", font("r", 26), XAM)
        if key == "2":
            T(d, (ex0, ey0 + 50 + 3 * 84 + 6), "32 ô viền xanh: quả có thật · 16 ô viền đỏ: quả không có thật, máy đếm thừa.", font("b", 28), DO)
        if key == "3":
            T(d, (ex0, ey0 + 56 + 185 + 14), "Chưa thấy quả trong các khung này. Đây là bằng chứng ảnh; số 0 lấy từ tệp kết quả (0 mặt nạ, 0 quả).", font("r", 26), XAM)
    return txt


def canh_b5b(cv, ca, ch, p, vb):
    def txt(d):
        tieu_de_phai(d, ca, 5, "Giới hạn cần nhớ")
        y = RY + 100
        for i, s in enumerate(vb["gh"]):
            a = ease((p * 4.0 - i * 0.5) / 0.5)
            col = tuple(int(c * a + PANEL[j] * (1 - a)) for j, c in enumerate(CHU))
            cc = tuple(int(c * a + PANEL[j] * (1 - a)) for j, c in enumerate(CAM))
            d.ellipse((RX + 40, y + 10, RX + 66, y + 36), fill=cc)
            for ln in ngat(d, s, font("b", 42), RW - 160):
                T(d, (RX + 90, y), ln, font("b", 42), col)
                y += 58
            y += 30
        y = RY + RH - 40 - 38 * (len(vb["minh_hoa"]) + 1)
        T(d, (RX + 40, y), "Chỗ MINH HOẠ trong video này:", font("b", 28), VANG)
        for s in vb["minh_hoa"]:
            y += 38
            T(d, (RX + 64, y), "• " + s, font("r", 27), XAM)
    return txt


# ------------------------------------------------------------------ khung chung
def ve_chung(d, ca, vb, sc, p, local, t):
    # đầu trang: thanh 5 bước
    cur = BUOC_CUA_CANH[sc]
    x = 24
    cw = 258
    for i, nme in enumerate(BUOC):
        n = i + 1
        done = (cur > n) or (sc == "b5b" and n == 5 and p > 0.99)
        act = (cur == n)
        fill = CAM if act else (38, 80, 60) if done else (30, 40, 50)
        tc = (20, 20, 20) if act else CHU if done else XAM
        hop(d, (x, 10, x + cw, 54), fill, None, 22)
        d.ellipse((x + 8, 16, x + 8 + 32, 16 + 32), fill=(255, 255, 255) if act else (20, 30, 38))
        T(d, (x + 24, 32), "✓" if done else str(n), font("db", 22), (20, 20, 20) if act else (200, 220, 210), "mm")
        T(d, (x + 48, 32), nme, font("b", 22), tc, "lm")
        if act and sc not in ("mo",):
            tot = [s for s in CANH if BUOC_CUA_CANH[s[0]] == n]
            dl = sum(s[1] for s in tot)
            before = 0.0
            for s in tot:
                if s[0] == sc:
                    break
                before += s[1]
            fr = (before + local) / dl
            d.rectangle((x + 20, 50, x + 20 + int((cw - 40) * fr), 53), fill=(20, 20, 20))
        x += cw + 8
    T(d, (W - 24, 32), ca.cfg["ten"], font("b", 24), XAM, "rm")
    # chú thích
    cap = {"mo": CAU[ca.key]["mo"], "b1": CAU[ca.key]["b1"], "b2": CAU[ca.key]["b2"], "b3": CAU[ca.key]["b3"],
           "b4": CAU[ca.key]["b4"], "b5a": (vb["ket"], vb["ket2"]), "b5b": ("Giới hạn cần nhớ: đọc kỹ trước khi dùng số này.", "Số này là ước lượng có giới hạn, không phải số tuyệt đối.")}[sc]
    hop(d, (24, CAP_Y, W - 24, CAP_Y + 108), (26, 34, 44), None, 16)
    d.rectangle((24, CAP_Y + 6, 32, CAP_Y + 102), fill=CAM)
    T(d, (52, CAP_Y + 6), cap[0], font("b", 46), CHU)
    if cap[1]:
        T(d, (52, CAP_Y + 64), cap[1], font("r", 32), (255, 214, 150))


def ve_nhat_ky(d, ca, ch, sc, p):
    b = BUOC_CUA_CANH[sc]
    hop(d, (24, LOG_Y, W - 24, H - 8), (10, 13, 17), (44, 56, 68), 10, 2)
    if b == 0:
        T(d, (40, LOG_Y + 40), "Phần dưới đây sẽ trượt các dòng nhật ký thật của pipeline (đã tua nhanh).", font("r", 24), XAM)
        return
    ti, lines = ch.nk[b]
    if len(lines) > 44:
        lines = [l for i, l in enumerate(lines) if l.startswith(("chunk", "done", "pi4", "window", "quả:", "pi4_stream")) or i % 3 == 0]
    ph = {"b1": 0.75, "b2": 0.85, "b3": 0.85, "b4": 0.85, "b5a": 0.9, "b5b": 1.0}.get(sc, 1.0)
    n = len(lines)
    if sc == "b5b":
        show = n
    else:
        show = int(min(1.0, p / ph) * n + 0.999)
    show = max(1, min(n, show))
    T(d, (40, LOG_Y + 6), ti, font("b", 20), VANG)
    fm = font("m", 21)
    rows = lines[max(0, show - 4):show]
    for i, s in enumerate(rows):
        y = LOG_Y + 34 + i * 22
        last = (i == len(rows) - 1)
        T(d, (40, y), "▸ " if last else "  ", font("m", 21), CAM)
        T(d, (66, y), s[:150], fm, CHU if last else (170, 182, 195))
    T(d, (W - 40, LOG_Y + 6), f"dòng {show}/{n}", font("m", 18), XAM, "ra")


def ve_khung(ca, ch, vb, t):
    sc, p, local, dur = canh_tai(t)
    cv = np.empty((H, W, 3), np.uint8)
    cv[:] = BG
    cv[RY:RY + RH, RX:RX + RW] = PANEL
    t_left = ve_trai(cv, ca, ch, sc, p, vb)
    if sc == "mo":
        t_r = canh_mo(cv, ca, ch, p)
    elif sc == "b1":
        t_r = canh_b1(cv, ca, ch, p, vb)
    elif sc == "b2":
        t_r = canh_b2(cv, ca, ch, p, vb)
    elif sc == "b3":
        t_r = canh_b3(cv, ca, ch, p, vb)
    elif sc == "b4":
        t_r = canh_b4(cv, ca, ch, p, vb)
    elif sc == "b5a":
        t_r = canh_b5a(cv, ca, ch, p, vb)
    else:
        t_r = canh_b5b(cv, ca, ch, p, vb)
    pil = Image.fromarray(cv)
    d = ImageDraw.Draw(pil)
    hop(d, (RX - 2, RY - 2, RX + RW + 2, RY + RH + 2), None, VIEN, 6, 2)
    t_left(d)
    t_r(d)
    ve_chung(d, ca, vb, sc, p, local, t)
    ve_nhat_ky(d, ca, ch, sc, p)
    return pil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ca")
    ap.add_argument("--giay", type=float, default=None, help="chỉ dựng N giây đầu (thử)")
    ap.add_argument("--chi", default=None, help="chỉ xuất PNG các thời điểm (giây), cách nhau dấu phẩy")
    ap.add_argument("--ra", default=None)
    a = ap.parse_args()
    ca = nap(a.ca)
    ch = chuan_bi(ca)
    vb = van_ban(ca)
    tmp = ROOT / "work/cf_demo/tmp"
    if a.chi:
        for s in a.chi.split(","):
            t = float(s)
            ve_khung(ca, ch, vb, t).save(tmp / f"xem_{a.ca}_{t:05.1f}.png")
        return
    out = a.ra or str(ROOT / "work/cf_demo/videos/process" / ca.cfg["out"])
    total = tong_giay() if a.giay is None else min(a.giay, tong_giay())
    n = int(total * FPS)
    cmd = ["nice", "-n", "10", "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "5M", "-bufsize", "10M", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-movflags", "+faststart", "-threads", "2", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        pil = ve_khung(ca, ch, vb, i / FPS)
        pr.stdin.write(pil.tobytes())
        if i % 150 == 0:
            print(f"{i}/{n}  {time.time() - t0:.0f}s", flush=True)
    pr.stdin.close()
    pr.wait()
    print("xong", out, f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
