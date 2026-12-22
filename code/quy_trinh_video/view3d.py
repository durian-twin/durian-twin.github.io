"""Vẽ đám điểm 3D bằng numpy + OpenCV (không GPU): quay quanh, camera path hiện dần, quả tô màu có số."""
import numpy as np
import cv2

MAU_QUA = [(255, 89, 94), (255, 202, 58), (138, 201, 38), (25, 130, 196), (199, 125, 255), (255, 146, 76),
           (46, 196, 182), (241, 91, 181), (158, 240, 26), (0, 187, 249), (254, 228, 64), (155, 93, 229)]


def mau_qua(i):
    return MAU_QUA[i % len(MAU_QUA)]


def khung_dau_tien(P, cams, N, nua_goc=38.0, dmax=None):
    """MINH HOẠ thứ tự hiện dần: điểm hiện ở khung đầu tiên mà camera đang nhìn về trục cây và đủ gần.
    (Không phải thứ tự thật Pi4 thêm điểm; đám điểm cuối mới là đầu ra thật.)"""
    Nc = len(cams)
    idx = np.minimum(Nc - 1, (np.arange(N) * Nc / N).astype(int))
    C = cams[idx]
    tgt = np.array([0.0, float(np.median(P[:, 1])), 0.0])
    fwd = tgt - C
    fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)
    if dmax is None:
        dmax = 2.2 * float(np.median(np.linalg.norm(C - tgt, axis=1)))
    cosg = np.cos(np.radians(nua_goc))
    first = np.full(len(P), -1, np.int32)
    for a in range(0, len(P), 8000):
        d = P[a:a + 8000, None, :] - C[None]
        r = np.linalg.norm(d, axis=2) + 1e-9
        vis = ((d * fwd[None]).sum(2) / r > cosg) & (r < dmax)
        any_ = vis.any(1)
        f = np.where(any_, vis.argmax(1), -1)
        # điểm không khung nào thấy: gán theo camera gần nhất
        near = r.argmin(1)
        first[a:a + 8000] = np.where(any_, f, near)
    return first


class Cam3D:
    def __init__(self, P, W, H, fov=38.0):
        lo, hi = np.percentile(P, 2, axis=0), np.percentile(P, 98, axis=0)
        self.c0 = (lo + hi) / 2
        ext = (hi - lo)
        self.R = float(np.linalg.norm(ext) / 2)
        self.vext = float(np.percentile(P[:, 1], 99.5) - np.percentile(P[:, 1], 0.5))
        self.W, self.H, self.fov = W, H, fov
        self.dy = 0.0
        self.f = 0.5 * H / np.tan(np.radians(fov) / 2)

    def pose(self, yaw_deg, pitch_deg=14.0, zoom=1.0):
        th, ph = np.radians(yaw_deg), np.radians(pitch_deg)
        dist = max(self.R * 2.15, 1.55 * self.vext) / zoom
        pos = self.c0 + dist * np.array([np.cos(ph) * np.sin(th), np.sin(ph), np.cos(ph) * np.cos(th)])
        fwd = self.c0 - pos
        fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, [0, 1, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        return pos, right, up, fwd

    def proj(self, X, pose):
        pos, right, up, fwd = pose
        d = X - pos
        z = d @ fwd
        zz = np.where(z > 0.05, z, 0.05)
        u = self.W / 2 + self.f * (d @ right) / zz
        v = self.H / 2 + self.dy - self.f * (d @ up) / zz
        return u, v, z


def ve_diem(img, cam, pose, P, col, mask=None, flash=None, size=2, mo=1.0):
    """Vẽ điểm lên img (RGB uint8, H×W×3). mask: điểm nào hiện. flash: (bool) điểm mới → tô sáng."""
    sel = np.arange(len(P)) if mask is None else np.nonzero(mask)[0]
    if len(sel) == 0:
        return
    u, v, z = cam.proj(P[sel], pose)
    ok = (z > 0.2) & (u >= 0) & (u < cam.W - size) & (v >= 0) & (v < cam.H - size)
    sel, u, v, z = sel[ok], u[ok].astype(np.int32), v[ok].astype(np.int32), z[ok]
    o = np.argsort(-z)
    sel, u, v, z = sel[o], u[o], v[o], z[o]
    c = col[sel].astype(np.float32)
    # mờ dần theo độ sâu để dễ thấy chiều sâu
    zr = (z - z.min()) / max(1e-6, (z.max() - z.min()))
    c = np.minimum(255.0, c * 1.3) * (1.0 - 0.30 * zr[:, None])
    if flash is not None:
        fl = flash[sel]
        c[fl] = c[fl] * 0.3 + np.array([120, 235, 255], np.float32) * 0.7
    c = np.clip(c, 0, 255).astype(np.uint8)
    if mo < 1.0:
        c = (c * mo + img[v, u] * (1 - mo)).astype(np.uint8)
    for dy in range(size):
        for dx in range(size):
            img[v + dy, u + dx] = c


def ve_duong(img, cam, pose, pts, mau, dày=2):
    if len(pts) < 2:
        return
    u, v, z = cam.proj(np.asarray(pts, float), pose)
    ok = z > 0.2
    xy = np.stack([u, v], 1).astype(np.int32)
    for i in range(len(xy) - 1):
        if ok[i] and ok[i + 1]:
            cv2.line(img, tuple(int(a) for a in xy[i]), tuple(int(a) for a in xy[i + 1]), mau, dày, cv2.LINE_AA)


def ve_vong_dat(img, cam, pose, ban_kinh, y=0.0, mau=(70, 90, 110), n=72):
    th = np.linspace(0, 2 * np.pi, n + 1)
    pts = np.stack([ban_kinh * np.cos(th), np.full_like(th, y), ban_kinh * np.sin(th)], 1)
    ve_duong(img, cam, pose, pts, mau, 1)


def ve_cau(img, cam, pose, tam, r_m, mau, so=None, mo=0.85, vien=(255, 255, 255)):
    """Một quả: vòng tròn tô màu (bán kính theo mét → pixel), trả về (u, v, r_px) để ghi số bằng PIL."""
    u, v, z = cam.proj(np.asarray(tam, float)[None], pose)
    if z[0] < 0.2:
        return None
    rp = max(5, int(cam.f * r_m / z[0]))
    ov = img.copy()
    cv2.circle(ov, (int(u[0]), int(v[0])), rp, mau, -1, cv2.LINE_AA)
    cv2.addWeighted(ov, mo, img, 1 - mo, 0, img)
    cv2.circle(img, (int(u[0]), int(v[0])), rp, vien, 2, cv2.LINE_AA)
    return int(u[0]), int(v[0]), rp
