// 모임 페이지 — 충호의 어학 열공 사이트 강의 페이지(lesson.html)와 같은 구성:
// 듣기 · 토론 · 정리 · 단어장 · 퀴즈
(async () => {
  const { lab, esc, ruby, fmtDate, store, load } = CS;
  const $ = id => document.getElementById(id);
  const fmt = t => { t = Math.max(0, t | 0); return (t / 60 | 0) + ":" + String(t % 60).padStart(2, "0"); };
  // 한자 위에 글자마다 병음(ruby). 글자 수와 음절 수가 안 맞으면 병음을 위에 한 줄로.
  const ZH = (zh, py) => { const r = py && ruby(zh, py); return r || esc(zh); };
  // 대본 문장: 글자 하나하나를 따로 감싸서, 읽는 위치를 글자 단위로 색칠할 수 있게 해요
  const ZHK = (zh, py) => { const r = py && ruby(zh, py); return r || [...String(zh)].map(c => /\p{Script=Han}/u.test(c) ? `<span class="u">${esc(c)}</span>` : esc(c)).join(""); };
  const PYL = (zh, py) => py && !ruby(zh, py) ? `<div class="py">${esc(py)}</div>` : "";
  const sayBtn = text => `<button class="say" data-say="${esc(text)}" aria-label="听发音">🔊</button>`;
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
    $("hero").innerHTML = '<h1>找不到聚会资料</h1><p><a href="./">回到首页</a></p>';
    document.querySelectorAll(".pane,.bar,.tabs").forEach(e => e.remove());
    return;
  }
  const channel = m.channel || site.site.channel || "YouTube";
  $("goBack").onclick = () => {
    let same = false;
    try { same = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch {}
    if (same && history.length > 1) history.back(); else location.href = "./";
  };
  const who = Object.assign({ A: "A", B: "B", N: "📢", V: "生词" }, L.speakers);
  document.title = `${m.title} · ${fmtDate(m.date)} · ${site.site.title}`;
  $("ttl").textContent = `${fmtDate(m.date)} · ` + (ex ? `资料 ${mm.extras.indexOf(ex) + 2}` : lab(m)) + ` · ${channel}`;
  // 같은 모임의 자료(본 자료 + 추가 자료) 사이를 오가는 버튼
  const mats = mm.extras && mm.extras.length ? [{ href: `meeting.html?d=${mm.date}`, on: !ex, label: `${mm.emoji || ""} 资料 1 · ${lab(mm)}` },
    ...mm.extras.map((e, i) => ({ href: `meeting.html?d=${mm.date}&x=${encodeURIComponent(e.id)}`, on: ex === e, label: `${e.emoji || "📎"} 资料 ${i + 2}${e.short ? " · " + e.short : ""}` }))] : [];
  // 主播：모든 구간에서 A·B 이름이 같을 때만 보여 줘요 (구간마다 인물이 바뀌는 자료는 생략)
  const names = k => new Set(L.sections.map(s => (s.who && s.who[k]) || who[k]));
  const cast = ["A", "B"].filter(k => L.sections.some(s => s.lines.some(l => l.s === k)))
    .map(k => [k, [...names(k)]]).filter(([k, v]) => v.length === 1 && v[0] !== k).map(([k, v]) => [k, v[0]]);
  $("hero").innerHTML = `<div class="chips"><span class="chip yel">${esc(channel)}</span>${ex ? "" : `<span class="chip">${esc(lab(m))}</span>`}<span class="chip">${esc(m.level || "HSK 1")}</span>${m.duration ? `<span class="chip">⏱ ${esc(m.duration)}</span>` : ""}</div>
    <h1>${esc(m.emoji || "")} ${esc(m.title)}</h1><div class="es" lang="zh-CN">${esc(m.es || "")}</div>
    ${L.summary ? `<p>${esc(L.summary)}</p>` : ""}
    ${cast.length ? `<div class="cast">主播：${cast.map(([k, v], i) => `<b class="sp${i}">${esc(v)}</b>`).join(" · ")}</div>` : ""}
    ${m.youtube ? `<p><a href="https://www.youtube.com/watch?v=${esc(m.youtube)}" target="_blank" rel="noopener">▶ 在 YouTube 上看原视频</a></p>` : ""}
    ${m.script ? `<p><a class="btn" href="${esc(base + m.script)}" target="_blank" rel="noopener">📄 PDF：生词 + 课文（带拼音）+ 讨论问题</a></p>` : ""}
    ${mats.length ? `<nav class="mats">${mats.map(x => `<a href="${x.href}"${x.on ? ' aria-current="page"' : ""}>${esc(x.label)}</a>`).join("")}</nav>` : ""}`;

  // ---------- 탭 ----------
  const tabs = [...document.querySelectorAll(".tabs button")];
  const hasGram = (L.grammar || []).length > 0 || (L.phrases || []).length > 0;
  const hasQuiz = (L.quiz || []).length > 0, hasTalk = !!(L.discussion && (L.discussion.topics || []).length);
  tabs.forEach(b => {
    if (b.dataset.tab === "grammar") b.hidden = !hasGram;
    if (b.dataset.tab === "quiz") b.hidden = !hasQuiz;
    if (b.dataset.tab === "talk") b.hidden = !hasTalk;
  });
  const TABS = tabs.filter(b => !b.hidden).map(b => b.dataset.tab);
  function showTab(name) {
    if (!TABS.includes(name)) name = "listen";
    tabs.forEach(b => b.setAttribute("aria-selected", b.dataset.tab === name));
    document.querySelectorAll(".pane").forEach(p => p.classList.toggle("on", p.id === "pane-" + name));
    $("bar").style.display = name === "listen" ? "" : "none";
    $("koSw").hidden = name === "listen" || name === "quiz";
    window.scrollTo(0, 0);
  }
  tabs.forEach(b => b.onclick = () => { history.replaceState(null, "", "#" + b.dataset.tab); showTab(b.dataset.tab); });
  window.addEventListener("hashchange", () => showTab(location.hash.slice(1)));

  // ---------- 대본 ----------
  let html = "", opts = '<option value="">📍 跳到某一部分…</option>', n = 0;
  const SP = { A: "sp0", B: "sp1", V: "sp2", N: "nar" };
  L.sections.forEach((s, si) => {
    const t0 = s.lines[0] ? s.lines[0].t : 0;
    html += `<h2 class="secT" id="sec${si}">${esc(s.title)} <span class="hint">${fmt(t0)}</span></h2>`;
    opts += `<option value="${si}">${fmt(t0)} · ${esc(s.title)}</option>`;
    for (const l of s.lines) {
      html += `<div class="line ${SP[l.s] || "sp2"}" data-i="${n++}" data-t="${l.t}"><div class="who">${esc((s.who && s.who[l.s]) || who[l.s] || l.s)}<span class="ts">${fmt(l.t)}</span></div>
        <div class="txt">${PYL(l.es, l.py)}<div class="es" lang="zh-CN">${ZHK(l.es, l.py)}</div><div class="ko">${esc(l.ko)}</div></div></div>`;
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
  // 본문 번역은 듣기 탭 옵션(기본 켜짐), 토론·정리·단어장의 번역은 상단 「韩语翻译」(기본 꺼짐)
  bindOpt("optKo", "cs_ko", true, v => document.body.classList.toggle("no-ko", !v));
  bindOpt("optKo2", "cs_ko2", false, v => document.body.classList.toggle("no-ko2", !v));
  bindOpt("optHide", "cs_hide", false, v => document.body.classList.toggle("hide-es", v));
  bindOpt("optScroll", "cs_scroll", true, () => {});
  bindOpt("optKara", "cs_kara", true, () => {});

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
    sw.setAttribute("aria-label", "播放方式");
    sw.innerHTML = '<button type="button" data-src="audio">🎧 MP3（无广告）</button><button type="button" data-src="yt">🎬 YouTube 视频</button>';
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
          videoId: m.youtube,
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
  // ---------- 지금 읽는 글자 하나만 색칠 ----------
  // data.json 줄에 글자별 시각 c가 있으면(tools/char_times.py) 그대로 쓰고,
  // 없으면 문장 시작~끝 사이를 글자 수로 나눠 추정해요.
  const CT = L.sections.flatMap(s => s.lines.map(l => l.c));
  // 문장 뒤에 쉬는 시간이 길면 그만큼 기다리지 않도록 한 글자에 최대 0.5초로 잡아요.
  const units = i => lines[i]._u || (lines[i]._u = [...lines[i].querySelectorAll(".es ruby, .es .u")]);
  let karaN = -1;
  function paintKara(t) {
    if (cur < 0) return;
    const u = units(cur);
    let n = u.length;
    if ($("optKara").checked && u.length) {
      const c = CT[cur];
      if (c && c.length === u.length + 1) {
        n = 0;
        while (n < c.length && c[n] <= t + 0.05) n++;
      } else {
      const st = T[cur], next = cur + 1 < T.length ? T[cur + 1] : P.dur();
      const end = Math.max(st + 0.3, Math.min(next - 0.2, st + 0.35 + u.length * 0.5));
      n = Math.max(1, Math.ceil((t - st) / (end - st) * u.length)); // 지금 읽는 글자(1부터)
      }
      if (n > u.length) n = 0; // 문장을 다 읽으면 표시를 지워요
    } else n = -1;
    if (n === karaN) return;
    karaN = n;
    lines[cur].classList.toggle("kara", n >= 0);
    u.forEach((e, k) => e.classList.toggle("said", k === n - 1));
  }
  function setActive(i) {
    if (i === cur) return;
    karaN = -1;
    if (cur >= 0) { lines[cur].classList.remove("active", "kara"); units(cur).forEach(e => e.classList.remove("said")); }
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
    paintKara(t);
    const d = P.dur();
    if (d && d < 1e8) {
      $("curT").textContent = fmt(t); $("durT").textContent = fmt(d);
      if (!dragging) $("seek").value = Math.round(t / d * 1000);
    }
  }, 50);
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
  const paintDone = () => { $("doneBtn").textContent = done[doneKey] ? "✅ 预习完成！（再按一次取消）" : "🎉 完成这次预习"; };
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
    if ((L.phrases || []).length) g += `<section class="card gcard"><h3>🗣 跟着说——核心句子</h3>${L.phrases.map(exRow).join("")}</section>`;
    $("pane-grammar").innerHTML = g;
  }

  // ---------- 단어장 ----------
  const vkey = "cs_vocab_" + m.date + (ex ? "_" + ex.id : "");
  const known = new Set(store.get(vkey, []));
  const groups = (L.vocab || []).map((g, gi) => ({ title: g.title, rows: g.rows.map((r, ri) => {
    const [w, py, mean, def] = r.length > 2 ? r : [r[0], "", r[1]]; // def: 중국어 풀이
    return { id: gi + "-" + ri, w, py, mean, def };
  }) }));
  const total = groups.reduce((s, g) => s + g.rows.length, 0);
  let vfilter = "all";
  $("pane-vocab").innerHTML = `<div class="vtools">
      <div class="seg" id="vseg"><button data-f="all" aria-pressed="true">全部</button><button data-f="todo" aria-pressed="false">还没记住</button><button data-f="known" aria-pressed="false">已记住</button></div>
      <label class="opts" style="margin:0"><input type="checkbox" id="optCover"> 隐藏意思</label>
      <span class="hint" id="vcount"></span>
    </div>${groups.some(g => g.rows.some(v => v.def)) ? "" : '<p class="hint nodef">想看意思，请打开右上角的“韩语翻译”。</p>'}<div id="vlist"></div><p class="hint">记住的单词只保存在这台设备上。隐藏意思以后，点单词就能看到意思。</p>`;
  function renderVocab() {
    $("vlist").innerHTML = groups.map(g => {
      const rows = g.rows.filter(v => vfilter === "all" || (vfilter === "known") === known.has(v.id));
      if (!rows.length) return "";
      return `<div class="vgroup">${groups.length > 1 ? `<h2>${esc(g.title)}</h2>` : ""}<div class="vgrid">${rows.map(v => {
        const k = known.has(v.id);
        return `<div class="vcard${k ? " known" : ""}" data-k="${v.id}">
          <div>${PYL(v.w, v.py)}<span class="w" lang="zh-CN">${ZH(v.w, v.py)}</span> ${sayBtn(v.w)}${v.def ? `<div class="m">${esc(v.def)}</div>` : ""}<div class="ko">${esc(v.mean)}</div></div>
          <div class="acts"><button class="k">${k ? "✓ 记住了" : "记住了"}</button></div></div>`;
      }).join("")}</div></div>`;
    }).join("") || '<p class="hint">没有符合的单词。</p>';
    $("vcount").textContent = `${known.size} / ${total} 已记住`;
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
        <div class="qn">第 ${qi + 1} 题</div><div class="q" lang="zh-CN">${esc(q.q)}</div>
        ${q.options.map((o, oi) => `<button class="opt" data-o="${oi}" lang="zh-CN">${esc(o)}</button>`).join("")}
        <div class="explain" hidden>${esc(q.explain || "")}</div></section>`).join("") +
      `<div class="done-box"><button class="btn" id="retry">🔄 再做一次</button></div>`;
    paintScore();
    $("retry").onclick = () => { renderQuiz(); window.scrollTo(0, 0); };
  }
  function paintScore() {
    $("score").textContent = answered === quiz.length
      ? `🎯 结果：${quiz.length} 题答对了 ${correct} 题！ ${correct === quiz.length ? "太棒了！🎉" : correct >= quiz.length * 0.7 ? "很好！👏" : "加油！再试一次吧 💪"}`
      : `${answered} / ${quiz.length} 已完成 · 答对 ${correct} 题`;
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

  // ---------- 토론 (그 주에 영상을 보고 이야기할 주제 · 고른 이유) ----------
  if (hasTalk) {
    const D = L.discussion;
    $("pane-talk").innerHTML = `<section class="card gcard talk"><h3>💬 ${esc(D.title || "本周讨论话题")}</h3>
        ${D.intro ? `<p class="lead">${esc(D.intro)}</p>` : ""}</section>` +
      D.topics.map((q, i) => `<section class="tq">
        <div class="tq-n">话题 ${i + 1}</div>
        ${PYL(q.zh, q.py)}<div class="tq-q es" lang="zh-CN">${ZH(q.zh, q.py)} ${sayBtn(q.zh)}</div>
        <div class="ko">${esc(q.ko)}</div>
        ${q.t != null ? `<button class="tq-play" data-t="${q.t}">▶ 相关片段：从 ${fmt(q.t)} 开始听</button>` : ""}
        ${q.why ? `<div class="tip why"><b>🎯 为什么选这个话题</b><br>${esc(q.why)}</div>` : ""}
        ${(q.hints || []).length ? `<div class="tq-hl">💡 可以这样说</div>${q.hints.map(exRow).join("")}` : ""}
      </section>`).join("");
    $("pane-talk").addEventListener("click", e => {
      const b = e.target.closest(".tq-play"); if (!b) return;
      history.replaceState(null, "", "#listen"); showTab("listen");
      const i = Math.max(0, idxAt(+b.dataset.t));
      loopIdx = i; setActive(i); lines[i].scrollIntoView({ block: "center" }); seekPlay(T[i]);
    });
  }

  // 홈의 「토론 주제」(#talk)·「예습하기」(#listen) 링크로 바로 열려요 (예전 #book 링크는 토론 탭으로)
  if (location.hash === "#book") history.replaceState(null, "", hasTalk ? "#talk" : "#listen");
  showTab(location.hash.slice(1));
})();
