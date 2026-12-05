/* =============================================================================
 * LUYỆN TẬP (Practice) — let's skibidi SAT
 * File độc lập: chỉ dùng lại các hàm toàn cục có sẵn trong index.html:
 *   state, api, esc, render, toast, loadExams, openWordModal (tuỳ chọn), spinnerHTML (tuỳ chọn)
 * Gắn vào web: xem HUONG_DAN_TICH_HOP.md
 * ===========================================================================*/
(function () {
  "use strict";

  // ------------------------------------------------------------------ i18n
  const PT = {
    vi: {
      title: "Luyện tập", sub: "Học theo chủ đề và kỹ năng — xem đáp án, giải thích và nhận xét AI ngay khi làm.",
      satDesc: "Reading & Writing: bài tập theo chủ đề, đề ôn tập và bài đọc học thuật nâng cao.",
      ieltsDesc: "Bài tập theo kỹ năng Reading, Writing, Từ vựng & Ngữ pháp, cùng bài đọc học thuật.",
      modPractice: "Luyện tập theo chủ đề", modPracticeDesc: "Bài tập kỹ năng, đề ôn tập và bài đọc nâng cao cho từng chủ đề.",
      modTest: "Thi thử", modTestDesc: "Đề mô phỏng có tính giờ, chấm điểm và phân tích lỗi sai.",
      back: "← Quay lại", sets: "Đề ôn tập", drills: "Bài tập kỹ năng", articles: "Bài đọc nâng cao",
      ieltsArticles: "Bài đọc học thuật", skills: "Kỹ năng", noSets: "Chưa có đề ôn tập cho chủ đề này.",
      doSet: "Làm đề", items: "câu", minutes: "phút đọc", open: "Mở",
      genTitle: "✨ Tạo bài đọc mới bằng AI",
      genDesc: "Claude tìm 2–4 nguồn học thuật trên web, viết lại thành bài đọc mới kèm câu hỏi. Mất khoảng 30–90 giây.",
      genLevel: "Độ khó", genFocus: "Chủ đề cụ thể (không bắt buộc)", genFocusPh: "VD: CRISPR, biến đổi khí hậu ở Đồng bằng sông Cửu Long...",
      genTopic: "Chủ đề", genBtn: "Tạo bài đọc", genWait: "Claude đang tìm nguồn và viết bài — vui lòng đợi, đừng rời trang...",
      check: "Kiểm tra đáp án", retry: "Làm lại", score: "Kết quả", correct: "Đáp án", yourAns: "Bạn trả lời",
      feedbackBtn: "Nhận xét bằng AI", sampleBtn: "Xem bài mẫu", hideSample: "Ẩn bài mẫu", words: "từ", minW: "tối thiểu",
      aiThinking: "AI đang đọc bài của bạn...", typeHere: "Viết câu trả lời của bạn ở đây...", gapPh: "Điền đáp án",
      chooseHeading: "— chọn —", sources: "Nguồn tham khảo", downloadJson: "Tải JSON (để lưu vĩnh viễn)",
      originSeed: "Bài đọc mẫu do Claude viết sẵn từ kiến thức phổ thông (không trích nguồn trực tiếp).",
      originWeb: "Bài viết lại bởi AI dựa trên các nguồn bên dưới. Hãy mở nguồn gốc nếu cần trích dẫn chính xác.",
      originKnowledge: "Web search đang tắt nên AI viết từ kiến thức sẵn có, không có nguồn trực tiếp. Hãy kiểm chứng thông tin quan trọng.",
      originUnverified: "AI đã tìm kiếm nhưng không xác minh được đường dẫn nguồn. Hãy kiểm chứng thông tin quan trọng.",
      glossary: "Từ vựng trong bài", questions: "Câu hỏi", overall: "Band ước lượng", estNote: "Điểm do AI ước lượng, chỉ để tham khảo.",
      strengths: "Điểm mạnh", improve: "Cần cải thiện", model: "Câu trả lời mẫu", better: "Phiên bản tốt hơn",
      upgrades: "Nâng cấp câu", keepsMeaning: "Giữ đúng nghĩa", aiTag: "AI", seedTag: "Mẫu", empty: "Chưa có bài nào.",
      testLink: "Đi tới Thi thử →", loading: "Đang tải...",
      saveBtn: "☆ Lưu bài này", savedBtn: "★ Đã lưu", unsaveHint: "Bấm để bỏ lưu", saving: "Đang lưu...",
      savedToast: "Đã lưu vào Bài đã lưu.", savedToastDurable: "Đã lưu vĩnh viễn (commit lên GitHub, web tự cập nhật sau ~1 phút).",
      savedLocalNote: "Đã lưu trên máy chủ và trình duyệt này. Muốn lưu vĩnh viễn trên mọi thiết bị, hãy cấu hình GITHUB_TOKEN.",
      unsavedToast: "Đã bỏ lưu bài đọc.", notSavedBanner: "Bài này chưa được lưu. Nếu thấy hay, bấm “Lưu bài này” để giữ lại trong Bài đã lưu — nếu không, bài sẽ mất khi bạn rời trang.",
      savedSection: "📌 Bài đã lưu", savedEmpty: "Chưa có bài nào. Khi tạo bài đọc bằng AI, bấm “Lưu bài này” để giữ lại ở đây.",
      localOnly: "chỉ trên máy này", lastScore: "Lần gần nhất",
    },
    en: {
      title: "Practice", sub: "Learn by topic and skill — answers, explanations and AI feedback as you go.",
      satDesc: "Reading & Writing: topic drills, review sets and advanced academic articles.",
      ieltsDesc: "Skill-based exercises for Reading, Writing, Vocabulary & Grammar, plus academic articles.",
      modPractice: "Topic practice", modPracticeDesc: "Skill drills, review sets and advanced articles for each topic.",
      modTest: "Practice tests", modTestDesc: "Timed simulated tests with scoring and mistake analysis.",
      back: "← Back", sets: "Review sets", drills: "Skill drills", articles: "Advanced articles",
      ieltsArticles: "Academic articles", skills: "Skills", noSets: "No review sets for this topic yet.",
      doSet: "Start", items: "items", minutes: "min read", open: "Open",
      genTitle: "✨ Generate a new article with AI",
      genDesc: "Claude finds 2–4 academic sources on the web and writes a new article with questions. Takes about 30–90 seconds.",
      genLevel: "Level", genFocus: "Specific focus (optional)", genFocusPh: "e.g. CRISPR, inflation in Southeast Asia...",
      genTopic: "Topic", genBtn: "Generate article", genWait: "Claude is researching and writing — please wait and stay on this page...",
      check: "Check answers", retry: "Try again", score: "Score", correct: "Answer", yourAns: "Your answer",
      feedbackBtn: "Get AI feedback", sampleBtn: "Show sample", hideSample: "Hide sample", words: "words", minW: "min",
      aiThinking: "AI is reading your answer...", typeHere: "Write your answer here...", gapPh: "Your answer",
      chooseHeading: "— choose —", sources: "Sources", downloadJson: "Download JSON (to save permanently)",
      originSeed: "Sample article written by Claude from general knowledge (no direct sources).",
      originWeb: "Rewritten by AI from the sources below. Check the originals if you need exact citations.",
      originKnowledge: "Web search is off, so AI wrote from its own knowledge without direct sources. Verify key facts.",
      originUnverified: "AI searched the web but its source links could not be verified. Verify key facts.",
      glossary: "Key vocabulary", questions: "Questions", overall: "Estimated band", estNote: "AI-estimated score, for reference only.",
      strengths: "Strengths", improve: "To improve", model: "Model answer", better: "Better version",
      upgrades: "Upgraded sentences", keepsMeaning: "Meaning kept", aiTag: "AI", seedTag: "Sample", empty: "Nothing here yet.",
      testLink: "Go to practice tests →", loading: "Loading...",
      saveBtn: "☆ Save this article", savedBtn: "★ Saved", unsaveHint: "Click to unsave", saving: "Saving...",
      savedToast: "Saved to your saved articles.", savedToastDurable: "Saved permanently (committed to GitHub; the site updates in ~1 minute).",
      savedLocalNote: "Saved on the server and in this browser. To keep it on every device, configure GITHUB_TOKEN.",
      unsavedToast: "Article removed from saved.", notSavedBanner: "This article isn't saved. If you like it, click “Save this article” to keep it — otherwise it's gone when you leave the page.",
      savedSection: "📌 Saved articles", savedEmpty: "Nothing saved yet. After generating an AI article, click “Save this article” to keep it here.",
      localOnly: "this device only", lastScore: "Last score",
    },
  };
  const tt = (k) => (PT[state.lang] || PT.vi)[k] || PT.vi[k] || k;
  const L = (o, base) => state.lang === "vi" ? (o[base + "_vi"] || o[base + "_en"]) : (o[base + "_en"] || o[base + "_vi"]);
  const spin = (label) => typeof spinnerHTML === "function" ? spinnerHTML(label)
    : `<div class="text-xs text-slate-500 py-2">⏳ ${esc(label)}</div>`;
  const card = "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl";
  const wc = (s) => (String(s || "").match(/\b[\w'-]+\b/g) || []).length;
  const norm = (s) => String(s || "").toLowerCase().replace(/[.,!?;:"'()]/g, "").replace(/\s+/g, " ").trim();

  // ------------------------------------------------------------------ local storage (bản sao bài đã lưu + tiến trình)
  const userKey = () => (state.user && state.user.email) || "guest";
  function lsGet(name) { try { return JSON.parse(localStorage.getItem(`skibidi_${name}_${userKey()}`) || "{}") || {}; } catch (e) { return {}; } }
  function lsSet(name, val) { try { localStorage.setItem(`skibidi_${name}_${userKey()}`, JSON.stringify(val)); } catch (e) {} }
  const localSaved = () => lsGet("saved_articles");          // { id: article }
  const progress = () => lsGet("practice_progress");         // { "article:id": {right,total,at} }
  function recordProgress(kind, id, right, total) {
    const p = progress(); p[`${kind}:${id}`] = { right, total, at: new Date().toISOString() }; lsSet("practice_progress", p);
  }

  // ------------------------------------------------------------------ state
  const P = {
    catalog: null, screen: "home", params: {}, history: [],
    run: null,          // bài đang làm: {kind, id, data, ans, gaps, open, fb, checked, sample}
    gen: null,          // trạng thái tạo bài đọc AI
  };

  function go(screen, params) {
    P.history.push({ screen: P.screen, params: P.params });
    P.screen = screen; P.params = params || {};
    rerender(); window.scrollTo(0, 0);
  }
  function back() {
    const prev = P.history.pop() || { screen: "home", params: {} };
    P.screen = prev.screen; P.params = prev.params; P.run = null;
    rerender(); window.scrollTo(0, 0);
  }
  function rerender() { if (state.view === "practice") render(); }

  async function ensureCatalog() {
    if (P.catalog) return;
    const d = await api("/api/practice/catalog");
    P.catalog = d;
  }

  // ------------------------------------------------------------------ entry
  window.renderPractice = function (root) {
    if (!P.catalog) {
      root.innerHTML = spin(tt("loading"));
      ensureCatalog().then(rerender).catch(e => { toast(e.message, "error"); root.innerHTML = `<p class="text-rose-600 text-sm">${esc(e.message)}</p>`; });
      return;
    }
    const views = { home: homeHTML, sat: satHTML, satTopic: satTopicHTML, ielts: ieltsHTML, ieltsSkill: ieltsSkillHTML,
                    exercise: runHTML, article: runHTML };
    root.innerHTML = `<div id="pxRoot" class="space-y-6 fade-in">${(views[P.screen] || homeHTML)()}</div>`;
    const px = document.getElementById("pxRoot");
    px.addEventListener("click", onClick);
    px.addEventListener("input", onInput);
    px.addEventListener("change", onChange);
  };

  // ------------------------------------------------------------------ screens
  const backBtn = () => `<button data-px="back" class="text-sm text-slate-500 hover:text-indigo-600">${tt("back")}</button>`;
  const header = (title, sub) => `<div><h1 class="text-2xl sm:text-3xl font-bold">${title}</h1>${sub ? `<p class="text-sm text-slate-500 mt-1 max-w-3xl">${sub}</p>` : ""}</div>`;
  const sectionTitle = (s) => `<h2 class="text-lg font-bold">${s}</h2>`;

  function homeHTML() {
    return `${header(tt("title"), tt("sub"))}
      <div class="grid md:grid-cols-2 gap-5">
        <button data-px="go" data-screen="sat" class="${card} p-6 text-left hover:border-indigo-400 transition">
          <div class="text-3xl mb-2">🎯</div><div class="text-xl font-bold text-indigo-600">SAT</div>
          <p class="text-sm text-slate-500 mt-1">${tt("satDesc")}</p></button>
        <button data-px="go" data-screen="ielts" class="${card} p-6 text-left hover:border-teal-400 transition">
          <div class="text-3xl mb-2">🌏</div><div class="text-xl font-bold text-teal-600">IELTS</div>
          <p class="text-sm text-slate-500 mt-1">${tt("ieltsDesc")}</p></button>
      </div>
      ${savedSectionHTML()}`;
  }

  function savedList() {
    const server = (P.catalog.saved_articles || []).slice();
    const ids = new Set(server.map(a => a.id));
    // Bài chỉ còn bản sao trên trình duyệt (server đã khởi động lại và chưa bật lưu GitHub)
    Object.values(localSaved()).forEach(a => {
      if (a && a.id && !ids.has(a.id)) server.push({ id: a.id, exam: a.exam, topic: a.topic, title: a.title, level: a.level,
        origin: a.origin, reading_minutes: a.reading_minutes, count: (a.questions || []).length, created_at: a.created_at, localOnly: true });
    });
    return server.sort((x, y) => String(y.created_at || "").localeCompare(String(x.created_at || "")));
  }

  function savedSectionHTML() {
    const list = savedList();
    return `<section class="space-y-3">${sectionTitle(tt("savedSection"))}
      ${list.length ? `<div class="grid md:grid-cols-3 gap-4">${list.map(s => listCard(s, "article")).join("")}</div>`
                    : `<p class="text-sm text-slate-500">${tt("savedEmpty")}</p>`}</section>`;
  }

  function satHTML() {
    const topics = P.catalog.sat.topics;
    return `${backBtn()}${header("SAT")}
      <div class="grid md:grid-cols-2 gap-5">
        <div class="${card} p-6 border-indigo-300 dark:border-indigo-800"><div class="text-2xl">📚</div>
          <div class="text-lg font-bold mt-1">1. ${tt("modPractice")}</div><p class="text-sm text-slate-500">${tt("modPracticeDesc")}</p></div>
        <button data-px="tests" data-exam="SAT" class="${card} p-6 text-left hover:border-indigo-400"><div class="text-2xl">⏱</div>
          <div class="text-lg font-bold mt-1">2. ${tt("modTest")}</div><p class="text-sm text-slate-500">${tt("modTestDesc")}</p>
          <div class="text-sm text-indigo-600 font-semibold mt-2">${tt("testLink")}</div></button>
      </div>
      ${sectionTitle(tt("modPractice"))}
      <div class="grid md:grid-cols-3 gap-5">${topics.map(t => `
        <button data-px="go" data-screen="satTopic" data-topic="${esc(t.id)}" class="${card} p-5 text-left hover:border-indigo-400 transition">
          <div class="text-3xl">${t.icon}</div><div class="font-bold text-lg mt-1">${esc(L(t, "name"))}</div>
          <p class="text-xs text-slate-500 mt-1">${esc(t.desc_vi || "")}</p>
          <div class="text-xs text-slate-500 mt-3">${t.exercises.length} ${tt("drills").toLowerCase()} · ${t.articles.length} ${tt("articles").toLowerCase()}</div>
        </button>`).join("")}</div>`;
  }

  function listCard(s, kind) {
    const tag = s.origin && s.origin !== "seed" ? `<span class="px-1.5 py-0.5 rounded bg-violet-100 text-violet-700 dark:bg-violet-950 dark:text-violet-300 text-[10px] font-bold">${tt("aiTag")}</span>` : "";
    let meta = kind === "article" ? `${s.reading_minutes || "?"} ${tt("minutes")} · ${s.count} ${tt("items")}` : `${s.count} ${tt("items")}`;
    if (kind === "article" && s.exam) meta = `${esc(s.exam)} · ${meta}`;
    const pr = progress()[`${kind}:${s.id}`];
    if (pr) meta += ` · <span class="text-emerald-600 font-semibold">✓ ${tt("lastScore")}: ${pr.right}/${pr.total}</span>`;
    if (s.localOnly) meta += ` · <span class="text-amber-600">${tt("localOnly")}</span>`;
    return `<button data-px="open" data-kind="${kind}" data-id="${esc(s.id)}" class="${card} p-4 text-left hover:border-indigo-400 transition flex flex-col gap-1.5">
      <div class="flex items-center gap-1.5 flex-wrap">${s.level ? `<span class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-bold">${esc(s.level)}</span>` : ""}${s.skill && kind === "exercise" ? `<span class="text-[10px] font-semibold text-indigo-600">${esc(s.skill)}</span>` : ""}${tag}</div>
      <div class="font-semibold text-sm">${esc(s.title)}</div><div class="text-xs text-slate-500">${meta}</div></button>`;
  }

  function generatorHTML(exam, topicSelect) {
    const g = P.gen;
    const levels = exam === "SAT" ? ["Medium", "Hard"] : ["Band 6–7", "Band 7–8+"];
    const busy = g && g.loading;
    const topicOpts = topicSelect ? `<label class="block"><span class="text-xs font-semibold">${tt("genTopic")}</span>
        <select id="pxGenTopic" class="w-full mt-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm">
          ${topicSelect.map(t => `<option value="${esc(t)}">${esc(t.charAt(0).toUpperCase() + t.slice(1))}</option>`).join("")}</select></label>` : "";
    return `<div class="${card} p-5 space-y-3 border-dashed border-violet-300 dark:border-violet-800">
      <div class="font-bold">${tt("genTitle")}</div><p class="text-xs text-slate-500">${tt("genDesc")}</p>
      ${P.catalog.ai_enabled ? `
      <div class="grid sm:grid-cols-3 gap-3 items-end">
        ${topicOpts}
        <label class="block"><span class="text-xs font-semibold">${tt("genLevel")}</span>
          <select id="pxGenLevel" class="w-full mt-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm">${levels.map(l => `<option>${l}</option>`).join("")}</select></label>
        <label class="block ${topicSelect ? "" : "sm:col-span-2"}"><span class="text-xs font-semibold">${tt("genFocus")}</span>
          <input id="pxGenFocus" maxlength="200" placeholder="${esc(tt("genFocusPh"))}" class="w-full mt-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm"></label>
      </div>
      ${busy ? spin(tt("genWait")) : `<button data-px="generate" data-exam="${exam}" class="px-4 py-2 rounded-xl bg-violet-600 hover:bg-violet-700 text-white text-sm font-semibold">${tt("genBtn")}</button>`}
      ${g && g.error ? `<p class="text-xs text-rose-600">${esc(g.error)}</p>` : ""}` : `<p class="text-xs text-rose-600">Claude API chưa được cấu hình.</p>`}
    </div>`;
  }

  function satTopicHTML() {
    const t = P.catalog.sat.topics.find(x => x.id === P.params.topic);
    if (!t) return backBtn();
    const sets = (state.exams || []).filter(ex => ex.mode === "review" && ex.exam_type === "SAT" &&
      `${ex.section} ${ex.title}`.toLowerCase().includes(String(t.review_keyword || "").toLowerCase()));
    if (!state.exams || !state.exams.length) loadExams().then(rerender).catch(() => {});
    return `${backBtn()}${header(`${t.icon} ${esc(L(t, "name"))}`, esc(t.desc_vi || ""))}
      <section class="space-y-3">${sectionTitle("📝 " + tt("sets"))}
        ${sets.length ? `<div class="grid md:grid-cols-2 gap-4">${sets.map(ex => `
          <div class="${card} p-4 flex items-center justify-between gap-3">
            <div><div class="font-semibold text-sm">${esc(ex.title)}</div><div class="text-xs text-slate-500">${ex.question_count} ${tt("items")}</div></div>
            <button data-px="startExam" data-id="${ex.id}" class="shrink-0 px-3.5 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-semibold">${tt("doSet")} →</button>
          </div>`).join("")}</div>` : `<p class="text-sm text-slate-500">${tt("noSets")}</p>`}
      </section>
      <section class="space-y-3">${sectionTitle("🎯 " + tt("drills"))}
        ${t.exercises.length ? `<div class="grid md:grid-cols-2 gap-4">${t.exercises.map(s => listCard(s, "exercise")).join("")}</div>` : `<p class="text-sm text-slate-500">${tt("empty")}</p>`}
      </section>
      <section class="space-y-3">${sectionTitle("📰 " + tt("articles"))}
        ${t.articles.length ? `<div class="grid md:grid-cols-3 gap-4">${t.articles.map(s => listCard(s, "article")).join("")}</div>` : ""}
        ${generatorHTML("SAT", null)}
      </section>`;
  }

  function ieltsHTML() {
    const I = P.catalog.ielts;
    return `${backBtn()}${header("IELTS", tt("ieltsDesc"))}
      <section class="space-y-3">${sectionTitle(tt("skills"))}
        <div class="grid md:grid-cols-3 gap-5">${I.skills.map(s => `
          <button data-px="go" data-screen="ieltsSkill" data-skill="${esc(s.id)}" class="${card} p-5 text-left hover:border-teal-400 transition">
            <div class="text-3xl">${s.icon}</div><div class="font-bold text-lg mt-1">${esc(L(s, "name"))}</div>
            <p class="text-xs text-slate-500 mt-1">${esc(s.desc_vi || "")}</p>
            <div class="text-xs text-slate-500 mt-3">${s.exercises.length} ${tt("drills").toLowerCase()}</div></button>`).join("")}</div>
      </section>
      <section class="space-y-3">${sectionTitle("📰 " + tt("ieltsArticles"))}
        ${I.articles.length ? `<div class="grid md:grid-cols-3 gap-4">${I.articles.map(s => listCard(s, "article")).join("")}</div>` : ""}
        ${generatorHTML("IELTS", I.article_topics)}
      </section>
      <button data-px="tests" data-exam="IELTS" class="text-sm text-teal-600 font-semibold">${tt("modTest")}: ${tt("testLink")}</button>`;
  }

  function ieltsSkillHTML() {
    const s = P.catalog.ielts.skills.find(x => x.id === P.params.skill);
    if (!s) return backBtn();
    return `${backBtn()}${header(`${s.icon} IELTS ${esc(L(s, "name"))}`, esc(s.desc_vi || ""))}
      <div class="grid md:grid-cols-2 gap-4">${s.exercises.map(x => listCard(x, "exercise")).join("") || `<p class="text-sm text-slate-500">${tt("empty")}</p>`}</div>`;
  }

  // ------------------------------------------------------------------ player
  function tableHTML(tb) {
    if (!tb || !Array.isArray(tb.columns)) return "";
    return `<div class="overflow-x-auto"><table class="text-sm border border-slate-200 dark:border-slate-700">
      ${tb.title ? `<caption class="text-xs font-semibold text-slate-500 text-left pb-1.5">${esc(tb.title)}</caption>` : ""}
      <thead class="bg-slate-100 dark:bg-slate-800"><tr>${tb.columns.map(c => `<th class="px-3 py-2 text-left font-semibold">${esc(c)}</th>`).join("")}</tr></thead>
      <tbody>${(tb.rows || []).map(r => `<tr class="border-t border-slate-200 dark:border-slate-700">${r.map(c => `<td class="px-3 py-2">${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  }

  function paragraphsHTML(paras, labelled) {
    if (!paras || !paras.length) return "";
    return `<div class="${card} p-5 sm:p-7 space-y-4 text-[15px] leading-relaxed">${paras.map((p, i) =>
      `<p>${labelled && paras.length > 1 ? `<b class="text-teal-600 mr-1.5">${String.fromCharCode(65 + i)}</b>` : ""}${esc(p)}</p>`).join("")}</div>`;
  }

  function choiceHTML(q, R) {
    const picked = R.ans[q.id];
    const checked = R.checked;
    const useSelect = q.options.length > 4;
    if (useSelect) {
      const ok = checked && picked === q.answer_index;
      return `<select data-px-select="${esc(q.id)}" ${checked ? "disabled" : ""} class="w-full sm:w-auto max-w-full px-3 py-2 rounded-xl border ${checked ? (ok ? "border-emerald-500" : "border-rose-500") : "border-slate-300 dark:border-slate-700"} bg-white dark:bg-slate-950 text-sm">
          <option value="">${tt("chooseHeading")}</option>
          ${q.options.map((o, i) => `<option value="${i}" ${picked === i ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>
        ${checked ? `<div class="text-xs mt-1.5 ${ok ? "text-emerald-600" : "text-rose-600"} font-semibold">${ok ? "✓" : "✗ " + tt("correct") + ": " + esc(q.options[q.answer_index])}</div>` : ""}`;
    }
    const inline = q.options.every(o => o.length < 14);
    return `<div class="${inline ? "flex flex-wrap gap-2" : "grid gap-2"}">${q.options.map((o, i) => {
      let cls = picked === i ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950/40" : "border-slate-200 dark:border-slate-700 hover:border-indigo-400";
      let icon = "";
      if (checked) {
        if (i === q.answer_index) { cls = "border-emerald-500 bg-emerald-50 dark:bg-emerald-950/40"; icon = "✓"; }
        else if (i === picked) { cls = "border-rose-500 bg-rose-50 dark:bg-rose-950/40"; icon = "✗"; }
        else cls = "border-slate-200 dark:border-slate-800 opacity-80";
      }
      const note = checked && (i === picked || i === q.answer_index) && q.notes && q.notes[i]
        ? `<div class="mt-1 text-xs text-slate-600 dark:text-slate-400">${esc(q.notes[i])}</div>` : "";
      return `<button type="button" ${checked ? "disabled" : ""} data-px="pick" data-q="${esc(q.id)}" data-i="${i}" class="text-left px-4 py-2.5 rounded-xl border text-sm transition ${cls}">
        <div class="flex gap-2"><span class="flex-1">${esc(o)}</span><b>${icon}</b></div>${note}</button>`;
    }).join("")}</div>`;
  }

  function gapHTML(q, R) {
    const v = R.gaps[q.id] || "";
    const ok = R.checked && q.accept.some(a => norm(a) === norm(v));
    return `<input data-px-gap="${esc(q.id)}" value="${esc(v)}" ${R.checked ? "disabled" : ""} placeholder="${esc(tt("gapPh"))}"
        class="w-full sm:w-72 px-3 py-2 rounded-xl border ${R.checked ? (ok ? "border-emerald-500" : "border-rose-500") : "border-slate-300 dark:border-slate-700"} bg-transparent text-sm">
      ${R.checked ? `<div class="text-xs mt-1.5 font-semibold ${ok ? "text-emerald-600" : "text-rose-600"}">${ok ? "✓" : "✗ " + tt("correct") + ": " + esc(q.accept[0])}</div>` : ""}`;
  }

  function feedbackHTML(fb) {
    const list = (arr) => `<ul class="list-disc list-inside space-y-0.5">${arr.map(x => `<li>${esc(typeof x === "string" ? x : JSON.stringify(x))}</li>`).join("")}</ul>`;
    const crit = fb.criteria && typeof fb.criteria === "object" ? Object.entries(fb.criteria) : [];
    return `<div class="p-4 rounded-xl bg-violet-50 dark:bg-violet-950/40 border border-violet-200 dark:border-violet-900 text-sm space-y-2.5">
      <div class="flex items-center gap-3 flex-wrap"><b class="text-violet-700 dark:text-violet-300">🤖 Claude</b>
        ${fb.overall_band != null ? `<span class="px-2.5 py-1 rounded-lg bg-violet-600 text-white font-bold">${tt("overall")}: ${esc(fb.overall_band)}</span><span class="text-[11px] text-slate-500">${tt("estNote")}</span>` : ""}
        ${fb.score != null ? `<span class="px-2.5 py-1 rounded-lg bg-violet-600 text-white font-bold">${esc(fb.score)}/10</span>` : ""}
        ${fb.keeps_meaning != null ? `<span class="text-xs">${fb.keeps_meaning ? "✅" : "⚠️"} ${tt("keepsMeaning")}</span>` : ""}
        ${fb.word_count != null ? `<span class="text-[11px] text-slate-500">${fb.word_count} ${tt("words")}</span>` : ""}</div>
      ${crit.length ? `<div class="grid sm:grid-cols-2 gap-2">${crit.map(([k, v]) => `<div class="p-2.5 rounded-lg bg-white/70 dark:bg-slate-900/60">
          <div class="text-xs font-bold">${esc(k.replace(/_/g, " "))} · ${esc(v && v.band != null ? v.band : "")}</div>
          <div class="text-xs mt-0.5">${esc(v && v.comment ? v.comment : "")}</div></div>`).join("")}</div>` : ""}
      ${fb.verdict ? `<p>${esc(fb.verdict)}</p>` : ""}${fb.feedback ? `<p>${esc(fb.feedback)}</p>` : ""}
      ${(fb.strengths || []).length ? `<div><b>${tt("strengths")}:</b>${list(fb.strengths)}</div>` : ""}
      ${(fb.improvements || []).length ? `<div><b>${tt("improve")}:</b>${list(fb.improvements)}</div>` : ""}
      ${(fb.upgraded_sentences || []).length ? `<div><b>${tt("upgrades")}:</b>${fb.upgraded_sentences.map(u => `<div class="mt-1.5 text-xs"><div class="line-through text-slate-500">${esc(u.original)}</div><div class="text-emerald-700 dark:text-emerald-400">→ ${esc(u.improved)}</div></div>`).join("")}</div>` : ""}
      ${fb.model_answer ? `<p><b>${tt("model")}:</b> ${esc(fb.model_answer)}</p>` : ""}
      ${fb.better_version ? `<p><b>${tt("better")}:</b> ${esc(fb.better_version)}</p>` : ""}
    </div>`;
  }

  function openHTML(q, R) {
    const text = R.open[q.id] || "";
    const f = R.fb[q.id];
    const n = wc(text);
    return `${q.table ? tableHTML(q.table) : ""}
      <textarea data-px-open="${esc(q.id)}" rows="${q.min_words >= 150 ? 12 : 3}" placeholder="${esc(tt("typeHere"))}"
        class="w-full p-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent text-sm leading-relaxed">${esc(text)}</textarea>
      <div class="flex flex-wrap items-center gap-3">
        <span class="text-xs text-slate-500"><span id="pxwc_${esc(q.id)}">${n}</span> ${tt("words")}${q.min_words ? ` (${tt("minW")} ${q.min_words})` : ""}</span>
        ${f && f.loading ? spin(tt("aiThinking")) : `<button data-px="feedback" data-q="${esc(q.id)}" class="px-3.5 py-1.5 rounded-lg bg-violet-600 hover:bg-violet-700 text-white text-xs font-semibold">🤖 ${tt("feedbackBtn")}</button>`}
        ${q.sample ? `<button data-px="sample" data-q="${esc(q.id)}" class="text-xs text-indigo-600 font-semibold">${R.sample[q.id] ? tt("hideSample") : tt("sampleBtn")}</button>` : ""}
      </div>
      ${q.sample && R.sample[q.id] ? `<div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 text-sm"><b>${tt("model")}:</b> ${esc(q.sample)}</div>` : ""}
      ${f && f.error ? `<p class="text-xs text-rose-600">${esc(f.error)}</p>` : ""}
      ${f && f.data ? feedbackHTML(f.data) : ""}`;
  }

  function itemHTML(q, idx, R) {
    let body = "";
    if (q.type === "choice") body = choiceHTML(q, R);
    else if (q.type === "gap") body = gapHTML(q, R);
    else body = openHTML(q, R);
    const showExp = R.checked && q.type !== "open" && q.explanation;
    return `<div class="${card} p-5 space-y-3">
      <div class="text-xs font-bold text-indigo-600">${idx + 1}${q.skill ? " · " + esc(q.skill) : ""}</div>
      ${q.passage ? `<div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 text-sm leading-relaxed whitespace-pre-line">${esc(q.passage)}</div>` : ""}
      ${q.type !== "open" && q.table ? tableHTML(q.table) : ""}
      <p class="font-semibold text-sm sm:text-base whitespace-pre-line">${esc(q.prompt)}</p>
      ${body}
      ${showExp ? `<div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 text-sm leading-relaxed">💡 ${esc(q.explanation)}</div>` : ""}
    </div>`;
  }

  function isSaved(d) { return !!(d.saved || localSaved()[d.id]); }

  function saveBarHTML(d, top) {
    const saved = isSaved(d);
    const busy = P.run && P.run.saving;
    const btn = busy ? `<span class="text-xs text-slate-500">${tt("saving")}</span>`
      : saved ? `<button data-px="unsave" title="${esc(tt("unsaveHint"))}" class="px-4 py-2 rounded-xl bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300 text-sm font-semibold">${tt("savedBtn")}</button>`
              : `<button data-px="save" class="px-4 py-2 rounded-xl bg-amber-500 hover:bg-amber-600 text-white text-sm font-semibold">${tt("saveBtn")}</button>`;
    if (top) {
      return `<div class="flex flex-wrap items-center gap-3 pt-1">${btn}
        ${!saved && !busy ? `<span class="text-xs text-amber-700 dark:text-amber-400">${tt("notSavedBanner")}</span>` : ""}</div>`;
    }
    return `<div class="flex flex-wrap items-center gap-3">${btn}
      <button data-px="download" class="text-xs text-slate-500 hover:text-indigo-600">⬇ ${tt("downloadJson")}</button></div>`;
  }

  function runHTML() {
    const R = P.run;
    if (!R || !R.data) return `${backBtn()}${spin(tt("loading"))}`;
    const d = R.data;
    const items = R.kind === "exercise" ? d.items : d.questions;
    const auto = items.filter(q => q.type !== "open");
    let score = "";
    if (R.checked && auto.length) {
      const right = auto.filter(q => q.type === "choice" ? R.ans[q.id] === q.answer_index
        : q.accept.some(a => norm(a) === norm(R.gaps[q.id]))).length;
      score = `<div class="px-4 py-3 rounded-xl bg-indigo-50 dark:bg-indigo-950/40 font-bold text-indigo-700 dark:text-indigo-300">${tt("score")}: ${right}/${auto.length}</div>`;
    }
    const isIelts = d.exam === "IELTS";
    let head;
    if (R.kind === "article") {
      const originMsg = { seed: tt("originSeed"), ai_web: tt("originWeb"), ai_knowledge: tt("originKnowledge"), ai_web_unverified: tt("originUnverified") }[d.origin] || "";
      head = `<div class="space-y-2">
          <div class="flex flex-wrap gap-2 text-xs"><span class="px-2 py-0.5 rounded-lg font-bold ${isIelts ? "bg-teal-100 text-teal-700" : "bg-indigo-100 text-indigo-700"}">${esc(d.exam)}</span>
            ${d.level ? `<span class="px-2 py-0.5 rounded-lg bg-slate-100 dark:bg-slate-800 font-semibold">${esc(d.level)}</span>` : ""}
            <span class="text-slate-500">${d.reading_minutes || "?"} ${tt("minutes")}</span></div>
          <h1 class="text-2xl sm:text-3xl font-bold leading-tight">${esc(d.title)}</h1>
          ${originMsg ? `<p class="text-xs text-slate-500 italic">${originMsg}</p>` : ""}
          ${d.origin && d.origin !== "seed" ? saveBarHTML(d, true) : ""}</div>
        ${paragraphsHTML(d.paragraphs, isIelts)}
        ${(d.glossary || []).length ? `<div class="flex flex-wrap items-center gap-1.5"><span class="text-xs font-semibold text-slate-500 mr-1">📘 ${tt("glossary")}:</span>
          ${d.glossary.map(g => `<button data-px="word" data-word="${esc(g.word)}" data-meaning="${esc(g.meaning)}" class="px-2.5 py-1 rounded-lg bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 text-xs"><b>${esc(g.word)}</b> · ${esc(g.meaning)}</button>`).join("")}</div>` : ""}
        ${(d.sources || []).length ? `<div class="${card} p-4 text-sm"><b>📎 ${tt("sources")}</b><ol class="list-decimal list-inside mt-1.5 space-y-1">
          ${d.sources.map(s => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" class="text-indigo-600 hover:underline break-all">${esc(s.title || s.url)}</a></li>`).join("")}</ol></div>` : ""}
        ${d.origin && d.origin !== "seed" ? saveBarHTML(d) : ""}
        ${sectionTitle(tt("questions"))}`;
    } else {
      head = `<div class="space-y-1.5"><div class="flex gap-2 text-xs">${d.level ? `<span class="px-2 py-0.5 rounded-lg bg-slate-100 dark:bg-slate-800 font-semibold">${esc(d.level)}</span>` : ""}<span class="font-semibold text-indigo-600 capitalize">${esc(d.skill || "")}</span></div>
          <h1 class="text-2xl font-bold">${esc(d.title)}</h1>
          ${d.instructions ? `<p class="text-sm text-slate-600 dark:text-slate-300 p-3 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900">${esc(d.instructions)}</p>` : ""}</div>
        ${paragraphsHTML(d.paragraphs, isIelts)}`;
    }
    return `${backBtn()}${head}
      <div class="space-y-4">${items.map((q, i) => itemHTML(q, i, R)).join("")}</div>
      ${auto.length ? `<div class="flex flex-wrap items-center gap-3">${score}
        ${R.checked ? `<button data-px="retry" class="px-5 py-2.5 rounded-xl border text-sm font-semibold">↺ ${tt("retry")}</button>`
                    : `<button data-px="check" class="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold">${tt("check")}</button>`}</div>` : ""}`;
  }

  // ------------------------------------------------------------------ events
  async function openRun(kind, id, preload) {
    P.run = { kind, id, data: preload || null, ans: {}, gaps: {}, open: {}, fb: {}, sample: {}, checked: false };
    go(kind, { id });
    if (!preload) {
      try {
        const d = await api(`/api/practice/${kind}/${encodeURIComponent(id)}`);
        if (P.run && P.run.id === id) { P.run.data = d.exercise || d.article; rerender(); }
      } catch (e) {
        const local = kind === "article" ? localSaved()[id] : null;   // server mất bài -> dùng bản sao trên trình duyệt
        if (local && P.run && P.run.id === id) { P.run.data = local; rerender(); }
        else { toast(e.message, "error"); back(); }
      }
    }
  }

  async function onClick(e) {
    const b = e.target.closest("[data-px]");
    if (!b) return;
    const a = b.dataset.px;
    const R = P.run;
    if (a === "back") return back();
    if (a === "go") return go(b.dataset.screen, { topic: b.dataset.topic, skill: b.dataset.skill });
    if (a === "open") return openRun(b.dataset.kind, b.dataset.id);
    if (a === "tests") {
      state.filterType = b.dataset.exam; state.view = "catalog";
      if (!state.exams || !state.exams.length) await loadExams().catch(() => {});
      return render();
    }
    if (a === "startExam") {
      // Dùng lại nút "Bắt đầu" có sẵn ở Kho đề để không phải sao chép logic làm bài
      state.filterType = "ALL"; state.view = "catalog"; render();
      setTimeout(() => { const btn = document.querySelector(`[data-start="${b.dataset.id}"]`); if (btn) btn.click(); }, 30);
      return;
    }
    if (a === "pick" && R && !R.checked) { R.ans[b.dataset.q] = Number(b.dataset.i); return rerender(); }
    if (a === "check" && R) {
      R.checked = true;
      const d = R.data, items = (R.kind === "exercise" ? d.items : d.questions).filter(q => q.type !== "open");
      if (items.length) {
        const right = items.filter(q => q.type === "choice" ? R.ans[q.id] === q.answer_index
          : (q.accept || []).some(x => norm(x) === norm(R.gaps[q.id]))).length;
        recordProgress(R.kind, R.id, right, items.length);
      }
      rerender(); return;
    }
    if ((a === "save" || a === "unsave") && R && R.data) {
      const d = R.data, saving = a === "save";
      R.saving = true; rerender();
      try {
        const res = await api(`/api/practice/articles/${encodeURIComponent(d.id)}/save`, saving
          ? { method: "POST", body: JSON.stringify({ article: d }) } : { method: "DELETE" });
        const ls = localSaved();
        if (saving) { ls[d.id] = Object.assign({}, d, { saved: true }); d.saved = true; }
        else { delete ls[d.id]; d.saved = false; }
        lsSet("saved_articles", ls);
        if (res.warning) toast(res.warning, "error");
        else toast(saving ? (res.durable ? tt("savedToastDurable") : tt("savedLocalNote")) : tt("unsavedToast"), "success");
        api("/api/practice/catalog").then(c => { P.catalog = c; }).catch(() => {});   // làm mới danh sách Bài đã lưu
      } catch (err) { toast(err.message, "error"); }
      R.saving = false; return rerender();
    }
    if (a === "retry" && R) { R.checked = false; R.ans = {}; R.gaps = {}; rerender(); return; }
    if (a === "sample" && R) { R.sample[b.dataset.q] = !R.sample[b.dataset.q]; return rerender(); }
    if (a === "word") {
      if (typeof openWordModal === "function") openWordModal(b.dataset.word, b.dataset.meaning, R && R.data ? R.data.exam : "SAT");
      return;
    }
    if (a === "download" && R && R.data) {
      const blob = new Blob([JSON.stringify(R.data, null, 2)], { type: "application/json" });
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob); link.download = `${R.data.id}.json`; link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 2000);
      return;
    }
    if (a === "feedback" && R) {
      const qid = b.dataset.q;
      const text = (R.open[qid] || "").trim();
      if (text.length < 3) { toast(tt("typeHere"), "error"); return; }
      R.fb[qid] = { loading: true }; rerender();
      try {
        const d = await api("/api/practice/feedback", { method: "POST", body: JSON.stringify({
          source: R.kind, source_id: R.id, item_id: qid, response: text, language: state.lang,
          article: R.kind === "article" && R.data && R.data.origin !== "seed" ? R.data : null }) });
        R.fb[qid] = { data: d.feedback };
      } catch (err) { R.fb[qid] = { error: err.message }; }
      return rerender();
    }
    if (a === "generate") {
      const exam = b.dataset.exam;
      const topic = exam === "SAT" ? P.params.topic : (document.getElementById("pxGenTopic") || {}).value;
      const level = (document.getElementById("pxGenLevel") || {}).value || "";
      const focus = (document.getElementById("pxGenFocus") || {}).value || "";
      P.gen = { loading: true }; rerender();
      try {
        const d = await api("/api/practice/articles/generate", { method: "POST", body: JSON.stringify({ exam, topic, level, focus, language: state.lang }) });
        P.gen = null; P.catalog = null;              // làm mới danh sách để thấy bài vừa tạo
        await ensureCatalog().catch(() => {});
        openRun("article", d.article.id, d.article);
      } catch (err) { P.gen = { error: err.message }; rerender(); }
    }
  }

  function onInput(e) {
    const R = P.run; if (!R) return;
    const g = e.target.closest("[data-px-gap]");
    if (g) { R.gaps[g.dataset.pxGap] = g.value; return; }
    const o = e.target.closest("[data-px-open]");
    if (o) {
      R.open[o.dataset.pxOpen] = o.value;
      const c = document.getElementById("pxwc_" + o.dataset.pxOpen);
      if (c) c.textContent = wc(o.value);
    }
  }

  function onChange(e) {
    const R = P.run; if (!R) return;
    const s = e.target.closest("[data-px-select]");
    if (s) R.ans[s.dataset.pxSelect] = s.value === "" ? undefined : Number(s.value);
  }
})();
