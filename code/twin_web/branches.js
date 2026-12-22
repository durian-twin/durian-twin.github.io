/* Đếm cành mọc từ thân: người bấm vào chỗ cành mọc ra, server định vị 3D (branches.py),
   trang này chiếu các cành đã ghi lên mọi khung để không đếm một cành hai lần.
   Chế độ “Duyệt đề xuất”: máy tìm cành (branches_auto.py), người nhận / gộp / bỏ từng cái. */
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const file = (p) => "/file/" + p.split("/").map(encodeURIComponent).join("/");
const num = (v, d = 2) => (v == null || Number.isNaN(+v) ? "—" : Number(v).toFixed(d).replace(".", ","));
const api = (u, o) => fetch(u, o).then((r) => r.json().then((j) => (r.ok ? j : Promise.reject(new Error(j.error || r.status)))));
const NS = "http://www.w3.org/2000/svg";
const COL = { confirmed: "#ffe14d", probable: "#35d6ff", unsure: "#ff7df0" };
const VI = { confirmed: "chắc chắn", probable: "khá chắc", unsure: "chưa chắc" };
const qs = new URLSearchParams(location.search);

const S = { sets: [], id: null, D: null, f: 1, sel: qs.get("sel"), mode: "mark", vb: null, left: null, busy: false, ap: null, follow: false, job: null };
const W = () => S.D.meta.w, H = () => S.D.meta.h;
const pad = (i) => String(i).padStart(4, "0");
const img = (f) => file(`${S.D.base}/frames/f_${pad(f)}.jpg`);
const thumb = (f) => file(`${S.D.base}/thumbs/f_${pad(f)}.jpg`);
const sel = () => S.D?.branches.find((b) => b.id === S.sel);

function say(t, bad = false) { const m = $("#msg"); m.textContent = t; m.style.color = bad ? "var(--bad)" : ""; }

function project(f, p) {
  const c = S.D.cams[f - 1]; const d = [p[0] - c.t[0], p[1] - c.t[1], p[2] - c.t[2]];
  const q = [0, 1, 2].map((k) => c.r[0][k] * d[0] + c.r[1][k] * d[1] + c.r[2][k] * d[2]);
  if (q[2] <= 0.05) return null;
  return [(c.fx * q[0]) / q[2] + c.cx, (c.fy * q[1]) / q[2] + c.cy];
}
function facing(f, b) {
  const t = S.D.cams[f - 1].t; const d = [t[0] - b.p[0], t[1] - b.p[1], t[2] - b.p[2]];
  return (b.n[0] * d[0] + b.n[1] * d[1] + b.n[2] * d[2]) / Math.hypot(...d);
}

