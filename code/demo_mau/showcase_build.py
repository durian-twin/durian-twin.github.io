#!/usr/bin/env python3
"""Dựng bộ cây MẪU cho bản Twin công khai (demo_app/showcase.py): vài cây thật + cây giả lập, có quả và không quả.

Mỗi cây mẫu là thư mục MỚI twin/data/trees/<id mới>/ (không sửa, không xoá cây gốc, không đụng store.json):
  - tệp lớn (ply, splat, glb, ảnh) nối bằng hard link (cùng ổ đĩa, không tốn thêm dung lượng; khác ổ thì chép);
  - mọi .json viết lại: đường dẫn trỏ sang thư mục mới; twin.json bỏ GPS, giờ quay, thời tiết, đường dẫn máy, tên thiết bị;
  - bỏ tệp .blend, ảnh chụp màn hình ui_*.png, nhật ký.
Rồi ghi demo_app/showcase.json (thứ tự trong ô chọn cây). Chạy lại được: chỉ xoá thư mục mẫu có dấu .showcase do chính script tạo.

  .venv/bin/python scripts/showcase_build.py            # dựng
  .venv/bin/python scripts/showcase_build.py --dry      # chỉ in kế hoạch
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TREES = ROOT / "twin/data/trees"
SIM = "work/sim_unity/bo2/app/trees/sim_{}_nang_sang_12fps"
MARK = ".showcase"

# (id mới, thư mục nguồn, tên hiển thị, loại, giữ bản dựng nào (None = tất cả), ghi chú đáp án)
SPECS = [
    ("demo_that_co_qua_v21", "twin/data/trees/v21", "Cây THẬT · có quả · video 21 (đếm tay 7–8)", "thật", ["gs_v21c", "hybrid099", "mesh097"],
     "Cây thật, quay bằng điện thoại. Người đếm tay 7–8 quả; máy đếm theo khoảng 8–9."),
    ("demo_that_nhieu_qua_v10", "twin/data/trees/v10", "Cây THẬT · nhiều quả · video 10 (chưa đếm tay)", "thật", None,
     "Cây thật nhiều quả; chưa có đếm tay nên số là số máy đếm."),
    ("demo_that_khong_qua_cay3", "twin/data/trees/t03_20261129_full", "Cây THẬT · chưa có quả · Cây 3 (vườn 29/11)", "thật", None,
     "Cây sầu riêng lớn, lúc quay chưa có trái: 0 quả là đúng."),
    ("demo_that_khong_qua_cay1", "twin/data/trees/t01_20261129_full", "Cây THẬT · chưa có quả · Cây 1 non (vườn 29/11)", "thật", None,
     "Cây sầu riêng non, chưa có trái: 0 quả là đúng."),
    ("demo_gia_co_qua_cay1", SIM.format("cay1_dao"), "Cây GIẢ LẬP · có quả · đáp án 32", "giả lập", None,
     "Cây trong thế giới Unity, đi qua đúng pipeline như video thật. Đáp án 32 quả; máy đếm 48 (trúng 32, thừa 16)."),
    ("demo_gia_sai_qua_cay2", SIM.format("cay2_dao"), "Cây GIẢ LẬP · sai quả · đáp án 60", "giả lập", None,
     "Cây giả lập sai quả. Đáp án 60; máy đếm 76 (trúng 59, thừa 17)."),
    ("demo_gia_it_qua_cay3", SIM.format("cay3_dao"), "Cây GIẢ LẬP · ít quả · đáp án 8", "giả lập", None,
     "Cây giả lập ít quả. Đáp án 8; máy đếm 11 (trúng 8, thừa 3)."),
    ("demo_gia_cay_non_cay8", SIM.format("cay8_dao"), "Cây GIẢ LẬP · cây non · đáp án 2", "giả lập", None,
     "Cây non trong thế giới Unity. Đáp án 2 quả; máy đếm 2."),
    ("demo_gia_ra_hoa_cay1", SIM.format("cay1_dao_hoa"), "Cây GIẢ LẬP · ra hoa, chưa quả · đáp án 0", "giả lập", None,
     "Cây giả lập giai đoạn nở hoa, chưa có quả: đáp án 0, máy đếm 0."),
]
# Bản dựng THÊM cho cây mẫu (file nằm ngoài cây gốc; nối hard link vào variants/ của cây MẪU, không sửa cây gốc).
# Cây v10 chưa có 3DGS trong twin gốc (chưa đăng ký) nhưng đã có work/gs/v10: đưa vào để Twin công khai mặc định xem 3DGS.
EXTRA_VARIANTS = {
    "demo_that_nhieu_qua_v10": [{
        "id": "gs_v10", "name": "3D Gaussian Splatting (v10)", "exp": "gs", "rank": 0, "kind": "gsplat", "generated": False,
        "file": "work/gs/v10/gs_rgb.splat", "frame": "colmap:work/gs/colmap_v10.npz", "fruit_labels": "work/gs/v10/gs_labels.npz",
        "summary": "3DGS COLMAP 540×960, 217 khung, 7000 bước (~3 phút); chỉ để nhìn, không dùng để đo. Căn vào twin bằng tâm camera, lệch ~11 cm "
                   "(kém cây 21: 4 cm) nên quả có thể lệch vài cm so với hộp quả. Chưa có nhãn thân/lá: khung Mặt nạ chỉ tách được quả và đất.",
        "metrics": {"PSNR giữ lại": "17,56 dB", "SSIM": "0,516", "Splat": "340k", "Lệch căn": "11,5 cm"},
    }],
}
LAYERS_EXTRA = {}
SKIP_SUFFIX = (".blend", ".blend1", ".log", ".bak", ".tmp")
STR_PATH = re.compile(r"^(?:twin|work|experiments|artifacts)/")


def skip(rel: Path) -> bool:
    n = rel.name
    return n.endswith(SKIP_SUFFIX) or (n.startswith("ui_") and n.endswith(".png")) or n.endswith("_preview.png") or n == MARK


def keep_variant_file(rel: Path, keep):
    if keep is None or rel.parts[0] != "variants" or len(rel.parts) != 2:
        return True
    n = rel.name
    return n.startswith("cloud.points") or any(n.startswith(k + ".") for k in keep)


def link(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:                                    # khác ổ đĩa
        shutil.copy2(src, dst)


def extra_variants(new_id: str, orig_tw: dict, dst: Path) -> list:
    """Bản dựng thêm (EXTRA_VARIANTS): nối file vào variants/ của cây mẫu, tính ma trận căn vào twin bằng twin/variants.py."""
    sys.path.insert(0, str(ROOT / "twin"))
    from variants import frame_matrix            # noqa: E402
    out = []
    for e in EXTRA_VARIANTS.get(new_id, []):
        src = ROOT / e["file"]
        if not src.is_file():
            print(f"  bỏ qua bản dựng thêm {e['id']}: thiếu {e['file']}")
            continue
        target = dst / "variants" / f"{e['id']}{src.suffix}"
        link(src, target)
        M, fit = frame_matrix(e["frame"], orig_tw)
        rec = {k: e.get(k) for k in ("id", "name", "exp", "summary", "metrics", "generated", "rank", "kind")}
        rec.update(default=True, path=target.relative_to(ROOT).as_posix(), size_mb=round(target.stat().st_size / 1e6, 1),
                   matrix=[round(float(x), 6) for x in M.T.reshape(-1)], align=fit)
        if e.get("fruit_labels"):                      # nhãn từng splat: quả (id quả của gs_labels.npz) và đất (độ cao); chưa có thân/lá
            import numpy as np
            lab = np.zeros(len(np.fromfile(src, np.uint8)) // 32, np.uint8)
            lab[np.load(ROOT / e["fruit_labels"])["fruit"] > 0] = 2
            P = np.fromfile(src, np.uint8).reshape(-1, 32)[:, :12].copy().view(np.float32).reshape(-1, 3).astype(np.float64)
            X = P @ M[:3, :3].T + M[:3, 3]
            lab[(X[:, 1] < 0.22) & (lab == 0)] = 3     # GROUND_Y của twin/layers.py
            lp = target.with_name(target.name + ".labels.bin"); lp.write_bytes(lab.tobytes())
            rec["labels"] = {"splat": lp.relative_to(ROOT).as_posix()}
            LAYERS_EXTRA.setdefault(new_id, {})[e["id"]] = {"splat": rec["labels"]["splat"]}
        out.append(rec)
    return out


def write_layers_extra(new_id: str, dst: Path):
    ex = LAYERS_EXTRA.get(new_id)
    if not ex:
        return
    lp = dst / "layers.json"
    d = json.loads(lp.read_text("utf-8")) if lp.is_file() else {
        "source": "bản dựng thêm: quả theo mặt nạ SAM 3 từng khung (gs_labels), đất theo độ cao; chưa có nhãn thân/lá",
        "names": ["leaf", "wood", "fruit", "ground", "fill"],
        "note": "Nhãn tự động, chưa kiểm bằng tay; chưa tách thân/cành khỏi lá.", "variants": {}}
    d.setdefault("variants", {}).update(ex)
    lp.write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")


def sanitize(tw: dict, new_id: str, name: str, kind: str, keep, note: str, extra=()) -> dict:
    tw["id"], tw["name"] = new_id, name
    tw["source_dir"] = ""
    cap = tw.get("capture") or {}
    for k in ("gps", "device", "phone", "time_local", "time_utc"):
        if k in cap:
            cap[k] = None
    if cap:
        tw["capture"] = cap
    tw["sun"] = None
    tw["weather"] = {"status": "off", "note": "Bản xem mẫu: ẩn vị trí, giờ quay và thời tiết."}
    vs = [v for v in tw.get("variants", []) if keep is None or v.get("id") in keep]
    for v in vs:
        v.pop("source", None)
    if keep:
        vs.sort(key=lambda v: keep.index(v["id"]))
        for v in vs:
            v["default"] = None
        vs[0]["default"] = True
    if extra:                                          # bản dựng thêm đứng đầu và là mặc định
        for v in vs:
            v["default"] = None
        vs = list(extra) + vs
    tw["variants"] = vs
    tw["showcase"] = {"kind": kind, "note": note,
                      "ground_truth": "đáp án của thế giới giả lập" if kind == "giả lập" else "xem ghi chú; không có nhãn ngoài đồng"}
    return tw


def build_one(spec, dry=False):
    new_id, src_rel, name, kind, keep, note = spec
    src, dst = ROOT / src_rel, TREES / new_id
    if not (src / "twin.json").is_file():
        raise SystemExit(f"thiếu cây nguồn {src_rel}")
    if dst.exists():
        if not (dst / MARK).is_file():
            raise SystemExit(f"{dst} đã có mà không phải cây mẫu của script này: không ghi đè")
        if not dry:
            shutil.rmtree(dst)
    old_prefix, new_prefix = src_rel.rstrip("/") + "/", f"twin/data/trees/{new_id}/"
    n_link = n_json = 0
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src)
        if skip(rel) or not keep_variant_file(rel, keep):
            continue
        if p.suffix == ".json":
            n_json += 1
            if dry:
                continue
            text = p.read_text("utf-8").replace(old_prefix, new_prefix)
            if rel.name == "twin.json":
                orig = json.loads(p.read_text("utf-8"))        # còn source_dir để căn bản dựng thêm
                extra = extra_variants(new_id, orig, dst)
                text = json.dumps(sanitize(json.loads(text), new_id, name, kind, keep, note, extra), ensure_ascii=False)
            elif rel.name == "layers.json" and keep:
                d = json.loads(text)
                if isinstance(d.get("variants"), dict):
                    d["variants"] = {k: v for k, v in d["variants"].items() if k in keep}
                text = json.dumps(d, ensure_ascii=False)
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, "utf-8")
        else:
            n_link += 1
            if not dry:
                link(p, dst / rel)
    if not dry:
        write_layers_extra(new_id, dst)
        (dst / MARK).write_text(f"cây mẫu dựng từ {src_rel} bởi scripts/showcase_build.py\n", "utf-8")
    return n_link, n_json


def check(new_id: str):
    """Mọi đường dẫn trong twin.json trỏ vào thư mục mẫu phải có thật; không còn GPS/đường dẫn máy; ảnh không có EXIF GPS."""
    d = TREES / new_id
    text = (d / "twin.json").read_text("utf-8")
    tw = json.loads(text)
    bad = []

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str) and STR_PATH.match(o):
            if not o.startswith(f"twin/data/trees/{new_id}/") or not (ROOT / o).exists():
                bad.append(o)
    walk(tw)
    for needle in ("/home/", "/mnt/", "USERNAME", "gps\": {", "Open-Meteo"):
        if needle in text:
            bad.append(f"còn chuỗi {needle!r}")
    try:
        from PIL import Image
        for p in list(d.glob("frames/*.jpg"))[:400] + list(d.glob("fruits/*/*.jpg"))[:400]:
            with Image.open(p) as im:
                if 0x8825 in im.getexif():
                    bad.append(f"EXIF GPS: {p.relative_to(ROOT)}")
                    break
    except ImportError:
        pass
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    out = []
    for spec in SPECS:
        n_link, n_json = build_one(spec, a.dry)
        bad = [] if a.dry else check(spec[0])
        print(f"{spec[0]:28s} {n_link:4d} tệp nối, {n_json:2d} json" + (f"  LỖI: {bad[:5]}" if bad else "  ok"))
        if bad:
            sys.exit(1)
        out.append(spec[0])
    if not a.dry:
        meta = {s[0]: {"name": s[2], "kind": s[3], "note": s[5]} for s in SPECS}
        (ROOT / "demo_app/showcase.json").write_text(json.dumps({"trees": out, "meta": meta}, ensure_ascii=False, indent=1), "utf-8")
        print("đã ghi demo_app/showcase.json")


if __name__ == "__main__":
    main()
