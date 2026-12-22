"""Cửa công khai của giao diện Durian Twin (twin/static): người ngoài mở web Twin, tải video, xem cây dựng từ video của CHÍNH MÌNH.

Không đưa twin/server.py (cổng 8770) ra ngoài: nó không có đăng nhập và có hàng đợi riêng chạy đè hàng của demo. Thay vào đó demo_app
mở thêm một cổng HTTPS (DEMO_TWIN_PORT) trong CÙNG tiến trình: cùng một hàng đợi dựng, cùng bộ chặn GPU/RAM, cùng giới hạn và tự xoá
của public.py. Mọi người vào cửa này đều là khách (kể cả khi có cookie quản trị): cửa này không bao giờ cấp quyền quản trị.

Khác web Twin ở nhà: chỉ cây/việc của chính khách (theo `app.uploaders()`), không có đếm cành (ghi dữ liệu, không đăng nhập),
`/file/` chỉ trong thư mục cây của khách, không có nhật ký/GPU/RAM của máy. Giao diện được thêm một dòng báo "bản thử công khai" và
nút xoá dữ liệu bằng cách chèn `pub_twin.js` lúc phục vụ (không sửa twin/static).
"""
import re
import threading
import urllib.parse

import public
import showcase

STATIC_OK = [re.compile(p) for p in (r"/style\.css", r"/app\.js", r"/gsplat\.js", r"/vendor/three\.module\.js", r"/vendor/addons/[A-Za-z0-9_./-]+")]
INJECT = ('<style>#branchBtn,#stSys{display:none!important}'
          '#pubNote{position:fixed;left:12px;bottom:36px;z-index:60;max-width:360px;background:#3a2c10;color:#fff;padding:8px 10px;'
          'border-radius:8px;font-size:13px;line-height:1.4}#pubNote button{margin-left:6px;font-size:13px}</style>'
          '<script src="/pub.js"></script>')