/* ---------------------------------------------------------------- nạp */
async function loadSets(want) {
  S.sets = await api("/api/branches");
  $("#setSel").innerHTML = S.sets.map((s) => `<option value="${esc(s.id)}">${esc(setLabel(s))}</option>`).join("");
  $("#empty").hidden = S.sets.length > 0;
  const byTree = S.sets.find((s) => s.tree_ids?.includes(qs.get("tree")));
  const id = [want, S.id, qs.get("set"), byTree?.id, S.sets[0]?.id].find((x) => x && S.sets.some((s) => s.id === x));
  if (id) await loadSet(id); else render();
}
async function loadSet(id) {
  const D = await api(`/api/branches/${encodeURIComponent(id)}`);
  const changed = id !== S.id;
  S.id = id; S.D = D; $("#setSel").value = id;
  if (changed) {
    S.left = null; S.vb = null; S.ap = null; S.follow = false; S.job = null; closePop();
    if (!D.branches.some((b) => b.id === S.sel)) S.sel = null;
    const q = +qs.get("f"); S.f = q >= 1 && q <= D.n_frames ? q : Math.max(1, sel()?.obs[0]?.frame || Math.round(D.n_frames * 0.3));
    setMode(!D.axis ? "trunk" : "mark");
    $("#fr").max = D.n_frames;
    $("#strip").innerHTML = Array.from({ length: D.n_frames }, (_, i) => `<button data-f="${i + 1}" title="khung ${i + 1}"><img loading="lazy" src="${thumb(i + 1)}" alt=""></button>`).join("");
    $("#back").href = D.meta.tree_ids?.[0] ? `./#${D.meta.tree_ids[0]}` : "./";
    history.replaceState(null, "", `?set=${encodeURIComponent(id)}`);
    watchAuto();
  }
  if (!D.auto?.proposals.some((q) => q.pid === S.ap)) S.ap = null;
  render();
}
async function op(body, ok) {
  if (S.busy) return;
  S.busy = true;
  try {
    const D = await api(`/api/branches/${encodeURIComponent(S.id)}/op`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    if (body.op === "locate") return D;
    const before = new Set(S.D.branches.map((b) => b.id));
    S.D = D;
    if (body.op === "add_obs") S.sel = body.id ?? D.branches.find((b) => !before.has(b.id))?.id ?? S.sel;
    if (!D.branches.some((b) => b.id === S.sel)) S.sel = null;
    const o = S.sets.find((s) => s.id === S.id);
    if (o) { o.counts = D.counts; o.ready = !!D.axis; o.pending = D.auto?.n.new; const el = $(`#setSel option[value="${CSS.escape(S.id)}"]`); if (el) el.textContent = setLabel(o); }
    if (!D.auto?.proposals.some((q) => q.pid === S.ap)) S.ap = null;
    say(ok || "đã lưu"); render();
    return D;
  } catch (e) { say(e.message, true); } finally { S.busy = false; }
}

/* ---------------------------------------------------------------- đề xuất của máy: tìm, vẽ, duyệt từng cành */
const prop = () => S.D?.auto?.proposals.find((q) => q.pid === S.ap);
const active = (j) => j && (j.state === "queued" || j.state === "running");
const setLabel = (s) => `${s.name} · ${s.ready ? `${s.counts.low}–${s.counts.likely} cành` : "chưa đánh dấu thân"}${s.pending ? ` · ${s.pending} đề xuất chờ duyệt` : ""}`;

function projLine(f, q) { return q.line.map((p) => project(f, p)); }
function lineBox(f, q) {                       // khung bao đường đề xuất trên một khung hình; null nếu gốc nằm ngoài ảnh
  const L = projLine(f, q); const b = L[0];
  if (!b || b[0] < 0 || b[0] > W() || b[1] < 0 || b[1] > H()) return null;
  const P = L.filter(Boolean); const xs = P.map((p) => Math.max(0, Math.min(W(), p[0]))), ys = P.map((p) => Math.max(0, Math.min(H(), p[1])));
  return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
}
const extent = (b) => (b ? Math.hypot(b.x1 - b.x0, b.y1 - b.y0) : -1);
function zoomProp() {
  const q = prop(); if (!q) return;
  const b = lineBox(S.f, q);
  if (!b) { S.vb = { x: 0, y: 0, w: W(), h: H() }; return; }
  const w = Math.max(W() / 2.2, Math.min(W(), 2.2 * Math.max(b.x1 - b.x0, ((b.y1 - b.y0) * W()) / H()))), h = (w * H()) / W();
  S.vb = w >= W() ? { x: 0, y: 0, w: W(), h: H() } : { x: Math.max(0, Math.min(W() - w, (b.x0 + b.x1 - w) / 2)), y: Math.max(0, Math.min(H() - h, (b.y0 + b.y1 - h) / 2)), w, h };
}
function viewFrames(q, n = 6) {                // vài khung để xem một đề xuất: khung thấy gốc trước, rồi khung ủng hộ rải đều
  const base = q.marks.map((m) => m[0]);
  const rest = q.frames.filter((f) => !base.includes(f));
  const need = Math.max(0, n - base.length);
  const pick = rest.length <= need ? rest : Array.from({ length: need }, (_, i) => rest[Math.floor(((i + 0.5) * rest.length) / need)]);
  return [...base, ...pick].map((f) => ({ f, base: base.includes(f) }));
}
function selectProp(pid) {
  S.ap = pid; S.sel = null; closePop();
  const q = prop();
  if (q) {
    const cand = q.marks.length ? q.marks.map((m) => m[0]) : q.frames;
    const seen = cand.filter((f) => lineBox(f, q)).sort((a, b) => extent(lineBox(a, q)) - extent(lineBox(b, q)));   // cỡ vừa: không quá xa, không dí sát
    S.f = seen[Math.floor(seen.length / 2)] ?? cand[0] ?? S.f;
    S.follow = true; zoomProp();
  }
  render();
  const row = $(`#left tr[data-p="${pid}"]`), box = $("#left");       // chỉ cuộn cột trái, không cuộn cả trang
  if (row) { const r = row.getBoundingClientRect(), b = box.getBoundingClientRect(); if (r.top < b.top) box.scrollTop -= b.top - r.top + 30; else if (r.bottom > b.bottom) box.scrollTop += r.bottom - b.bottom + 30; }
}
function stepProp(d, pendingOnly = false) {
  const L = S.D?.auto?.proposals || []; if (!L.length) return;
  let i = L.findIndex((q) => q.pid === S.ap);
  for (let k = 0; k < L.length; k++) { i = (i + d + L.length) % L.length; if (!pendingOnly || L[i].state === "new") return selectProp(L[i].pid); }
}
async function decide(kind, into) {
  const q = prop(); if (!q) return;
  const pid = q.pid;
  const body = kind === "accept" ? { op: "auto_accept", pid, into: into || undefined } : { op: kind === "reject" ? "auto_reject" : "auto_reset", pid };
  const msg = kind === "accept" ? (into ? `đã gộp ${pid} vào ${into}` : `đã nhận ${pid} thành cành mới`) : kind === "reject" ? `đã bỏ ${pid} (Hoàn tác để lấy lại)` : `${pid} chờ duyệt lại`;
  if (!(await op(body, msg)) || kind === "reset") return;
  if (S.D.auto.n.new) stepProp(1, true); else { say(`${msg} · đã duyệt hết đề xuất`); render(); }
}
function primaryDecision() {                   // phím Enter = nút được tô đậm
  const q = prop(); if (!q || q.state !== "new") return;
  if (q.dup) return decide("accept", q.dup.id);
  if (q.low || !q.marks.length) return say("đề xuất này cần xem kỹ: bấm nút cụ thể hoặc N / X", true);
  decide("accept");
}

function autoBoxHtml() {
  const D = S.D, A = D.auto, j = S.job;
  let h = `<div class="sec">Tìm cành tự động</div>`;
  if (active(j)) {
    h += `<div class="steps">${j.steps.map((s) => `<div class="step ${s.state}">${esc(s.label)}${s.seconds ? ` · ${num(s.seconds, 0)} s` : ""}</div>`).join("")}</div>
      <div class="note">${j.waiting ? `Đang chờ: ${esc(j.waiting)}` : j.state === "queued" ? "Đang xếp hàng, chờ việc trước xong." : "Đang chạy…"}</div>`;
    return h;
  }
  if (j?.state === "error") h += `<div class="note" style="color:var(--bad)">Lần chạy gần nhất lỗi: ${esc(j.error || "")}</div>`;
  if (!A) return h + `<button class="tb-btn sm primary" id="autoRun">Tìm cành tự động</button>
    <div class="note">Máy đề xuất cành, bạn duyệt từng cái. Chỉ đề xuất đã nhận mới được tính. Lần đầu cần GPU khoảng 4 phút.</div>`;
  return h + `<div class="pr"><span>Máy đề xuất ${A.proposals.length}</span><span>${A.n.new} chờ duyệt<span class="sub">${A.n.accepted} đã nhận · ${A.n.rejected} đã bỏ</span></span></div>
    <div class="btnrow"><button class="tb-btn sm ${A.n.new && S.mode !== "review" ? "primary" : ""}" id="autoReview">Duyệt từng cành</button><button class="tb-btn sm" id="autoRun" title="Chạy lại với trục thân hiện tại; giữ các quyết định đã duyệt">Tìm lại</button></div>`;
}
function renderAutoBox() { const b = $("#autoBox"); if (b && S.D) b.innerHTML = autoBoxHtml(); }

function propTable() {
  const A = S.D.auto; const st = { new: "chờ", accepted: "nhận", rejected: "bỏ" };
  return `<div class="note">Xếp từ gốc lên ngọn.</div><table class="tbl"><tr><th>đề xuất</th><th>cao m</th><th>góc</th><th>mức</th><th>duyệt</th></tr>
    ${A.proposals.map((q) => `<tr class="clk ${q.pid === S.ap ? "on" : ""} st-${q.state}" data-p="${q.pid}"><td><i class="sw sq ${q.tier}"></i>${q.pid}${q.low ? ' <span title="sát mặt đất, có thể là rễ">⚠</span>' : ""}</td><td>${num(q.height_m)}</td><td>${q.angle ?? "—"}°</td><td>${VI[q.tier]}</td><td>${q.state === "accepted" ? q.branch : q.state === "new" && q.dup ? `≈ ${q.dup.id}?` : st[q.state]}</td></tr>`).join("")}</table>`;
}

function crop(f, cx, cy, size, inner, cap, on) {
  return `<figure class="${on ? "on" : ""}" data-goto="${f}"><svg viewBox="${cx - size / 2} ${cy - size / 2} ${size} ${size}"><image href="${img(f)}" width="${W()}" height="${H()}"/>${inner(size)}</svg><figcaption>${cap}</figcaption></figure>`;
}
function propCrops(q) {
  const show = $("#showAuto").checked;
  return viewFrames(q).map(({ f, base }) => {
    const L = projLine(f, q); const b = lineBox(f, q) || null; const P = L.filter(Boolean); if (!P.length) return "";
    const c = b ? [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2] : P[Math.floor(P.length / 2)];
    const size = Math.max(260, Math.min(900, b ? 1.5 * Math.max(b.x1 - b.x0, b.y1 - b.y0) : 520));
    return crop(f, c[0], c[1], size, (s) => (!show ? "" : `<polyline points="${P.map((p) => p.join(",")).join(" ")}" stroke="#fff" stroke-width="${s / 130}" stroke-dasharray="${s / 40} ${s / 50}" opacity=".85"/>${L[0] ? `<circle cx="${L[0][0]}" cy="${L[0][1]}" r="${s / 18}" stroke="#ff9f3a" stroke-width="${s / 90}"/>` : ""}`),
      `khung ${f}${base ? "" : " · phần cành"}`, f === S.f);
  }).join("");
}
function propPanel() {
  const D = S.D, A = D.auto, q = prop();
  if (!q) return `<div class="note">${A ? "Chọn một đề xuất trong bảng bên trái." : "Chưa có đề xuất. Bấm “Tìm cành tự động” ở cột trái."}</div>` + chart();
  const i = A.proposals.indexOf(q) + 1;
  const dup = q.state === "new" && q.dup ? D.branches.find((b) => b.id === q.dup.id) : null;
  const others = D.branches.filter((b) => b.id !== q.dup?.id);
  let act = "";
  if (q.state === "new") act = `<div class="btnrow">
      ${q.dup ? `<button class="tb-btn sm primary" data-act="merge" data-into="${q.dup.id}">Cùng cành ${q.dup.id} — gộp</button><button class="tb-btn sm" data-act="accept">Cành khác — nhận mới</button>`
        : `<button class="tb-btn sm ${q.low || !q.marks.length ? "" : "primary"}" data-act="accept">Nhận thành cành mới</button>`}
      <button class="tb-btn sm" data-act="reject">Bỏ (không phải cành)</button></div>
    ${others.length ? `<div class="inline"><span class="dim">Gộp vào cành khác</span><select id="mergeInto"><option value="">—</option>${others.map((b) => `<option value="${b.id}">${b.id} · ${num(b.height_m)} m · ${b.angle}°</option>`).join("")}</select></div>` : ""}`;
  else if (q.state === "accepted") act = `<div class="note">Đã nhận vào cành <b>${q.branch}</b>.</div><div class="btnrow"><button class="tb-btn sm" data-act="show" data-into="${q.branch}">Xem cành ${q.branch}</button></div>`;
  else act = `<div class="note">Đã bỏ.</div><div class="btnrow"><button class="tb-btn sm" data-act="reset">Xét lại</button></div>`;
  return `<div class="inline"><button class="ib" data-act="prev" title="Đề xuất trước (↑)">◂</button><span class="dim">${i}/${A.proposals.length} · còn ${A.n.new} chờ duyệt</span><button class="ib" data-act="next" title="Đề xuất sau (↓)">▸</button></div>
    ${q.low ? `<div class="note warn">⚠ Gốc sát mặt đất${D.meta.ground_h == null ? " (chưa đặt mặt đất, đang đoán theo mốc thân thấp nhất)" : ""}: dễ là rễ nổi hoặc vật dưới đất.</div>` : ""}
    ${!q.marks.length ? `<div class="note warn">⚠ Gốc khuất sau thân ở mọi khung, chỉ thấy phần cành ló ra. Nếu nhận, chỗ mọc là do máy suy ra.</div>` : ""}
    ${q.dup && q.state === "new" ? `<div class="note warn">Có thể trùng cành ${q.dup.id} đã ghi (lệch cao ${Math.abs(q.dup.dh_cm)} cm, góc ${Math.abs(q.dup.dangle)}°). So ảnh hai bên trước khi chọn.</div>` : ""}
    ${act}
    <div class="pr"><span>Mức máy chấm</span><span>${VI[q.tier]}<span class="sub">${q.support} khung ủng hộ · ${q.refute} khung phản bác · góc nhìn trải ${q.span}°</span></span></div>
    <div class="pr"><span>Cao chỗ mọc</span><span>${num(q.height_m)}<span class="u">m</span><span class="sub">góc quanh thân ${q.angle ?? "—"}° · ngóc ${q.el}°</span></span></div>
    <div class="sec">Ảnh · vòng cam: chỗ máy cho là gốc cành</div>
    <div class="obs two">${propCrops(q)}</div>
    ${dup && dup.obs.length ? `<div class="sec">Cành ${dup.id} đã ghi (để so)</div><div class="obs">${dup.obs.slice(0, 3).map((o) => crop(o.frame, o.u, o.v, 300, () => `<circle cx="${o.u}" cy="${o.v}" r="26" stroke="${COL[dup.status]}" stroke-width="5"/>`, `khung ${o.frame}`, o.frame === S.f)).join("")}</div>` : ""}
    <div class="note">Enter: nút tô đậm · N: nhận mới · X: bỏ · ↑ ↓: đề xuất trước, sau · H: ẩn/hiện đường máy vẽ để nhìn ảnh gốc.</div>`;
}

function drawProps(svg, k) {
  S.pmarks = [];
  if (S.mode !== "review" || !S.D.auto || !$("#showAuto").checked) return;
  const L = S.D.auto.proposals.filter((q) => q.pid === S.ap || q.state === "new").sort((a, b) => (a.pid === S.ap) - (b.pid === S.ap));
  for (const q of L) {
    const on = q.pid === S.ap, front = facing(S.f, q) > -0.3;
    if (!front && !on && !$("#showBack").checked) continue;
    const P = projLine(S.f, q); const x = P[0];
    if (!x || x[0] < 0 || x[0] > W() || x[1] < 0 || x[1] > H()) continue;
    const v = S.vb; if (!on && (x[0] < v.x || x[0] > v.x + v.w || x[1] < v.y || x[1] > v.y + v.h)) continue;   // gốc ngoài vùng đang xem
    const col = on ? "#fff" : COL[q.tier]; const g = el("g", { class: "mk pp", opacity: on ? 1 : 0.7 }, svg);
    el("polyline", { points: P.filter(Boolean).map((p) => p.join(",")).join(" "), stroke: col, "stroke-width": (on ? 2.4 : 1.4) * k, "stroke-dasharray": `${7 * k} ${5 * k}` }, g);
    const s = (on ? 9 : 6) * k;
    el("rect", { class: "base", x: x[0] - s, y: x[1] - s, width: 2 * s, height: 2 * s, stroke: on ? "#ff9f3a" : col, "stroke-width": (front ? 2.4 : 1.1) * k, "stroke-dasharray": front ? "" : `${3 * k} ${2 * k}` }, g);
    const end = P.filter(Boolean).at(-1), w = 34 * k, h = 16 * k;
    const lx = Math.max(S.vb.x, Math.min(S.vb.x + S.vb.w - w, end[0] - w / 2)), ly = Math.max(S.vb.y, Math.min(S.vb.y + S.vb.h - h, end[1] - h - 4 * k));
    el("rect", { x: lx, y: ly, width: w, height: h, rx: 2 * k }, g);
    el("text", { x: lx + w / 2, y: ly + h * 0.76, "text-anchor": "middle", "font-size": 11.5 * k, fill: col }, g).textContent = q.pid;
    S.pmarks.push({ pid: q.pid, x: x[0], y: x[1], box: [lx, ly, w, h] });
  }
}

let watchT = null;
async function watchAuto() {                   // theo dõi việc "tìm cành" của bộ đang mở
  clearTimeout(watchT);
  const sid = S.id; if (!sid) return;
  const jobs = await api("/api/jobs").catch(() => null);
  if (sid !== S.id) return;
  if (!jobs) { watchT = setTimeout(watchAuto, 5000); return; }
  const j = jobs.filter((x) => x.kind === "branches_auto" && x.set_id === sid).sort((a, b) => b.created - a.created)[0] || null;
  const finished = active(S.job) && S.job.id === j?.id && j.state === "done";
  S.job = j; renderAutoBox();
  if (finished) {
    await loadSet(sid); const s = S.sets.find((x) => x.id === sid); if (s) { s.pending = S.D.auto?.n.new; s.ready = !!S.D.axis; const o = $(`#setSel option[value="${CSS.escape(sid)}"]`); if (o) o.textContent = setLabel(s); }
    say(`máy đề xuất ${S.D.auto?.proposals.length ?? 0} cành`); setMode("review"); renderAutoBox(); return;
  }
  if (active(j)) watchT = setTimeout(watchAuto, 3000);
}
async function runAuto() {
  try {
    const r = await api(`/api/branches/${encodeURIComponent(S.id)}/auto`, { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    S.job = { id: r.job, state: "queued", steps: [] }; renderAutoBox(); say("đã xếp hàng tìm cành"); watchAuto();
  } catch (e) { say(e.message, true); }
}

/* ---------------------------------------------------------------- vẽ */
function render() { renderLeft(); renderStage(); renderStrip(); renderRight(); renderBanner(); }

function renderLeft() {
  const D = S.D; const el = $("#left");
  if (!D) { el.innerHTML = ""; return; }
  const c = D.counts, fc = D.meta.field_count;
  const diff = fc == null ? "" : fc >= c.low && fc <= c.likely ? "nằm trong khoảng đếm" : fc > c.likely ? `thực địa nhiều hơn ${fc - c.likely}` : `bộ đếm thừa ${c.low - fc} so với thực địa`;
  el.innerHTML = `<div class="big">
      <div><div class="l">Số cành</div><div class="v">${c.low === c.likely ? c.low : `${c.low}–${c.likely}`}</div><div class="s">${c.confirmed} chắc · ${c.probable} khá chắc</div></div>
      <div><div class="l">Đã thấy tối đa</div><div class="v">${c.seen}</div><div class="s">${c.unsure} chưa chắc</div></div></div>
    <div class="note">Chỉ gồm cành đã đánh dấu hoặc đã nhận từ máy${D.auto?.n.new ? ` (còn ${D.auto.n.new} đề xuất chưa duyệt, chưa tính)` : ""}. Cành bị lá che hoặc nằm ngoài khung chưa được tính, nên số thật có thể cao hơn.</div>
    <div id="autoBox">${autoBoxHtml()}</div>
    <div class="inline"><span class="dim">Đếm thực địa</span><input id="field" type="number" min="0" max="999" value="${fc ?? ""}" placeholder="—"><span class="dim">${diff}</span></div>
    ${S.mode === "review" && D.auto ? propTable() : `<table class="tbl"><tr><th>cành</th><th title="độ cao chỗ mọc, tính từ mặt đất">cao m</th><th title="góc quanh thân, tương đối (không phải hướng la bàn)">góc</th><th>khung</th><th>mức</th></tr>
      ${D.branches.slice().reverse().map((b) => `<tr class="clk ${b.id === S.sel ? "on" : ""}" data-b="${b.id}"><td><i class="sw ${b.status}"></i>${b.id}</td><td>${num(b.height_m)}</td><td>${b.angle}°</td><td>${b.n_frames}</td><td>${VI[b.status]}</td></tr>`).join("") || `<tr><td colspan="5" class="dim">Chưa đánh dấu cành nào.</td></tr>`}</table>`}
    <div class="btnrow"><button class="tb-btn sm" id="undo" ${D.can_undo ? "" : "disabled"}>↶ Hoàn tác</button><a class="tb-btn sm" href="/api/branches/${encodeURIComponent(S.id)}/csv" download>⬇ CSV</a></div>
    <div class="sec">Ghi chú</div><textarea id="note">${esc(D.meta.note || "")}</textarea>
    <div class="sec">Thước đo</div>
    <div class="pr"><span>Mặt đất</span><span>${D.meta.ground_h == null ? "chưa đặt" : "đã đặt"}<span class="sub">${D.meta.ground_h == null ? "độ cao đang tính từ mốc thân thấp nhất" : "bấm lại ở chế độ Mặt đất để sửa"}</span></span></div>
    <div class="pr"><span>Thang đo</span><span>${D.meta.calibrated_by ? `theo ${D.meta.calibrated_by.branch} = ${num(D.meta.calibrated_by.height_m)} m` : "chưa kiểm chứng"}<span class="sub">${D.meta.calibrated_by ? `hệ số ${num(D.meta.scale)}` : "theo Pi4, có thể lệch 20% hoặc hơn"}</span></span></div>
    ${D.meta.calibrated_by ? `<button class="tb-btn sm" id="uncal">Bỏ hiệu chỉnh</button>` : ""}`;
}

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent?.appendChild(e); return e;
}
const unit = () => { const s = $("#stage"); const v = S.vb; return Math.max(v.w / (s.clientWidth || 1), v.h / (s.clientHeight || 1)); }; // pixel ảnh / pixel màn hình
function applyVB() { const v = S.vb; $("#stage").setAttribute("viewBox", `${v.x} ${v.y} ${v.w} ${v.h}`); }
function fit() { S.vb = { x: 0, y: 0, w: W(), h: H() }; renderStage(); }

function renderStage() {
  const svg = $("#stage"); svg.innerHTML = "";
  if (!S.D) return;
  if (!S.vb) S.vb = { x: 0, y: 0, w: W(), h: H() };
  applyVB();
  el("image", { href: img(S.f), x: 0, y: 0, width: W(), height: H() }, svg);
  const k = unit(); const used = []; S.marks = [];
  for (const b of S.D.branches) {
    const x = project(S.f, b.p); if (!x || x[0] < 0 || x[0] > W() || x[1] < 0 || x[1] > H()) continue;
    if (S.mode === "review" && (!$("#showAuto").checked || (prop()?.dup && b.id !== prop().dup.id))) continue;
    const front = facing(S.f, b) > -0.3, on = b.id === S.sel;
    if (!front && !on && !$("#showBack").checked) continue;
    const col = on ? "#ff9f3a" : COL[b.status];
    const c = project(S.f, b.p.map((p, i) => p - 0.05 * b.n[i])) || x;
    const w = 38 * k, h = 17 * k;
    let right = x[0] >= c[0]; if (x[0] + 70 * k > S.vb.x + S.vb.w) right = false; if (x[0] - 70 * k < S.vb.x) right = true;
    let ly = x[1] - h / 2; while (used.some((u) => u.r === right && Math.abs(u.y - ly) < h + k)) ly -= h + k;
    used.push({ r: right, y: ly });
    const lx = right ? x[0] + 30 * k : x[0] - 30 * k - w;
    const g = el("g", { class: "mk", opacity: S.mode === "review" ? 0.75 : 1 }, svg);
    el("line", { x1: x[0], y1: x[1], x2: right ? lx : lx + w, y2: ly + h / 2, stroke: col, "stroke-width": k }, g);
    el("circle", { cx: x[0], cy: x[1], r: (on ? 10 : 7) * k, stroke: col, "stroke-width": (front ? 2.6 : 1.1) * k, "stroke-dasharray": front ? "" : `${3 * k} ${2 * k}` }, g);
    el("rect", { x: lx, y: ly, width: w, height: h, rx: 2 * k }, g);
    el("text", { x: lx + w / 2, y: ly + h * 0.75, "text-anchor": "middle", "font-size": 12 * k, fill: col }, g).textContent = b.id;
    S.marks.push({ id: b.id, x: x[0], y: x[1], box: [lx, ly, w, h] });
    for (const o of b.obs) if (o.frame === S.f) el("path", { d: `M${o.u - 6 * k} ${o.v - 6 * k}l${12 * k} ${12 * k}M${o.u + 6 * k} ${o.v - 6 * k}l${-12 * k} ${12 * k}`, stroke: col, "stroke-width": 1.5 * k }, g);
  }
  drawProps(svg, k);
  if (S.mode === "trunk") {
    for (const [f, v, ul, ur] of S.D.trunk) if (f === S.f) el("path", { d: `M${ul} ${v}H${ur}M${ul} ${v - 9 * k}v${18 * k}M${ur} ${v - 9 * k}v${18 * k}`, stroke: "#46c98b", "stroke-width": 2.5 * k }, svg);
    if (S.left && S.left.f === S.f) el("path", { d: `M0 ${S.left.v}H${W()}M${S.left.u} ${S.left.v - 12 * k}v${24 * k}`, stroke: "#46c98b", "stroke-width": 1.2 * k, "stroke-dasharray": `${5 * k} ${4 * k}` }, svg);
  }
  $("#finfo").textContent = `khung ${S.f}/${S.D.n_frames} · ${num((S.f - 1) / S.D.meta.fps, 1)} s`;
  $("#fr").value = S.f;
}

function renderStrip() {
  if (!S.D) return;
  const has = new Set(S.mode === "review" ? prop()?.frames || [] : (sel()?.obs || []).map((o) => o.frame));
  for (const b of $("#strip").children) { const f = +b.dataset.f; b.classList.toggle("on", f === S.f); b.classList.toggle("has", has.has(f)); }
  const cur = $(`#strip [data-f="${S.f}"]`);
  if (cur) { const s = $("#strip"); const x = cur.offsetLeft - s.offsetLeft; if (x < s.scrollLeft || x > s.scrollLeft + s.clientWidth - 50) s.scrollLeft = x - s.clientWidth / 2; }
}

function chart() {
  const R = S.D.branches; if (!R.length) return "";
  const w = 300, h = 300, ml = 30, mb = 20, mt = 8;
  const hs = R.map((b) => b.height_m); const lo = Math.floor(Math.min(...hs) * 2 - 0.4) / 2, hi = Math.ceil(Math.max(...hs) * 2 + 0.4) / 2;
  const X = (a) => ml + (a / 360) * (w - ml - 10), Y = (v) => h - mb - ((v - lo) / (hi - lo)) * (h - mb - mt);
  let s = "";
  for (let v = lo; v <= hi + 1e-6; v += 0.5) s += `<path d="M${ml} ${Y(v)}H${w - 10}" stroke="#3a3e44"/><text x="2" y="${Y(v) + 3}">${num(v, 1)}</text>`;
  for (const a of [0, 90, 180, 270, 360]) s += `<text x="${X(a)}" y="${h - 6}" text-anchor="middle">${a}°</text>`;
  for (const b of R) { const on = b.id === S.sel; s += `<g class="pt" data-b="${b.id}"><circle cx="${X(b.angle)}" cy="${Y(b.height_m)}" r="${on ? 7 : 5}" fill="${on ? "#ff9f3a" : COL[b.status]}"/><text x="${X(b.angle) + (b.angle > 300 ? -9 : 9)}" y="${Y(b.height_m) + 3}" text-anchor="${b.angle > 300 ? "end" : "start"}">${b.id}</text></g>`; }
  return `<div class="sec">Thân trải phẳng: độ cao (m) theo góc quanh thân</div><svg class="chart" viewBox="0 0 ${w} ${h}">${s}</svg>
    <div class="note">Góc là tương đối (không phải hướng la bàn) và có thể lệch vài chục độ; độ cao ổn định hơn nhiều.</div>`;
}

function renderRight() {
  const D = S.D; const box = $("#right");
  if (!D) { box.innerHTML = ""; return; }
  if (S.mode === "review") {
    $("#rTitle").textContent = S.ap ? `Đề xuất ${S.ap}` : "Duyệt đề xuất";
    box.innerHTML = propPanel();
    return;
  }
  if (S.mode === "trunk") {
    $("#rTitle").textContent = "Mốc trục thân";
    box.innerHTML = `<div class="note">Bấm <b>mép trái</b> rồi <b>mép phải</b> của thân trên cùng một hàng. Cần ít nhất ${D.min_marks} chỗ, ở nhiều khung và nhiều độ cao (gốc, giữa, cao), vài phía khác nhau.</div>
      ${D.axis?.source === "auto" ? `<div class="note warn">Trục đang dùng do máy dựng. Đủ ${D.min_marks} mốc tay thì trục của bạn thay thế (khi đó nên bấm “Tìm lại”).</div>` : ""}
      ${D.axis ? `<div class="pr"><span>Độ khớp</span><span>${num(D.axis.residual_cm, 1)} cm<span class="sub">lệch trung vị; dưới ~3 cm là tốt${D.axis.rejected.length ? ` · bỏ ${D.axis.rejected.length} mốc lệch` : ""}</span></span></div>` : ""}
      <table class="tbl"><tr><th>#</th><th>khung</th><th>hàng</th><th>rộng px</th><th></th></tr>
      ${D.trunk.map(([f, v, ul, ur], i) => `<tr class="clk" data-goto="${f}"><td>${i + 1}${D.axis?.rejected.includes(i) ? " ⚠" : ""}</td><td>${f}</td><td>${v}</td><td>${ur - ul}</td><td><button class="ib" data-tdel="${i}" title="Xoá mốc">✕</button></td></tr>`).join("") || `<tr><td colspan="5" class="dim">Chưa có mốc.</td></tr>`}</table>`;
    return;
  }
  const b = sel(); $("#rTitle").textContent = b ? `Cành ${b.id}` : "Cành đang chọn";
  box.innerHTML = (b ? `
    <div class="pr"><span>Mức chắc</span><span><select id="status">
      <option value="auto" ${b.status_set === "auto" ? "selected" : ""}>tự động (${VI[b.auto_status]})</option>
      ${Object.entries(VI).map(([k, v]) => `<option value="${k}" ${b.status_set === k ? "selected" : ""}>${v}</option>`).join("")}</select></span></div>
    <div class="pr"><span>Cao chỗ mọc</span><span>${num(b.height_m)}<span class="u">m</span><span class="sub">${b.machine_pos ? "máy suy ra, chưa có lần đánh dấu" : `các lần đánh dấu lệch ±${b.spread_h_cm} cm`}</span></span></div>
    <div class="pr"><span>Góc quanh thân</span><span>${b.angle}°<span class="sub">${b.machine_pos ? "máy suy ra" : `lệch ±${b.spread_angle_deg}° · góc nhìn các khung trải ${b.view_spread_deg}°`}</span></span></div>
    ${b.source ? `<div class="note">Nhận từ đề xuất ${b.source} của máy${b.obs.length ? "; các điểm đánh dấu ban đầu do máy đặt, xoá điểm nào sai" : ""}.</div>` : ""}
    ${b.machine_pos ? `<div class="note warn">Chưa có khung nào thấy gốc: vị trí là do máy suy ra từ phần cành ló sau thân.</div>` : ""}
    <div class="sec">Đã đánh dấu ở ${b.obs.length} khung</div>
    <div class="obs">${b.obs.slice().sort((p, q) => p.frame - q.frame).map((o) => `<figure class="${o.frame === S.f ? "on" : ""}" data-goto="${o.frame}">
      <svg viewBox="${o.u - 150} ${o.v - 150} 300 300"><image href="${img(o.frame)}" width="${W()}" height="${H()}"/><circle cx="${o.u}" cy="${o.v}" r="26" stroke="#ff9f3a" stroke-width="5"/></svg>
      <figcaption>khung ${o.frame}<button class="ib" data-odel="${o.i}" title="Xoá lần đánh dấu này">✕</button></figcaption></figure>`).join("")}</div>
    <div class="note">Sang khung khác, nơi cành này hiện rõ, rồi bấm vào chỗ nó mọc ra và chọn “Thêm vào ${b.id}”. Nhìn được từ hai phía khác nhau (từ 30°) thì tự thành “chắc chắn”.</div>
    <div class="sec">Hiệu chỉnh thước bằng số đo thật</div>
    <div class="inline"><span class="dim">Cành này cao</span><input id="real" type="number" step="0.01" min="0.05" max="30" placeholder="m"><button class="tb-btn sm" id="cal" ${D.meta.ground_h == null ? "disabled title='Đặt mặt đất trước'" : ""}>Áp dụng</button></div>
    <div class="btnrow"><button class="tb-btn sm" id="bdel">Xoá cành ${b.id}</button></div>`
    : `<div class="note">Bấm vào một nhãn cành (trên ảnh, trong bảng hoặc biểu đồ) để xem các khung đã đánh dấu. Bấm vào chỗ chưa có nhãn để ghi cành mới.</div>`) + chart();
}

function renderBanner() {
  const D = S.D; const b = $("#banner"); let t = "";
  if (D) {
    if (!D.axis) t = `<b>Bước 1 — đánh dấu trục thân (${D.trunk.length}/${D.min_marks}).</b> ${S.left ? "Giờ bấm mép PHẢI trên đường kẻ." : "Bấm mép TRÁI của thân, rồi mép PHẢI. Làm ở nhiều khung và độ cao khác nhau. Hoặc bấm “Tìm cành tự động” ở cột trái để máy tự dựng trục."}`;
    else if (S.mode === "trunk") t = S.left ? "Bấm mép PHẢI trên đường kẻ." : "Thêm mốc: bấm mép trái rồi mép phải. Xong thì chuyển sang “Đánh dấu cành”.";
    else if (S.mode === "ground") t = "Bấm vào gốc thân đúng chỗ chạm mặt đất.";
  }
  b.hidden = !t; b.innerHTML = t;
  $("#hint").textContent = "Cuộn: phóng to · kéo: dời · ← → đổi khung (Shift: 10) · vòng liền: cành mọc phía đang nhìn; vòng đứt: phía khuất · vị trí vòng chiếu có thể lệch vài chục pixel";
}

/* ---------------------------------------------------------------- thao tác */
function setFrame(f) { if (!S.D) return; S.f = Math.max(1, Math.min(S.D.n_frames, Math.round(f))); closePop(); if (S.left && S.left.f !== S.f) S.left = null; if (S.mode === "review" && S.follow) zoomProp(); renderStage(); renderStrip(); renderBanner(); if (S.mode !== "trunk") $$(".obs figure").forEach((x) => x.classList.toggle("on", +x.dataset.goto === S.f)); }
function select(id, jump = false) {
  S.sel = id; closePop();
  const b = sel();
  if (b && jump && b.obs.length && !b.obs.some((o) => o.frame === S.f)) S.f = b.obs.reduce((a, o) => (Math.abs(o.frame - S.f) < Math.abs(a - S.f) ? o.frame : a), b.obs[0].frame);
  if (S.mode !== "mark") setMode("mark"); else render();
}
function setMode(m) {
  if (m === "review" && S.D && !S.D.auto) return say("chưa có đề xuất: bấm “Tìm cành tự động” ở cột trái", true);
  const was = S.mode; S.mode = m; S.left = null; closePop();
  $$("#modeSeg button").forEach((b) => b.classList.toggle("on", b.dataset.mode === m));
  $("#autoChk").hidden = m !== "review";
  if (was === "review" && m !== "review") { S.follow = false; if (S.D) S.vb = null; }
  if (!S.D) return;
  if (m === "review") { const L = S.D.auto.proposals; const q = prop() || L.find((x) => x.state === "new") || L[0]; if (q) return selectProp(q.pid); }
  render();
}
function closePop() { $("#pop").hidden = true; }

function imagePoint(e) {
  const s = $("#stage"); const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(s.getScreenCTM().inverse());
  return [p.x, p.y];
}
async function clickImage(e) {
  const [u, v] = imagePoint(e);
  if (u < 0 || v < 0 || u > W() || v > H()) return;
  if (S.mode === "trunk") {
    if (!S.left) { S.left = { f: S.f, u, v }; renderStage(); renderBanner(); return; }
    const l = S.left; S.left = null;
    await op({ op: "trunk_add", frame: S.f, v: l.v, ul: l.u, ur: u }, "đã thêm mốc thân");
    renderStage(); renderBanner(); return;
  }
  if (S.mode === "ground") { if (await op({ op: "ground", frame: S.f, u, v }, "đã đặt mặt đất")) setMode("mark"); return; }
  const k = unit();
  if (S.mode === "review") {
    const p = [...S.pmarks].reverse().find((m) => Math.hypot(m.x - u, m.y - v) < 12 * k || (u >= m.box[0] && u <= m.box[0] + m.box[2] && v >= m.box[1] && v <= m.box[1] + m.box[3]));
    if (p) return selectProp(p.pid);
    const bm = S.marks.find((m) => Math.hypot(m.x - u, m.y - v) < 11 * k);
    if (bm) return select(bm.id);
    return say("muốn tự đánh dấu thêm thì chuyển sang “Đánh dấu cành” (Q)");
  }
  const hit = S.marks.find((m) => Math.hypot(m.x - u, m.y - v) < 11 * k || (u >= m.box[0] && u <= m.box[0] + m.box[2] && v >= m.box[1] && v <= m.box[1] + m.box[3]));
  if (hit && hit.id !== S.sel) return select(hit.id);
  if (!S.D.axis) return say("chưa có trục thân", true);
  const loc = await op({ op: "locate", frame: S.f, u, v });
  if (loc) showPop(e, u, v, loc);
}
function showPop(e, u, v, loc) {
  const p = $("#pop"); const cur = sel();
  const cands = loc.candidates.filter((c) => c.id !== cur?.id);
  const off = cur ? Math.round(Math.abs(loc.height_m - cur.height_m) * 100) : 0, far = off > 10; // cùng một cành thì độ cao phải gần nhau
  p.innerHTML = `<h4>Cao ≈ ${num(loc.height_m)} m · góc ${loc.angle}°</h4>
    ${loc.miss_cm > 4 ? `<div class="note warn">Điểm bấm cách thân ${num(loc.miss_cm, 0)} cm — hãy bấm đúng chỗ cành mọc ra.</div>` : ""}
    ${cur ? `<button class="tb-btn sm ${far ? "" : "primary"}" data-add="${cur.id}">Thêm vào ${cur.id} (đang chọn)${far ? ` · ⚠ lệch cao ${off} cm` : ""}</button>` : ""}
    ${cands.map((c) => `<button class="tb-btn sm" data-add="${c.id}">Là cành ${c.id} · lệch cao ${Math.abs(c.dh_cm)} cm, góc ${Math.abs(c.dangle)}°${c.has_frame ? " (thay điểm ở khung này)" : ""}</button>`).join("")}
    <button class="tb-btn sm ${(cur && !far) || cands.length ? "" : "primary"}" data-add="">＋ Cành mới</button>
    <button class="tb-btn sm" data-add="x">Huỷ</button>
    ${cands.length ? `<div class="note">Có cành đã ghi ở gần độ cao này. Kiểm tra trước khi tạo cành mới để khỏi đếm hai lần.</div>` : ""}`;
  p.hidden = false;
  const r = $("#viewer").getBoundingClientRect();
  p.style.left = Math.max(4, Math.min(r.width - 258, e.clientX - r.left + 16)) + "px";
  p.style.top = Math.max(4, Math.min(r.height - p.offsetHeight - 4, e.clientY - r.top - 20)) + "px";
  const svg = $("#stage"); svg.querySelector(".probe")?.remove();
  el("circle", { class: "probe", cx: u, cy: v, r: 6 * unit(), stroke: "#fff", "stroke-width": 2 * unit() }, svg);
  p.onclick = (ev) => {
    const b = ev.target.closest("[data-add]"); if (!b) return;
    const id = b.dataset.add; closePop();
    if (id === "x") return renderStage();
    op({ op: "add_obs", id: id || null, frame: S.f, u, v }, id ? `đã thêm vào ${id}` : "đã tạo cành mới");
  };
}

{ // phóng to, dời, bấm
  const s = $("#stage"); let down = null;
  s.addEventListener("wheel", (e) => {
    if (!S.D) return; e.preventDefault(); closePop(); S.follow = false;
    const [u, v] = imagePoint(e); const v0 = S.vb;
    const w = Math.max(W() / 8, Math.min(W(), v0.w * Math.exp(e.deltaY * 0.0015))); const k = w / v0.w;
    S.vb = w >= W() ? { x: 0, y: 0, w: W(), h: H() } : { x: u - (u - v0.x) * k, y: v - (v - v0.y) * k, w, h: v0.h * k };
    renderStage();
  }, { passive: false });
  s.addEventListener("pointerdown", (e) => { if (!S.D || e.button !== 0) return; down = { x: e.clientX, y: e.clientY, vb: { ...S.vb }, k: unit(), moved: false }; s.setPointerCapture(e.pointerId); });
  s.addEventListener("pointermove", (e) => {
    if (!down) return;
    const dx = e.clientX - down.x, dy = e.clientY - down.y;
    if (!down.moved && Math.hypot(dx, dy) < 5) return;
    down.moved = true; s.classList.add("pan"); closePop(); S.follow = false;
    S.vb = { ...down.vb, x: down.vb.x - dx * down.k, y: down.vb.y - dy * down.k }; applyVB();
  });
  s.addEventListener("pointerup", (e) => { const d = down; down = null; s.classList.remove("pan"); if (!d) return; if (d.moved) renderStage(); else clickImage(e); });
}
$("#modeSeg").onclick = (e) => { const b = e.target.closest("button"); if (b) setMode(b.dataset.mode); };
$("#showBack").onchange = () => renderStage();
$("#showAuto").onchange = () => { renderStage(); if (S.mode === "review") renderRight(); };
$("#fitBtn").onclick = () => { S.follow = false; if (S.D) fit(); };
$("#prev").onclick = () => setFrame(S.f - 1);
$("#next").onclick = () => setFrame(S.f + 1);
$("#fr").oninput = (e) => setFrame(+e.target.value);
$("#strip").onclick = (e) => { const b = e.target.closest("button"); if (b) setFrame(+b.dataset.f); };
$("#setSel").onchange = (e) => { S.sel = null; loadSet(e.target.value).catch((x) => say(x.message, true)); };
$("#left").addEventListener("click", (e) => {
  const tr = e.target.closest("tr[data-b]"); if (tr) return select(tr.dataset.b, true);
  const tp = e.target.closest("tr[data-p]"); if (tp) return selectProp(tp.dataset.p);
  if (e.target.id === "autoRun") return runAuto();
  if (e.target.id === "autoReview") return setMode("review");
  if (e.target.id === "undo") return op({ op: "undo" }, "đã hoàn tác");
  if (e.target.id === "uncal") return op({ op: "calibrate", height_m: null }, "đã bỏ hiệu chỉnh");
});
$("#left").addEventListener("change", (e) => {
  if (e.target.id === "field") op({ op: "meta", field_count: e.target.value });
  if (e.target.id === "note") op({ op: "meta", note: e.target.value });
});
$("#right").addEventListener("click", (e) => {
  const od = e.target.closest("[data-odel]"); if (od) { e.stopPropagation(); return op({ op: "del_obs", id: S.sel, i: +od.dataset.odel }, "đã xoá lần đánh dấu"); }
  const td = e.target.closest("[data-tdel]"); if (td) return op({ op: "trunk_del", i: +td.dataset.tdel }, "đã xoá mốc");
  const go = e.target.closest("[data-goto]"); if (go) return setFrame(+go.dataset.goto);
  const ac = e.target.closest("[data-act]");
  if (ac) {
    const k = ac.dataset.act;
    if (k === "prev" || k === "next") return stepProp(k === "next" ? 1 : -1);
    if (k === "show") return select(ac.dataset.into, true);
    return decide(k === "merge" ? "accept" : k, ac.dataset.into);
  }
  const pt = e.target.closest("g[data-b]"); if (pt) return select(pt.dataset.b, true);
  if (e.target.id === "bdel") return op({ op: "del_branch", id: S.sel }, `đã xoá ${S.sel} (bấm Hoàn tác để lấy lại)`);
  if (e.target.id === "cal") { const v = $("#real").value; if (v) return op({ op: "calibrate", id: S.sel, height_m: +v }, "đã hiệu chỉnh thước"); }
});
$("#right").addEventListener("change", (e) => {
  if (e.target.id === "status") op({ op: "status", id: S.sel, status: e.target.value });
  if (e.target.id === "mergeInto" && e.target.value) decide("accept", e.target.value);
});
addEventListener("keydown", (e) => {
  if (e.target.matches("input[type=number],input:not([type]),textarea,select")) return;
  if (e.key === "Escape") { if (!$("#newModal").hidden) return ($("#newModal").hidden = true); if (!$("#pop").hidden) { closePop(); return renderStage(); } if (S.left) { S.left = null; return renderStage(), renderBanner(); } S.sel = null; return render(); }
  if (!S.D) return;
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") { e.preventDefault(); return op({ op: "undo" }, "đã hoàn tác"); }
  if (e.ctrlKey || e.metaKey) return;
  if (S.mode === "review") {
    const k = e.key.toLowerCase(), q = prop();
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); return stepProp(e.key === "ArrowDown" ? 1 : -1); }
    if (e.key === "Enter") { if (e.target.matches("button,a")) return; return primaryDecision(); }
    if (k === "n" && q?.state === "new") return decide("accept");
    if (k === "x" && q?.state === "new") return decide("reject");
    if (k === "h") { $("#showAuto").checked = !$("#showAuto").checked; return $("#showAuto").onchange(); }
  }
  if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); setFrame(S.f + (e.key === "ArrowRight" ? 1 : -1) * (e.shiftKey ? 10 : 1)); }
  else if (e.key.toLowerCase() === "f") fit();
  else if (e.key.toLowerCase() === "q") setMode("mark");
  else if (e.key.toLowerCase() === "t") setMode("trunk");
  else if (e.key.toLowerCase() === "g") setMode("ground");
  else if (e.key.toLowerCase() === "a") setMode("review");
});
new ResizeObserver(() => { if (S.D) renderStage(); }).observe($("#viewer"));

