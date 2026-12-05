/* =============================================================================
 * ADMIN — Từ vựng qua "AI pending"
 * Admin dán từ → Claude phân loại & soạn nghĩa → hàng chờ duyệt (sửa được) → Duyệt → vào Kho từ vựng.
 * Dùng lại các hàm toàn cục trong index.html: state, api, esc, toast, spinnerHTML.
 * ===========================================================================*/
(function () {
  "use strict";

  const A = { topics: null, pending: [], custom: [], loading: false, drafting: false, approving: false,
              text: "", exam: "AUTO", topic: "", selected: {}, filter: "", durable: false, loaded: false };
  let root = null;

  const card = "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl";
  const inputCls = "w-full px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-sm";
  const spin = (l) => typeof spinnerHTML === "function" ? spinnerHTML(l) : `<p class="text-xs text-slate-500">⏳ ${esc(l)}</p>`;
  const topicById = (id) => (A.topics || []).find(t => t.id === id);

  async function loadAll() {
    A.loading = true; draw();
    try {
      const [t, p, c] = await Promise.all([api("/api/admin/vocab/topics"), api("/api/admin/vocab/pending"), api("/api/admin/vocab/custom")]);
      A.topics = t.topics; A.durable = t.durable_save; A.pending = p.pending; A.custom = c.words; A.loaded = true;
    } catch (e) { toast(e.message, "error"); }
    A.loading = false; draw();
  }

  window.renderAdminVocab = function (container) {
    root = container;
    if (!A.loaded && !A.loading) { loadAll(); return; }
    draw();
  };

  // ------------------------------------------------------------------ view
  function topicOptions(exam, selected) {
    return (A.topics || []).filter(t => exam === "AUTO" || !exam || t.exam === exam)
      .map(t => `<option value="${esc(t.id)}" ${t.id === selected ? "selected" : ""}>${esc(t.icon || "")} ${esc(t.exam)} · ${esc(t.name_vi)} (${t.count})</option>`).join("");
  }

  function inputPanel() {
    const n = A.text.split(/\n/).filter(l => l.trim()).length;
    return `<div class="${card} p-5 space-y-3">
      <div><div class="font-bold">🤖 Thêm từ vựng bằng AI</div>
        <p class="text-xs text-slate-500 mt-0.5">Mỗi dòng một từ hoặc cụm từ (tối đa 30). Claude sẽ phân loại SAT/IELTS, chọn chủ đề và soạn nghĩa tiếng Việt, định nghĩa, ví dụ, từ đồng nghĩa, trái nghĩa, collocation. Bạn kiểm tra rồi mới duyệt.</p></div>
      <textarea id="avText" rows="5" placeholder="resilient&#10;exacerbate&#10;pose a threat to&#10;gig economy" class="${inputCls} font-mono">${esc(A.text)}</textarea>
      <div class="flex flex-wrap items-end gap-3">
        <label class="text-xs font-semibold">Kỳ thi
          <select id="avExam" class="block mt-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm">
            ${[["AUTO", "Để AI tự phân loại"], ["SAT", "SAT"], ["IELTS", "IELTS"]].map(([v, l]) => `<option value="${v}" ${A.exam === v ? "selected" : ""}>${l}</option>`).join("")}
          </select></label>
        <label class="text-xs font-semibold">Chủ đề
          <select id="avTopic" class="block mt-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm max-w-xs">
            <option value="">Để AI tự chọn (có thể đề xuất chủ đề mới)</option>${topicOptions(A.exam, A.topic)}
          </select></label>
        ${A.drafting ? spin("Claude đang soạn nghĩa…") : `<button data-av="draft" class="px-4 py-2 rounded-xl bg-violet-600 hover:bg-violet-700 text-white text-sm font-semibold">🤖 AI soạn ${n ? n + " từ" : ""}</button>`}
      </div>
      ${A.durable ? "" : `<p class="text-xs text-amber-700 dark:text-amber-400">⚠️ Chưa cấu hình GITHUB_TOKEN: từ đã duyệt chỉ lưu tạm và sẽ mất khi server khởi động lại.</p>`}
    </div>`;
  }

  function chips(label, arr) {
    return `<label class="block text-[11px] font-semibold text-slate-500">${label}
      <input data-f="${label === "Đồng nghĩa" ? "synonyms" : label === "Trái nghĩa" ? "antonyms" : label === "Collocations" ? "collocations" : "word_family"}" value="${esc((arr || []).join(", "))}" class="${inputCls} mt-0.5" placeholder="cách nhau bởi dấu phẩy"></label>`;
  }

  function pendingCard(p) {
    const tp = topicById(p.topic_id);
    const warn = [];
    if (p.issue) warn.push(`⚠️ ${esc(p.issue)}`);
    if ((p.duplicate_in || []).length) warn.push(`🔁 Đã có trong kho: ${p.duplicate_in.map(id => esc((topicById(id) || {}).name_vi || id)).join(", ")}`);
    const changedWord = p.input && p.word && p.input.toLowerCase() !== p.word.toLowerCase() ? `<span class="text-[11px] text-amber-600">(bạn nhập: “${esc(p.input)}”)</span>` : "";
    return `<div class="${card} p-4 space-y-2.5" data-pid="${p.pid}">
      <div class="flex flex-wrap items-center gap-2">
        <input type="checkbox" data-sel="${p.pid}" ${A.selected[p.pid] ? "checked" : ""} class="accent-indigo-600 w-4 h-4">
        <input data-f="word" value="${esc(p.word)}" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent font-bold text-base w-48">
        ${changedWord}
        <input data-f="pos" value="${esc(p.pos)}" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-xs italic w-20" placeholder="loại từ">
        <input data-f="level" value="${esc(p.level || "")}" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-xs w-14" placeholder="CEFR">
        <select data-f="topic_id" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs max-w-[240px]">
          ${p.new_topic && !p.topic_id ? `<option value="" selected>➕ Chủ đề mới: ${esc(p.new_topic.icon || "")} ${esc(p.new_topic.name_vi || p.new_topic.name_en)} (${esc(p.exam)})</option>` : ""}
          ${topicOptions("AUTO", p.topic_id)}
        </select>
        <span class="ml-auto flex gap-1.5">
          <button data-av="approve1" data-id="${p.pid}" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold">✓ Duyệt</button>
          <button data-av="reject" data-id="${p.pid}" class="px-3 py-1.5 rounded-lg bg-rose-50 dark:bg-rose-950 text-rose-600 text-xs font-semibold">✗ Bỏ</button>
        </span>
      </div>
      ${warn.length ? `<div class="text-xs text-amber-700 dark:text-amber-400 space-y-0.5">${warn.map(w => `<div>${w}</div>`).join("")}</div>` : ""}
      <div class="grid sm:grid-cols-2 gap-2">
        <label class="block text-[11px] font-semibold text-slate-500">Nghĩa tiếng Việt<input data-f="meaning_vi" value="${esc(p.meaning_vi)}" class="${inputCls} mt-0.5"></label>
        <label class="block text-[11px] font-semibold text-slate-500">Definition (EN)<input data-f="definition_en" value="${esc(p.definition_en)}" class="${inputCls} mt-0.5"></label>
        <label class="block text-[11px] font-semibold text-slate-500 sm:col-span-2">Ví dụ<input data-f="example" value="${esc(p.example)}" class="${inputCls} mt-0.5"></label>
        ${chips("Đồng nghĩa", p.synonyms)}${chips("Trái nghĩa", p.antonyms)}${chips("Collocations", p.collocations)}${chips("Họ từ", p.word_family)}
        <label class="block text-[11px] font-semibold text-slate-500 sm:col-span-2">Ghi chú / lỗi hay gặp<input data-f="note_vi" value="${esc(p.note_vi || "")}" class="${inputCls} mt-0.5"></label>
      </div>
      ${tp ? "" : !p.new_topic ? `<p class="text-xs text-rose-600">Chưa có chủ đề — hãy chọn một chủ đề.</p>` : ""}
    </div>`;
  }

  function pendingPanel() {
    if (!A.pending.length) return `<p class="text-sm text-slate-500">Hàng chờ trống. Nhập từ ở trên để AI soạn.</p>`;
    const sel = Object.keys(A.selected).filter(k => A.selected[k]).length;
    return `<div class="flex flex-wrap items-center gap-3">
        <label class="text-xs flex items-center gap-1.5"><input type="checkbox" data-av="selall" ${sel === A.pending.length ? "checked" : ""} class="accent-indigo-600"> Chọn tất cả</label>
        ${A.approving ? spin("Đang duyệt…") : `<button data-av="approveSel" ${sel ? "" : "disabled"} class="px-4 py-2 rounded-xl bg-emerald-600 disabled:opacity-40 text-white text-xs font-semibold">✓ Duyệt ${sel} mục đã chọn</button>`}
        <span class="text-xs text-slate-500">Sửa trực tiếp trong ô — thay đổi được lưu khi bạn rời khỏi ô.</span>
      </div>
      <div class="space-y-3">${A.pending.map(pendingCard).join("")}</div>`;
  }

  function customPanel() {
    const q = A.filter.trim().toLowerCase();
    const list = A.custom.filter(w => !q || w.word.toLowerCase().includes(q) || (w.meaning_vi || "").toLowerCase().includes(q));
    return `<div class="${card} overflow-x-auto">
      <div class="p-3 flex flex-wrap items-center gap-3 border-b border-slate-200 dark:border-slate-800">
        <b class="text-sm">Từ đã thêm (${A.custom.length})</b>
        <input id="avFilter" value="${esc(A.filter)}" placeholder="Lọc…" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-xs w-48"></div>
      <table class="w-full text-sm text-left"><thead class="bg-slate-50 dark:bg-slate-800 text-xs"><tr><th class="p-2.5">Từ</th><th class="p-2.5">Nghĩa</th><th class="p-2.5">Chủ đề</th><th class="p-2.5"></th></tr></thead>
      <tbody class="divide-y divide-slate-200 dark:divide-slate-800">${list.map(w => `<tr>
        <td class="p-2.5"><b>${esc(w.word)}</b> <i class="text-xs text-slate-500">${esc(w.pos)}</i></td>
        <td class="p-2.5 text-xs">${esc(w.meaning_vi)}</td>
        <td class="p-2.5 text-xs">${esc(w.exam)} · ${esc(w.topic_name)}</td>
        <td class="p-2.5 text-right"><button data-av="delcustom" data-id="${esc(w.id)}" class="text-xs text-rose-600">Xoá</button></td></tr>`).join("") || `<tr><td colspan="4" class="p-4 text-center text-xs text-slate-500">Chưa có từ nào.</td></tr>`}</tbody></table></div>`;
  }

  function draw() {
    if (!root || !document.body.contains(root)) return;
    if (A.loading && !A.loaded) { root.innerHTML = spin("Đang tải…"); return; }
    root.innerHTML = `<div class="space-y-5">${inputPanel()}
      <section class="space-y-3"><h3 class="font-bold">⏳ Chờ duyệt (${A.pending.length})</h3>${pendingPanel()}</section>
      <section class="space-y-3">${customPanel()}</section></div>`;
    bind();
  }

  // ------------------------------------------------------------------ events
  function bind() {
    const t = document.getElementById("avText");
    if (t) t.addEventListener("input", () => { A.text = t.value; });
    const ex = document.getElementById("avExam");
    if (ex) ex.addEventListener("change", () => { A.exam = ex.value; A.topic = ""; draw(); });
    const tp = document.getElementById("avTopic");
    if (tp) tp.addEventListener("change", () => { A.topic = tp.value; });
    const f = document.getElementById("avFilter");
    if (f) f.addEventListener("input", () => { A.filter = f.value; draw(); const x = document.getElementById("avFilter"); if (x) { x.focus(); x.setSelectionRange(x.value.length, x.value.length); } });

    root.querySelectorAll("[data-pid] [data-f]").forEach(el => el.addEventListener("change", () => saveField(el)));
    root.querySelectorAll("[data-sel]").forEach(el => el.addEventListener("change", () => { A.selected[el.dataset.sel] = el.checked; draw(); }));
    root.querySelectorAll("[data-av]").forEach(el => el.addEventListener(el.type === "checkbox" ? "change" : "click", () => action(el)));
  }

  async function saveField(el) {
    const pid = Number(el.closest("[data-pid]").dataset.pid);
    const field = el.dataset.f;
    const body = { [field]: el.value };
    if (field === "topic_id" && el.value) {
      const t = topicById(el.value); if (t) body.exam = t.exam;
    }
    try {
      const r = await api(`/api/admin/vocab/pending/${pid}`, { method: "PUT", body: JSON.stringify({ data: body }) });
      const i = A.pending.findIndex(p => p.pid === pid);
      if (i >= 0) A.pending[i] = Object.assign({}, A.pending[i], r.item);
      if (field === "topic_id") draw();
    } catch (e) { toast(e.message, "error"); }
  }

  async function approve(ids) {
    A.approving = true; draw();
    try {
      const r = await api("/api/admin/vocab/approve", { method: "POST", body: JSON.stringify({ ids }) });
      const extra = r.new_topics && r.new_topics.length ? ` (+${r.new_topics.length} chủ đề mới)` : "";
      if (r.warning) toast(`Đã duyệt ${r.approved} từ${extra}. ${r.warning}`, "error");
      else toast(`Đã duyệt ${r.approved} từ${extra} — đã commit lên GitHub.`, "success");
      ids.forEach(id => delete A.selected[id]);
      state.vocabTopics = null;   // Kho từ vựng tải lại để thấy từ mới
      await loadAll();
    } catch (e) { toast(e.message, "error"); }
    A.approving = false; draw();
  }

  async function action(el) {
    const a = el.dataset.av, id = el.dataset.id;
    if (a === "draft") {
      if (!A.text.trim()) { toast("Nhập ít nhất một từ.", "error"); return; }
      A.drafting = true; draw();
      try {
        const r = await api("/api/admin/vocab/draft", { method: "POST", body: JSON.stringify({ text: A.text, exam: A.exam, topic: A.topic }) });
        A.pending = r.pending; A.text = "";
        A.pending.forEach(p => { A.selected[p.pid] = A.selected[p.pid] ?? (!p.issue && !(p.duplicate_in || []).length); });
        toast("AI đã soạn xong. Kiểm tra rồi bấm Duyệt.", "success");
      } catch (e) { toast(e.message, "error"); }
      A.drafting = false; draw(); return;
    }
    if (a === "approve1") return approve([Number(id)]);
    if (a === "approveSel") return approve(Object.keys(A.selected).filter(k => A.selected[k]).map(Number));
    if (a === "selall") { const all = el.checked; A.pending.forEach(p => { A.selected[p.pid] = all; }); return draw(); }
    if (a === "reject") {
      try { await api(`/api/admin/vocab/pending/${id}`, { method: "DELETE" }); A.pending = A.pending.filter(p => String(p.pid) !== id); delete A.selected[id]; draw(); }
      catch (e) { toast(e.message, "error"); }
      return;
    }
    if (a === "delcustom") {
      try {
        const r = await api(`/api/admin/vocab/custom/${encodeURIComponent(id)}`, { method: "DELETE" });
        A.custom = A.custom.filter(w => w.id !== id); state.vocabTopics = null;
        toast(r.warning || "Đã xoá từ.", r.warning ? "error" : "success"); draw();
      } catch (e) { toast(e.message, "error"); }
    }
  }
})();