def build(app):
    """Lớp xử lý yêu cầu của cửa Twin công khai, dựng từ module app (app.py)."""
    ts = app.ts
    index = (ts.STATIC / "index.html").read_text("utf-8")
    page = index.replace("</body>", INJECT + "</body>") if "</body>" in index else index + INJECT
    sec = public.security_headers(public.importmap_hash(index))

    class TwinFront(app.H):
        sec_headers = sec

        # ---- danh tính: luôn là khách
        def who(self):
            self.why = None
            self.is_guest = True
            who, self.new_guest = public.identify(app.TOKEN, self.headers.get("Cookie"))
            return who

        def limited(self, method, path):
            """True nếu đã trả lỗi (sai nguồn gốc, hoặc gửi quá nhanh)."""
            if method != "GET":
                origin = self.headers.get("Origin")
                if origin and urllib.parse.urlparse(origin).netloc != (self.headers.get("Host") or ""):
                    self.refuse("Yêu cầu từ trang khác bị từ chối.", 403, "origin")
                    return True
            if not public.rate_ok(public.ip_hash(app.TOKEN, public.client_ip(self)), public.route_cost(method, path)):
                self.refuse("Bạn gửi yêu cầu quá nhanh. Thử lại sau một phút.", 429, "rate", 60)
                return True
            return False

        @staticmethod
        def owns(who, tid):
            """Cây xem được: cây mẫu (ai cũng xem, chỉ đọc) hoặc cây do chính khách này gửi."""
            if not (ts.TREES / tid / "twin.json").is_file():
                return False
            return tid in showcase.ids() or app.uploaders().get(tid) == who["id"]

        def my_trees(self, who):
            out = []
            mine = sorted(t for t, u in app.uploaders().items() if u == who["id"])
            for tid in [*showcase.ids(), *(t for t in mine if t not in showcase.ids())]:
                t = ts.jread(ts.TREES / tid / "twin.json", {}) or {}
                if not t:
                    continue
                thumb = next((f.get("context") for f in t.get("fruits", []) if f.get("context")), None)
                out.append({"id": t.get("id"), "name": t.get("name"), "created": t.get("created"), "n_fruits": len(t.get("fruits", [])),
                            "counting": bool(t.get("preview")), "fruit_summary": t.get("fruit_summary"),
                            "height_m": (t.get("tree") or {}).get("height_m"), "thumb": thumb, "showcase": tid in showcase.ids()})
            return out

        def send_tree_file(self, who, rel):
            p = (app.ROOT / urllib.parse.unquote(rel)).resolve()
            base = ts.TREES.resolve()
            if not p.is_relative_to(base) or p == base:
                raise FileNotFoundError(rel)
            tid = p.relative_to(base).parts[0]
            if not self.owns(who, tid):
                raise FileNotFoundError(rel)                 # 404, không phải 403: không lộ cây có tồn tại
            if p.suffix == ".splat" and p.is_file() and not self.headers.get("Range") and app.gzip_ok(p, self.headers):
                return self.send_gzip(app.gzipped(p), "application/octet-stream")
            return self.send_file(p)

        def send_page(self):
            b = page.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            who = self.who()
            if self.limited("GET", path):
                return
            try:
                if path in ("/", "/index.html"):
                    return self.send_page()
                if path == "/pub.js":
                    return self.send_file(app.STATIC / "pub_twin.js")
                if path == "/api/hello":
                    return self.send_json({"app": "durian-twin", **public.hello(), "showcase": bool(showcase.ids()), "upload": not showcase.upload_off()})
                if any(r.fullmatch(path) for r in STATIC_OK):
                    p = (ts.STATIC / path.lstrip("/")).resolve()
                    if not p.is_relative_to(ts.STATIC.resolve()):
                        raise FileNotFoundError(path)
                    return self.send_file(p)
                if path == "/api/trees":
                    return self.send_json(self.my_trees(who))
                if m := re.fullmatch(r"/api/trees/([A-Za-z0-9_-]+)", path):
                    if not self.owns(who, m.group(1)):
                        raise FileNotFoundError(path)
                    return self.send_json(ts.jread(ts.TREES / m.group(1) / "twin.json", {}))
                if path == "/api/jobs":
                    return self.send_json(public.guest_jobs(app.JOBS, who["id"], ts.progress))
                if path == "/api/status":
                    return self.send_json({**public.status_view(app.status(), app.JOBS), "loop_running": False, "mem_available_mb": None})
                if path.startswith("/file/"):
                    return self.send_tree_file(who, path[6:])
                return self.send_json({"error": "không tìm thấy"}, 404)
            except FileNotFoundError:
                return self.send_json({"error": "không tìm thấy"}, 404)
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception:  # noqa  không gửi nội dung lỗi nội bộ cho người ngoài
                return self.send_json({"error": "lỗi máy chủ"}, 500)

        def do_POST(self):
            path = urllib.parse.urlparse(self.path).path
            who = self.who()
            if self.limited("POST", path):
                return
            try:
                if path == "/api/upload":
                    if showcase.upload_off():                    # bản chỉ xem (DEMO_NO_UPLOAD=1): không tạo việc, không tốn GPU/đĩa
                        return self.send_json({"error": "Bản xem mẫu: tạm chưa nhận video mới.", "code": "view_only"}, 403)
                    return self.upload(who)                      # app.H.upload: giới hạn khách, đóng dấu người gửi, chỉ nhận video
                if path == "/api/my/delete":
                    return self.send_json(public.purge_guest(app.JOBS, ts.TREES, who["id"], (ts.BUILD_TMP,)))
                if m := re.fullmatch(r"/api/jobs/([0-9a-f-]+)/retry", path):
                    job = ts.Job(m.group(1))
                    if job.path.exists() and job.d.get("state") == "error" and job.d.get("user") == who["id"] and not job.d.get("cancelled"):
                        job.update(state="queued", error=None)
                        app.WAKE.set()
                        return self.send_json({"ok": True})
                return self.send_json({"error": "không hỗ trợ"}, 404)
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception:  # noqa
                return self.send_json({"error": "lỗi máy chủ"}, 500)

        def _no(self):
            self.send_json({"error": "không hỗ trợ"}, 404)

        do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _no

    return TwinFront


def start(app, host, port):
    """Mở cửa HTTPS cho giao diện Twin trong tiến trình hiện tại (trỏ Cloudflare tunnel vào https://<host>:<port>)."""
    srv = app.Server((host, port), build(app))
    srv.tls = app.make_cert()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