/* ---------------------------------------------------------------- bộ đếm mới + hàng đợi */
const STATE_VI = { uploading: "đang tải lên", queued: "chờ xử lý", running: "đang xử lý", done: "xong", error: "lỗi" };
let poll = null, seenDone = null;
$("#newBtn").onclick = async () => {
  $("#newModal").hidden = false; $("#upMsg").textContent = "";
  const [vids, trees] = await Promise.all([api("/api/branches/videos"), api("/api/trees")]);
  $("#vidSel").innerHTML = `<option value="">— chọn —</option>` + vids.map((v) => `<option value="${esc(v.path)}">${esc(v.folder)} · ${esc(v.name)} (${v.mb} MB)</option>`).join("");
  $("#treeLink").innerHTML = `<option value="">— không —</option>` + trees.map((t) => `<option value="${esc(t.id)}">${esc(t.name)}</option>`).join("");
  pollJobs(); clearInterval(poll); poll = setInterval(() => { if ($("#newModal").hidden) clearInterval(poll); else pollJobs(); }, 3000);
};
$$("[data-close]").forEach((b) => (b.onclick = () => (b.closest(".modal").hidden = true)));
$("#go").onclick = async () => {
  const f = $("#file").files[0], v = $("#vidSel").value, name = $("#newName").value, tree = $("#treeLink").value;
  const done = () => { $("#upMsg").textContent = "Đã xếp hàng."; $("#upBar").style.width = "0"; $("#file").value = ""; $("#vidSel").value = ""; $("#go").disabled = false; pollJobs(); };
  const fail = (m) => { $("#upMsg").textContent = "Lỗi: " + m; $("#go").disabled = false; };
  if (!f && !v) return fail("chọn một video có sẵn hoặc một tệp mới");
  $("#go").disabled = true;
  if (!f) return api("/api/branches/new", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ video: v, name, tree_id: tree }) }).then(done).catch((e) => fail(e.message));
  const x = new XMLHttpRequest(); x.open("POST", "/api/branch-upload");
  x.setRequestHeader("X-Filename", encodeURIComponent(f.name)); x.setRequestHeader("X-Tree-Name", encodeURIComponent(name)); x.setRequestHeader("X-Tree-Id", encodeURIComponent(tree));
  x.upload.onprogress = (e) => { $("#upBar").style.width = ((e.loaded / e.total) * 100).toFixed(1) + "%"; };
  x.onload = () => { if (x.status === 200) done(); else fail(JSON.parse(x.responseText || "{}").error || x.status); };
  x.onerror = () => fail("mạng"); x.send(f);
};
async function pollJobs() {
  const jobs = (await api("/api/jobs").catch(() => [])).filter((j) => j.kind === "branches" || j.kind === "branches_auto");
  $("#jobs").innerHTML = jobs.map((j) => `<div class="job"><div class="h"><b>${esc(j.name)}</b><span class="badge">${STATE_VI[j.state] || j.state}</span><span class="spacer"></span>
    ${j.state === "error" ? `<button class="tb-btn sm" data-retry="${j.id}">Chạy lại</button>` : ""}${j.state === "done" ? `<button class="tb-btn sm" data-open="${j.set_id}">Mở</button>` : ""}</div>
    <div class="steps">${j.steps.map((s) => `<div class="step ${s.state}">${esc(s.label)}${s.seconds ? ` · ${num(s.seconds / 60, 1)}′` : ""}</div>`).join("")}</div>
    ${j.waiting ? `<div class="note">Đang chờ: ${esc(j.waiting)}</div>` : ""}${j.error ? `<div class="note" style="color:var(--bad)">${esc(j.error)}</div>` : ""}</div>`).join("");
  const done = jobs.filter((j) => j.state === "done").length;
  if (seenDone != null && done > seenDone) loadSets();
  seenDone = done;
}
$("#jobs").onclick = (e) => {
  const r = e.target.closest("[data-retry]"); if (r) return api(`/api/jobs/${r.dataset.retry}/retry`, { method: "POST" }).then(pollJobs);
  const o = e.target.closest("[data-open]"); if (o) { $("#newModal").hidden = true; S.sel = null; loadSets(o.dataset.open); }
};

loadSets().catch((e) => say(e.message, true));
