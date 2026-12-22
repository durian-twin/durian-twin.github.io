"""Hàm dùng chung cho bộ dựng video quá trình (đọc ply, camera, chiếu điểm). Chỉ đọc dữ liệu, không ghi vào thư mục dữ liệu gốc."""
import numpy as np, json


def doc_ply(p):
    with open(p, 'rb') as f:
        n = 0
        while True:
            l = f.readline()
            if l.startswith(b'element vertex'):
                n = int(l.split()[2])
            if l.startswith(b'end_header'):
                break
        dt = np.dtype([('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('r', 'u1'), ('g', 'u1'), ('b', 'u1')])
        a = np.frombuffer(f.read(n * 15), dtype=dt)
    return np.stack([a['x'], a['y'], a['z']], 1), np.stack([a['r'], a['g'], a['b']], 1)


def cam_c2w_cv(rot):
    """frames.json 'rot' (OpenGL, w2c hàng) → ma trận xoay c2w kiểu OpenCV (cột: phải, xuống, tới)."""
    r = np.array(rot, float).reshape(3, 3)
    return np.stack([r[0], -r[1], -r[2]], axis=1)


def chieu(P, pos, Rc, fov_y, W, H):
    """Chiếu điểm thế giới vào ảnh W×H của camera (pos, Rc=c2w OpenCV). Trả (u, v, z)."""
    X = (P - pos) @ Rc
    f = 0.5 * H / np.tan(np.radians(fov_y) / 2)
    z = X[:, 2]
    zz = np.where(z > 1e-6, z, 1e-6)
    return f * X[:, 0] / zz + W / 2, f * X[:, 1] / zz + H / 2, z
