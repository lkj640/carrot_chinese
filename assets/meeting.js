// 모임 페이지 — 충호의 어학 열공 사이트 강의 페이지(lesson.html)와 같은 구성:
// 듣기 · 정리 · 단어장 · 퀴즈 (+ 이 스터디의 교재 PDF)
(async () => {
  const { lab, esc, ruby, fmtDate, store, load } = CS;
  const $ = id => document.getElementById(id);
  const fmt = t => { t = Math.max(0, t | 0); return (t / 60 | 0) + ":" + String(t % 60).padStart(2, "0"); };
  // 한자 위에 글자마다 병음(ruby). 글자 수와 음절 수가 안 맞으면 병음을 위에 한 줄로.
  const ZH = (zh, py) => { const r = py && ruby(zh, py); return r || esc(zh); };
  const PYL = (zh, py) => py && !ruby(zh, py) ? `<div class="py">${esc(py)}</div>` : "";
  const sayBtn = text => `<button class="say" data-say="${esc(text)}" aria-label="발음 듣기">🔊</button>`;
  function say(text) {
    if (!("speechSynthesis" in window)) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text); u.lang = "zh-CN"; u.rate = 0.9;
    const v = speechSynthesis.getVoices().find(v => v.lang.replace("_", "-").startsWith("zh"));
    if (v) u.voice = v;
    speechSynthesis.speak(u);
  }
  document.addEventListener("click", e => { const b = e.target.closest("[data-say]"); if (b) { e.stopPropagation(); say(b.dataset.say); } });

  // ---------- 모임 불러오기 ----------
  const site = await load().catch(() => null);
  const qs = new URLSearchParams(location.search);
  const date = qs.get("d");
  const mm = site && site.meetings.find(x => x.date === date);
  // 추가 자료: meeting.html?d=날짜&x=자료id → meetings/<날짜>/<자료id>/data.json
  const ex = mm && qs.get("x") ? (mm.extras || []).find(e => e.id === qs.get("x")) : null;
  const m = ex ? { date: mm.date, ep: mm.ep, ...ex } : mm;
  const base = m ? `meetings/${m.date}/` + (ex ? ex.id + "/" : "") : "";
  const L = m && !(qs.get("x") && !ex) ? await fetch(base + "data.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).catch(() => null) : null;
  if (!L) {
    $("hero").innerHTML = '<h1>모임 자료를 찾을 수 없어요</h1><p><a href="./">홈으로 돌아가기</a></p>';
    document.querySelectorAll(".pane,.bar,.tabs").forEach(e => e.remove());
    return;
  }
  const channel = m.channel || site.site.channel || "YouTube";
  $("goBack").onclick = () => {
    let same = false;
    try { same = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch {}
    if (same && history.length > 1) history.back(); else location.href = "./";
  };
  const who = Object.assign({ A: "A", B: "B", N: "📢", V: "단어" }, L.speakers);
  document.title = `${m.title} · ${fmtDate(m.date)} · ${site.site.title}`;
  $("ttl").textContent = `${fmtDate(m.date)} · ` + (ex ? `자료 ${mm.extras.indexOf(ex) + 2}` : lab(m)) + ` · ${channel}`;
  // 같은 모임의 자료(본 자료 + 추가 자료) 사이를 오가는 버튼
  const mats = mm.extras && mm.extras.length ? [{ href: `meeting.html?d=${mm.date}`, on: !ex, label: `${mm.emoji || ""} 자료 1 · ${lab(mm)}` },
    ...mm.extras.map((e, i) => ({ href: `meeting.html?d=${mm.date}&x=${encodeURIComponent(e.id)}`, on: ex === e, label: `${e.emoji || "📎"} 자료 ${i + 2}${e.short ? " · " + e.short : ""}` }))] : [];
  // 출연: 모든 구간에서 A·B 이름이 같을 때만 보여 줘요 (구간마다 인물이 바뀌는 자료는 생략)
  const names = k => new Set(L.sections.map(s => (s.who && s.who[k]) || who[k]));
  const cast = ["A", "B"].filter(k => L.sections.some(s => s.lines.some(l => l.s === k)))
    .map(k => [k, [...names(k)]]).filter(([k, v]) => v.length === 1 && v[0] !== k).map(([k, v]) => [k, v[0]]);
  $("hero").innerHTML = `<div class="chips"><span class="chip yel">${esc(channel)}</span>${ex ? "" : `<span class="chip">${esc(lab(m))}</span>`}<span class="chip">${esc(m.level || "HSK 1")}</span>${m.duration ? `<span class="chip">⏱ ${esc(m.duration)}</span>` : ""}</div>
    <h1>${esc(m.emoji || "")} ${esc(m.title)}</h1><div class="es" lang="zh-CN">${esc(m.es || "")}</div>
    ${L.summary ? `<p>${esc(L.summary)}</p>` : ""}
    ${cast.length ? `<div class="cast">출연: ${cast.map(([k, v], i) => `<b class="sp${i}">${esc(v)}</b>`).join(" · ")}</div>` : ""}
    ${m.youtube ? `<p><a href="https://www.youtube.com/watch?v=${esc(m.youtube)}" target="_blank" rel="noopener">▶ 유튜브에서 원본 보기</a></p>` : ""}
    ${mats.length ? `<nav class="mats">${mats.map(x => `<a href="${x.href}"${x.on ? ' aria-current="page"' : ""}>${esc(x.label)}</a>`).join("")}</nav>` : ""}`;

  // ---------- 탭 ----------
  const tabs = [...document.querySelectorAll(".tabs button")];
  const hasGram = (L.grammar || []).length > 0 || (L.phrases || []).length > 0;
  const hasQuiz = (L.quiz || []).length > 0, hasBook = !!(m.pdf || m.workbookHtml || m.pages);
  tabs.forEach(b => {
    if (b.dataset.tab === "grammar") b.hidden = !hasGram;
    if (b.dataset.tab === "quiz") b.hidden = !hasQuiz;
    if (b.dataset.tab === "book") b.hidden = !hasBook;
  });
  const TABS = tabs.filter(b => !b.hidden).map(b => b.dataset.tab);
  function showTab(name) {
    if (!TABS.includes(name)) name = "listen";
    tabs.forEach(b => b.setAttribute("aria-selected", b.dataset.tab === name));
    document.querySelectorAll(".pane").forEach(p => p.classList.toggle("on", p.id === "pane-" + name));
    $("bar").style.display = name === "listen" ? "" : "none";
    if (name === "book") loadBook();
    window.scrollTo(0, 0);
  }
  tabs.forEach(b => b.onclick = () => { history.replaceState(null, "", "#" + b.dataset.tab); showTab(b.dataset.tab); });
  window.addEventListener("hashchange", () => showTab(location.hash.slice(1)));

  // ---------- 대본 ----------
  let html = "", opts = '<option value="">📍 구간으로 이동…</option>', n = 0;
  const SP = { A: "sp0", B: "sp1", V: "sp2", N: "nar" };
  L.sections.forEach((s, si) => {
    const t0 = s.lines[0] ? s.lines[0].t : 0;
    html += `<h2 class="secT" id="sec${si}">${esc(s.title)} <span class="hint">${fmt(t0)}</span></h2>`;
    opts += `<option value="${si}">${fmt(t0)} · ${esc(s.title)}</option>`;
    for (const l of s.lines) {
      html += `<div class="line ${SP[l.s] || "sp2"}" data-i="${n++}" data-t="${l.t}"><div class="who">${esc((s.who && s.who[l.s]) || who[l.s] || l.s)}<span class="ts">${fmt(l.t)}</span></div>
        <div class="txt">${PYL(l.es, l.py)}<div class="es" lang="zh-CN">${ZH(l.es, l.py)}</div><div class="ko">${esc(l.ko)}</div></div></div>`;
    }
  });
  $("lines").innerHTML = html;
  $("jump").innerHTML = opts;
  $("jump").onchange = e => { const v = e.target.value; if (v !== "") { $("sec" + v).scrollIntoView({ behavior: "smooth" }); e.target.value = ""; } };
  const lines = [...document.querySelectorAll(".line")];
  const T = lines.map(l => +l.dataset.t);

  // 보기 옵션 (기기에 저장)
  const bindOpt = (id, key, def, apply) => {
    const el = $(id); el.checked = store.get(key, def); apply(el.checked);
    el.onchange = () => { store.set(key, el.checked); apply(el.checked); };
  };
  if (lines.some(l => l.querySelector(".py, rt"))) {
    $("optPyWrap").hidden = false;
    bindOpt("optPy", "cs_py", true, v => document.body.classList.toggle("no-py", !v));
  }
  bindOpt("optKo", "cs_ko", true, v => document.body.classList.toggle("no-ko", !v));
  bindOpt("optHide", "cs_hide", false, v => document.body.classList.toggle("hide-es", v));
  bindOpt("optScroll", "cs_scroll", true, () => {});

  // 글자 크기 (보통 · 크게 · 아주 크게) — 대본·정리·단어장·퀴즈 모두에 적용
  const setZoom = z => {
    document.documentElement.style.setProperty("--z", z);
    $("fseg").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", +b.dataset.z === z));
  };
  setZoom(store.get("cs_zoom", 1));
  $("fseg").onclick = e => { const b = e.target.closest("[data-z]"); if (b) { store.set("cs_zoom", +b.dataset.z); setZoom(+b.dataset.z); } };

  // ---------- 플레이어: 유튜브 영상 또는 MP3(meetings.json의 "audio") ----------
  const paintPlay = () => { $("play").textContent = P.playing() ? "❚❚" : "▶"; };
  const ytBox = document.querySelector(".ytbox");
  const audioBox = document.createElement("div");
  audioBox.className = "audiobox";
  ytBox.after(audioBox);
  const players = {};
  const getPlayer = k => players[k] || (players[k] = k === "yt" ? youtubePlayer() : audioPlayer());
  let mode = !m.youtube ? "audio" : !m.audio ? "yt" : store.get("cs_src", "yt") === "audio" ? "audio" : "yt";
  const showSrc = () => {
    ytBox.hidden = mode !== "yt";
    audioBox.hidden = mode !== "audio";
    document.querySelectorAll(".srcsw button").forEach(b => b.setAttribute("aria-pressed", b.dataset.src === mode));
  };
  let P = getPlayer(mode);
  if (m.youtube && m.audio) {
    const sw = document.createElement("div");
    sw.className = "srcsw";
    sw.setAttribute("role", "group");
    sw.setAttribute("aria-label", "재생 방식");
    sw.innerHTML = '<button type="button" data-src="audio">🎧 MP3 (광고 없음)</button><button type="button" data-src="yt">🎬 유튜브 영상</button>';
    ytBox.before(sw);
    sw.onclick = async e => {
      const b = e.target.closest("[data-src]");
      if (!b || b.dataset.src === mode) return;
      const was = P.playing(), t = P.now();
      if (P.ready()) P.pause();
      mode = b.dataset.src; store.set("cs_src", mode);
      P = getPlayer(mode); showSrc(); paintPlay();
      await P.readyP;
      P.rate(+$("rate").value);
      if (t) P.seek(t);
      if (was) P.play();
      paintPlay();
    };
  }
  showSrc();
  function youtubePlayer() {
    let yt = null, ready = false, state = -1;
    const readyP = new Promise(res => {
      window.onYouTubeIframeAPIReady = () => {
        yt = new YT.Player("yt", {
          videoId: m.youtube, host: "https://www.youtube-nocookie.com",
          playerVars: { playsinline: 1, rel: 0, modestbranding: 1 },
          events: {
            onReady: () => { ready = true; yt.setPlaybackRate(+$("rate").value); res(); },
            onStateChange: e => { state = e.data; paintPlay(); },
          },
        });
      };
    });
    const s = document.createElement("script");
    s.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(s);
    return {
      readyP, ready: () => ready,
      playing: () => state === 1 || state === 3,
      now: () => (ready ? yt.getCurrentTime() || 0 : 0),
      dur: () => (ready ? yt.getDuration() : 1e9),
      seek: t => yt.seekTo(Math.max(0, t), true),
      play: () => yt.playVideo(), pause: () => yt.pauseVideo(),
      rate: r => ready && yt.setPlaybackRate(r),
    };
  }
  function audioPlayer() {
    audioBox.innerHTML = `<audio id="au" controls preload="metadata" src="${esc(base + m.audio)}"></audio>`;
    const au = $("au");
    ["play", "pause", "ended"].forEach(ev => au.addEventListener(ev, paintPlay));
    const readyP = new Promise(res => au.readyState >= 1 ? res() : au.addEventListener("loadedmetadata", res, { once: true }));
    readyP.then(() => { au.playbackRate = +$("rate").value; });
    return {
      readyP, ready: () => au.readyState >= 1,
      playing: () => !au.paused,
      now: () => au.currentTime,
      dur: () => au.duration || 1e9,
      seek: t => { au.currentTime = Math.max(0, t); },
      play: () => au.play().catch(() => {}), pause: () => au.pause(),
      rate: r => { au.playbackRate = r; },
    };
  }
  const playing = () => P.playing();
  async function seekPlay(t) { await P.readyP; P.seek(t); P.play(); }

  // ---------- 화면 동기화 ----------
  let cur = -1, loopIdx = -1;
  const idxAt = t => { let lo = 0, hi = T.length - 1, r = -1; while (lo <= hi) { const k = (lo + hi) >> 1; if (T[k] <= t + 0.15) { r = k; lo = k + 1; } else hi = k - 1; } return r; };
  function setActive(i) {
    if (i === cur) return;
    if (cur >= 0) lines[cur].classList.remove("active");
    cur = i;
    if (i < 0) return;
    const l = lines[i];
    l.classList.add("active");
    if ($("optScroll").checked && playing()) l.scrollIntoView({ behavior: "smooth", block: "center" });
  }
  let dragging = false;
  setInterval(() => {
    if (!P.ready()) return;
    const t = P.now();
    if ($("optLoop").checked && loopIdx >= 0 && playing()) {
      const end = loopIdx + 1 < T.length ? T[loopIdx + 1] : P.dur();
      if (t >= end - 0.1 || t < T[loopIdx] - 1) { P.seek(T[loopIdx]); return; }
    }
    setActive(idxAt(t));
    const d = P.dur();
    if (d && d < 1e8) {
      $("curT").textContent = fmt(t); $("durT").textContent = fmt(d);
      if (!dragging) $("seek").value = Math.round(t / d * 1000);
    }
  }, 200);
  $("seek").addEventListener("input", () => { dragging = true; const d = P.dur(); if (d < 1e8) $("curT").textContent = fmt($("seek").value / 1000 * d); });
  $("seek").addEventListener("change", async () => { await P.readyP; const d = P.dur(); if (d < 1e8) P.seek($("seek").value / 1000 * d); dragging = false; });

  $("lines").addEventListener("click", e => {
    const l = e.target.closest(".line"); if (!l) return;
    const i = +l.dataset.i;
    if (document.body.classList.contains("hide-es") && i !== cur) l.classList.toggle("peek");
    loopIdx = i; setActive(i); seekPlay(T[i]);
  });
  $("optLoop").onchange = () => { loopIdx = cur; };
  $("play").onclick = async () => { await P.readyP; if (playing()) P.pause(); else { if (cur < 0 && T.length) P.seek(T[0]); P.play(); } };
  const step = d => { const i = Math.min(T.length - 1, Math.max(0, (cur < 0 ? 0 : cur) + d)); loopIdx = i; setActive(i); seekPlay(T[i]); };
  $("prev").onclick = () => step(-1);
  $("next").onclick = () => step(1);
  $("rate").value = String(store.get("cs_rate", 1));
  P.readyP.then(() => P.rate(+$("rate").value));
  $("rate").onchange = e => { store.set("cs_rate", +e.target.value); P.rate(+e.target.value); };
  document.addEventListener("keydown", e => {
    if (e.target.matches("input,select,textarea") || !$("pane-listen").classList.contains("on")) return;
    if (e.code === "Space") { e.preventDefault(); $("play").click(); }
    else if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
  });

  // 예습 완료 체크
  const doneKey = m.date + (ex ? "|" + ex.id : "");
  const done = store.get("cs_done", {});
  const paintDone = () => { $("doneBtn").textContent = done[doneKey] ? "✅ 예습 완료! (다시 누르면 취소)" : "🎉 이 모임 예습 완료하기"; };
  $("doneBtn").onclick = () => { if (done[doneKey]) delete done[doneKey]; else done[doneKey] = Date.now(); store.set("cs_done", done); paintDone(); };
  paintDone();

  // ---------- 정리 (문법·표현) ----------
  // 예문은 [중국어, 한국어] 또는 [중국어, 병음, 한국어]
  const exRow = r => {
    const [src, a, b] = r, py = r.length > 2 ? a : "", ko = r.length > 2 ? b : a;
    return `<div class="ex">${PYL(src, py)}<div class="es" lang="zh-CN">${ZH(src, py)} ${sayBtn(src)}</div><div class="ko">${esc(ko)}</div></div>`;
  };
  if (hasGram) {
    let g = "";
    for (const c of L.grammar || []) {
      g += `<section class="card gcard"><h3>${esc(c.title)}</h3>${c.lead ? `<p class="lead">${esc(c.lead)}</p>` : ""}`;
      if (c.table) g += `<div class="tblwrap"><table class="tbl"><thead><tr>${c.table.head.map(h => `<th>${esc(h)}</th>`).join("")}</tr></thead>
        <tbody>${c.table.rows.map(r => `<tr>${r.map(x => `<td>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
      if (c.examples) g += c.examples.map(exRow).join("");
      if (c.tip) g += `<div class="tip">💡 ${esc(c.tip)}</div>`;
      g += `</section>`;
    }
    if ((L.phrases || []).length) g += `<section class="card gcard"><h3>🗣 따라 말해 보기 — 핵심 문장</h3>${L.phrases.map(exRow).join("")}</section>`;
    $("pane-grammar").innerHTML = g;
  }

  // ---------- 단어장 ----------
  const vkey = "cs_vocab_" + m.date + (ex ? "_" + ex.id : "");
  const known = new Set(store.get(vkey, []));
  const groups = (L.vocab || []).map((g, gi) => ({ title: g.title, rows: g.rows.map((r, ri) => {
    const [w, py, mean] = r.length > 2 ? r : [r[0], "", r[1]];
    return { id: gi + "-" + ri, w, py, mean };
  }) }));
  const total = groups.reduce((s, g) => s + g.rows.length, 0);
  let vfilter = "all";
  $("pane-vocab").innerHTML = `<div class="vtools">
      <div class="seg" id="vseg"><button data-f="all" aria-pressed="true">전체</button><button data-f="todo" aria-pressed="false">못 외운 것</button><button data-f="known" aria-pressed="false">외운 것</button></div>
      <label class="opts" style="margin:0"><input type="checkbox" id="optCover"> 뜻 가리기</label>
      <span class="hint" id="vcount"></span>
    </div><div id="vlist"></div><p class="hint">외운 단어 기록은 이 기기에만 저장돼요. 뜻을 가린 뒤 단어를 누르면 뜻이 보여요.</p>`;
  function renderVocab() {
    $("vlist").innerHTML = groups.map(g => {
      const rows = g.rows.filter(v => vfilter === "all" || (vfilter === "known") === known.has(v.id));
      if (!rows.length) return "";
      return `<div class="vgroup">${groups.length > 1 ? `<h2>${esc(g.title)}</h2>` : ""}<div class="vgrid">${rows.map(v => {
        const k = known.has(v.id);
        return `<div class="vcard${k ? " known" : ""}" data-k="${v.id}">
          <div>${PYL(v.w, v.py)}<span class="w" lang="zh-CN">${ZH(v.w, v.py)}</span> ${sayBtn(v.w)}<div class="m">${esc(v.mean)}</div></div>
          <div class="acts"><button class="k">${k ? "✓ 외웠어요" : "외웠어요"}</button></div></div>`;
      }).join("")}</div></div>`;
    }).join("") || '<p class="hint">해당하는 단어가 없어요.</p>';
    $("vcount").textContent = `${known.size} / ${total} 외움`;
  }
  $("vseg").onclick = e => {
    const b = e.target.closest("button"); if (!b) return;
    vfilter = b.dataset.f;
    $("vseg").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
    renderVocab();
  };
  $("vlist").addEventListener("click", e => {
    const card = e.target.closest(".vcard"); if (!card) return;
    if (e.target.closest(".k")) {
      const k = card.dataset.k;
      if (known.has(k)) known.delete(k); else known.add(k);
      store.set(vkey, [...known]); renderVocab();
    } else card.classList.toggle("open");
  });
  bindOpt("optCover", "cs_cover", false, v => document.body.classList.toggle("cover", v));
  renderVocab();

  // ---------- 퀴즈 ----------
  const quiz = L.quiz || [];
  let answered = 0, correct = 0;
  function renderQuiz() {
    answered = 0; correct = 0;
    $("pane-quiz").innerHTML = `<div class="score" id="score"></div>` +
      quiz.map((q, qi) => `<section class="card qcard" data-q="${qi}">
        <div class="qn">문제 ${qi + 1}</div><div class="q" lang="zh-CN">${esc(q.q)}</div>
        ${q.options.map((o, oi) => `<button class="opt" data-o="${oi}" lang="zh-CN">${esc(o)}</button>`).join("")}
        <div class="explain" hidden>${esc(q.explain || "")}</div></section>`).join("") +
      `<div class="done-box"><button class="btn" id="retry">🔄 다시 풀기</button></div>`;
    paintScore();
    $("retry").onclick = () => { renderQuiz(); window.scrollTo(0, 0); };
  }
  function paintScore() {
    $("score").textContent = answered === quiz.length
      ? `🎯 결과: ${quiz.length}문제 중 ${correct}개 정답! ${correct === quiz.length ? "太棒了！🎉" : correct >= quiz.length * 0.7 ? "很好！👏" : "加油！다시 도전해 봐요 💪"}`
      : `${answered} / ${quiz.length} 풀었어요 · 정답 ${correct}개`;
  }
  if (hasQuiz) {
    $("pane-quiz").addEventListener("click", e => {
      const b = e.target.closest(".opt"); if (!b || b.disabled) return;
      const card = b.closest(".qcard"), q = quiz[+card.dataset.q], pick = +b.dataset.o;
      card.querySelectorAll(".opt").forEach(o => { o.disabled = true; if (+o.dataset.o === q.answer) o.classList.add("right"); });
      if (pick !== q.answer) b.classList.add("wrong"); else correct++;
      answered++;
      card.querySelector(".explain").hidden = false;
      paintScore();
    });
    renderQuiz();
  }

  // ---------- 교재 ----------
  let bookLoaded = false;
  async function loadBook() {
    if (bookLoaded) return; bookLoaded = true;
    const pane = $("pane-book");
    const pdf = m.pdf ? base + m.pdf : "";
    pane.innerHTML = `<section class="card gcard pdfcard"><h3>📄 모임 교재</h3>
      <p class="lead">${esc(m.title)} — 모임 때 함께 보는 교재예요. 빈칸 문제는 인쇄하거나 노트에 써 보세요. 정답은 교재 맨 뒤 부록에 있어요.</p>
      ${pdf ? `<div class="btns"><a class="btn primary" href="${esc(pdf)}" download="중국어_교재_${esc(m.date)}.pdf">⬇️ PDF 다운로드</a><a class="btn" href="${esc(pdf)}" target="_blank" rel="noopener">👀 바로 보기</a></div>` : ""}
    </section><div id="wb"></div>`;
    const wb = $("wb");
    if (m.workbookHtml) {
      wb.innerHTML = '<p class="hint">교재를 불러오는 중…</p>';
      const src = await fetch(base + m.workbookHtml).then(r => r.text());
      const doc = new DOMParser().parseFromString(src, "text/html");
      const css = [...doc.querySelectorAll("style")].map(s => s.textContent).join("\n").replace(/(^|[}\s,])body\{/g, "$1.wbroot{");
      const host = document.createElement("div"); host.className = "wbhost";
      const root = host.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${css}.wbroot{padding-top:4px}</style><div class="wbroot">${doc.body.innerHTML}</div>`;
      wb.replaceChildren(host);
    } else if (m.pages) {
      let im = '<p class="hint">페이지를 누르면 크게 볼 수 있어요. (두 손가락으로 확대 가능)</p><div class="pages">';
      for (let i = 1; i <= m.pages; i++) {
        const f = `${base}pages/p${String(i).padStart(2, "0")}.jpg`;
        im += `<a href="${f}" target="_blank" rel="noopener"><img src="${f}" loading="lazy" alt="교재 ${i}쪽"></a>`;
      }
      wb.innerHTML = im + "</div>";
    } else if (pdf) {
      wb.innerHTML = `<iframe class="pdfview" src="${esc(pdf)}" title="모임 교재"></iframe>`;
    }
  }

  // 홈의 「교재 보기」(#book)·「예습하기」(#listen) 링크도 그대로 열려요
  showTab(location.hash.slice(1));
})();
