"""Nâng mặt nạ SAM 3 lên 3D đúng như pipeline (scripts/fruitcount.py: load + observations), rồi đổi sang hệ toạ độ twin.
Chạy dưới trần RAM, không GPU:  CUDA_VISIBLE_DEVICES= experiments/.../cap.sh 2200M .venv/bin/python work/cf_demo/tools/prep_lift.py 1
Ra: work/cf_demo/cache/lift_<ca>.npz (k, oid, xyz_twin, fruit, rad)"""
import sys, json, os
import numpy as np
sys.path.insert(0, "scripts"); sys.path.insert(0, "work/cf_demo/tools")
import fruitcount
from cases import CASES


def umeyama(X, Y):
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    S = Yc.T @ Xc / len(X); U, D, Vt = np.linalg.svd(S); Sg = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0: Sg[2, 2] = -1
    R = U @ Sg @ Vt; s = (D * np.diag(Sg)).sum() / (Xc ** 2).sum() * len(X)
    return s, R, my - s * R @ mx


def main(key):
    c = CASES[key]
    sc = fruitcount.load(c["pi4"], c["sam3"], c["keyjson"], ref=c.get("ref"))
    obs = fruitcount.observations(sc)
    print("obs", len(obs), "khung", sc.N)
    fz = json.load(open(c["fused"])); tw = json.load(open(c["twin"]))
    # khớp hệ toạ độ gộp (fused) → twin bằng tâm quả (cùng thứ tự: twin.fruits[i] ↔ fused.fruits[i])
    A = np.array([f["center"] for f in fz["fruits"]]); B = np.array([f["center"] for f in tw["fruits"]])
    assert len(A) == len(B), (len(A), len(B))
    s, R, t = umeyama(A, B)
    res = np.linalg.norm((s * (R @ A.T).T + t) - B, axis=1)
    print("Sim(3) fused→twin: s=%.4f  sai số tâm quả TB %.4f m, max %.4f m" % (s, res.mean(), res.max()))
    # quả của từng quan sát
    own = {}
    for fi, f in enumerate(fz["fruits"]):
        for k, o in f["obs"]:
            own[(int(k), int(o))] = fi
    ks = sorted(obs.keys())
    K = np.array([k for k, o in ks]); O = np.array([o for k, o in ks])
    X = np.array([obs[q][0] for q in ks]); X = s * (R @ X.T).T + t
    rad = np.array([obs[q][1] for q in ks]) * s
    fr = np.array([own.get(q, -1) for q in ks])
    print("quan sát gán vào quả:", int((fr >= 0).sum()), "/", len(ks))
    np.savez_compressed(f"work/cf_demo/cache/lift_{key}.npz", k=K, oid=O, xyz=X.astype(np.float32), fruit=fr, rad=rad.astype(np.float32),
                        s=s, res_mean=res.mean(), res_max=res.max())


if __name__ == "__main__":
    main(sys.argv[1])
