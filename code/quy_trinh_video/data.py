"""Nạp dữ liệu thật của một ca (chỉ đọc) thành đối tượng Ca dùng cho bộ dựng video quá trình."""
import json, re, os
from pathlib import Path
import numpy as np
import cv2
from scipy import ndimage
from common import doc_ply
from cases import CASES

ROOT = Path("/path/to/durian")
CACHE = ROOT / "work/cf_demo/cache"


def sach(s):
    """Ẩn đường dẫn có tên người dùng, mã, máy khỏi dòng nhật ký."""
    s = re.sub(r"/(?:mnt/c/Users|home)/USERNAME/(?:[^\s/]+/)*", "…/", s)
    s = s.replace("USERNAME", "…")
    return s.rstrip()


def jload(p):
    return json.load(open(ROOT / p))


class Ca:
    pass


def rut_gon_lenh(ln):
    """'$ /…/python scripts/xxx.py a b c …' → '$ python scripts/xxx.py …' (không hiện đường dẫn dài)."""
    ln = sach(ln)
    m = re.match(r"\$ (?:\S*/)?(python|ffmpeg)\s+(\S+)", ln)
    if m:
        prog = m.group(2)
        prog = prog.split("/")[-1] if prog.startswith("…/") else prog
        return f"$ {m.group(1)} {prog} …"
    return ln[:150]


def tqdm_dong(txt, tien_to):
    """Lấy các dòng tiến độ thật dạng 'propagate in video: 45/90 [...]' từ nhật ký tqdm (tách theo \\r)."""
    out = []
    for seg in re.split(r"[\r\n]", txt):
        if tien_to not in seg:
            continue
        for part in seg.split(tien_to):
            m = re.search(r"(\d+)/(\d+) \[([^\]]+)\]", part)
            if m:
                out.append((int(m.group(1)), int(m.group(2)), f"{tien_to.strip(': ')}: {m.group(1)}/{m.group(2)} [{m.group(3)}]"))
    return out


def nap(key):
    c = CASES[key]
    o = Ca()
    o.key, o.cfg = key, c
    o.N, o.fps, o.dur = c["n_frames"], c["fps"], c["dur"]
    o.frames_pat = str(ROOT / c["frames"])
    tw = jload(c["twin"])
    o.tw = tw
    o.fruits = tw["fruits"]
    # --- đám điểm + camera ---
    P, C = doc_ply(ROOT / c["cloud"])
    rng = np.random.default_rng(0)
    if len(P) > 230000:
        sel = rng.choice(len(P), 230000, replace=False)
        sel.sort()
        P, C = P[sel], C[sel]
    o.n_cloud_real = tw["cloud"]["n_points"]
    o.P, o.C = P.astype(np.float32), C
    o.cams = np.array(tw["cameras"], float)
    # --- mặt nạ SAM 3 ---
    o.labels = None
    o.det = [dict() for _ in range(o.N)]
    if c.get("sam3"):
        z = np.load(ROOT / c["sam3"])
        o.labels = z["labels"]
        names = [str(x) for x in z["frame_names"]]
        assert len(names) == o.N, (len(names), o.N)
        for k in range(o.N):
            L = o.labels[k]
            mx = int(L.max())
            if mx == 0:
                continue
            sl = ndimage.find_objects(L, mx)
            cnt = np.bincount(L.ravel(), minlength=mx + 1)
            for oid, s in enumerate(sl, start=1):
                if s is not None and cnt[oid] > 0:
                    o.det[k][oid] = (int(cnt[oid]), (s[0].start, s[0].stop, s[1].start, s[1].stop))
    o.counts = np.array([len(d) for d in o.det])
    # số mặt nạ THẬT SAM 3 trả về mỗi khung (det_frame trong tệp kết quả; có thể nhiều hơn số nhãn còn thấy trong ảnh nhãn do chồng nhau)
    o.n_det = np.zeros(o.N, int)
    if c.get("sam3"):
        df = np.load(ROOT / c["sam3"])["det_frame"]
        o.n_det = np.bincount(df, minlength=o.N)[:o.N]
    first, best = {}, {}
    for k in range(o.N):
        for oid, (a, bb) in o.det[k].items():
            first.setdefault(oid, k)
            if oid not in best or a > best[oid][1]:
                best[oid] = (k, a)
    o.obj_first, o.obj_best = first, best
    # --- nâng 3D (quan sát) ---
    o.lift = None
    lp = CACHE / f"lift_{key}.npz"
    o.own = {}
    if lp.exists():
        z = np.load(lp)
        o.lift = {n: z[n] for n in ("k", "oid", "xyz", "fruit", "rad")}
        o.own = {(int(k), int(i)): int(f) for k, i, f in zip(o.lift["k"], o.lift["oid"], o.lift["fruit"])}
    o.fz = jload(c["fused"]) if c.get("fused") else None
    return o
