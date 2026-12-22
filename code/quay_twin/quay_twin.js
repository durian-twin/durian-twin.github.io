// Quay video kết quả trên Durian Twin: chèn chú thích chữ và tự bấm từng quả. Dán vào console của trang Twin (hoặc preview_evaluate).
// Cách dùng: mở https://<link Twin>/#demo_that_co_qua_v21 → bắt đầu quay màn hình → dán file này → chạy:  await __chay_cay_co_qua(); rồi dừng quay.
window.__sleep = (ms) => new Promise((r) => setTimeout(r, ms));
window.__cap = (t) => { let d = document.getElementById('__cap'); if (!d) { d = document.createElement('div'); d.id = '__cap';
  d.style.cssText = 'position:fixed;left:50%;bottom:46px;transform:translateX(-50%);max-width:74%;z-index:99999;background:rgba(10,20,14,.9);color:#fff;font:600 19px/1.35 "Be Vietnam Pro",system-ui,sans-serif;padding:11px 22px;border-radius:10px;border:1px solid #E3B93C;text-align:center;pointer-events:none';
  document.body.appendChild(d); } d.textContent = t; d.style.display = t ? 'block' : 'none'; };
window.__stat = () => { const t = document.querySelector('#pBody')?.innerText || ''; const g = (re) => (t.match(re) || [])[1];
  return { d: g(/Đường kính\s*([\d,]+)\s*cm/), h: g(/Cao so mặt đất\s*([\d,]+)\s*m/), n: g(/Số góc nhìn\s*(\d+)/) }; };
window.__loaded = async (id) => { for (let i = 0; i < 120; i++) { if (document.getElementById('treeSel')?.value === id && !/Đang tải/.test(document.body.innerText)) return true; await __sleep(500); } return false; };

// Video 1: cây thật có quả (video 21)
window.__chay_cay_co_qua = async () => {
  const rows = () => [...document.querySelectorAll('#outliner [data-fruit]')];
  __cap('Cây THẬT có quả, video 21: máy đếm 8 quả (chủ vườn đếm tay 7–8)'); await __sleep(4500);
  __cap('Bấm một quả: khung nhìn tự bay tới quả đó (quả được tô cam mờ)'); await __sleep(3500);
  for (const r of rows()) { const i = r.dataset.fruit; document.querySelector('#outliner [data-fruit="' + i + '"]').click(); await __sleep(1500); const s = __stat();
    __cap(`Quả ${i}: ⌀ ${s.d || '?'} cm · cao ${s.h || '?'} m · thấy từ ${s.n || '?'} góc nhìn`); await __sleep(3200); }
  __cap('Khung Mặt nạ: quả vẽ bằng mẫu quả sầu riêng, co theo dài × rộng đo được (không phải hình riêng từng quả)'); await __sleep(5000);
  const sel = document.getElementById('variantSel'); sel.value = 'hybrid099'; sel.dispatchEvent(new Event('change', { bubbles: true }));
  __cap('Bản lai 099: quả do AI sinh, đặt đúng vị trí quả đã đếm (không phải đo)'); await __sleep(8000);
  sel.value = 'gs_v21c'; sel.dispatchEvent(new Event('change', { bubbles: true })); await __sleep(3000);
  __cap('Bản xem mẫu: số quả là số máy đếm'); await __sleep(3500); __cap('');
};
// Video 2: cây giả lập ít quả (mở #demo_gia_it_qua_cay3)
window.__chay_cay_gia_lap = async () => {
  const rows = () => [...document.querySelectorAll('#outliner [data-fruit]')];
  __cap('Cây GIẢ LẬP ít quả: đáp án 8 quả · máy đếm 11 (8 trúng · 3 thừa)'); await __sleep(4500);
  __cap('Bấm một quả: khung nhìn tự bay tới quả đó (quả được tô cam mờ)'); await __sleep(3000);
  for (const r of rows().slice(0, 8)) { const i = r.dataset.fruit; document.querySelector('#outliner [data-fruit="' + i + '"]').click(); await __sleep(1500); const s = __stat();
    __cap(`Quả ${i}: ⌀ ${s.d || '?'} cm · cao ${s.h || '?'} m · thấy từ ${s.n || '?'} góc nhìn`); await __sleep(3000); }
  __cap('Khung Mặt nạ: thân/cành + quả vẽ bằng mẫu quả sầu riêng. Trúng = quả máy đếm nằm trong 30 cm quả thật'); await __sleep(5000);
  __cap('Bản xem mẫu: số quả là số máy đếm; đáp án lấy từ cây gốc'); await __sleep(3500); __cap('');
};
// Video 3: các cây không quả (mở #demo_that_khong_qua_cay3)
window.__chay_cay_khong_qua = async () => {
  const ids = ['demo_that_khong_qua_cay3', 'demo_that_khong_qua_cay1', 'demo_gia_ra_hoa_cay1']; const sel = document.getElementById('treeSel');
  for (let k = 0; k < ids.length; k++) {
    if (k > 0) { sel.value = ids[k]; sel.dispatchEvent(new Event('change', { bubbles: true })); __cap('Đang mở cây tiếp theo…'); await __sleep(1500); await __loaded(ids[k]); await __sleep(2500); }
    const o = sel.selectedOptions[0].text.replace(/\s*·\s*0 quả$/, ''); const real = /THẬT/.test(o);
    __cap(`${o} → máy đếm 0 quả` + (real ? ' (lúc quay chưa có trái, 0 là đúng)' : '')); await __sleep(2500);
    document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'f', bubbles: true })); await __sleep(7000);
  }
  __cap('Giai đoạn không quả là phép thử: máy không được bịa ra quả'); await __sleep(4000); __cap('');
};
