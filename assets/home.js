(async () => {
  const { lab, esc, todayKST, fmtDate, daysBetween, isUpcoming, load } = CS;
  const app = document.getElementById("app");
  let data;
  try { data = await load(); } catch (e) { app.innerHTML = '<p class="hint">聚会信息加载失败，请刷新页面。</p>'; return; }
  const plan = await fetch("plan.json", { cache: "no-cache" }).then(r => r.json()).catch(() => null);
  // 학습 순서: 1주차 = plan.start, 매주 같은 요일 (주차에 "date"가 있으면 그 날짜)
  const addDays = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
  const weeks = plan ? plan.stages.flatMap((st, si) => st.weeks.map(w => ({ ...w, si, date: w.date || addDays(plan.start, 7 * (w.week - 1)) }))) : [];
  const D = data.defaults, today = todayKST();
  document.getElementById("tagline").textContent = `${D.day} ${D.time} · ${D.place}`;

  const list = data.meetings;
  const next = list.find(m => isUpcoming(m.date, today));
  const link = m => `meeting.html?d=${m.date}`;
  // 장소 안내(기본값 defaults.placeNote)와 매주 진행 방식(defaults.format)
  const note = t => t ? `<br><span class="hint">${esc(t)}</span>` : "";
  const flow = D.format ? `<dt>📋 流程</dt><dd>${D.format.map(esc).join("<br>")}</dd>` : "";
  let html = "";

  if (next) {
    const n = daysBetween(today, next.date);
    const dday = n === 0 ? esc(next.time || D.time) : `还有 ${n} 天`;
    html += `<section class="card notice">
      <div class="top"><span class="chip red">📢 ${n === 0 ? "今天聚会" : "下次聚会通知"}</span><span class="dday">${dday}</span></div>
      <div class="chip yel">${esc(lab(next))} · ${esc(next.level || "HSK 1")}</div>
      <h2>${esc(next.emoji || "")} ${esc(next.title)}</h2>
      <div class="es" lang="zh-CN">${esc(next.es || "")}</div>
      <dl class="info">
        <dt>📅 时间</dt><dd>${fmtDate(next.date)} ${esc(next.time || D.time)}</dd>
        <dt>📍 地点</dt><dd>${(next.mapUrl || D.mapUrl) ? `<a href="${esc(next.mapUrl || D.mapUrl)}" target="_blank" rel="noopener">${esc(next.place || D.place)}</a>` : esc(next.place || D.place)}${note(next.place ? next.placeNote : D.placeNote)}</dd>
        ${flow}<dt>🎒 准备</dt><dd>${esc(next.bring || D.bring)}</dd>
      </dl>
      ${next.tags ? `<div class="chips">${next.tags.map(t => `<span class="chip">${esc(t)}</span>`).join("")}</div>` : ""}
      ${next.greeting ? `<div class="msg greet">${next.greeting.map(p => `<p>${esc(p)}</p>`).join("")}</div>` : ""}
      ${next.notice ? `<div class="msg">${esc(next.notice)}</div>` : ""}
      ${next.topics ? `<b style="font-size:14px">这次聚会的内容</b><ul class="topics">${next.topics.map(t => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}
      ${next.extras && next.extras.length ? `<b style="font-size:14px;display:block;margin-top:14px">补充资料</b><div class="extras">${next.extras.map((e, i) => `<a href="${link(next)}&x=${encodeURIComponent(e.id)}">
          <span class="em">${esc(e.emoji || "📎")}</span><span><span class="d">资料 ${i + 2}${e.channel ? " · " + esc(e.channel) : ""}${e.duration ? " · " + esc(e.duration) : ""}</span><br>
          <span class="t">${esc(e.title)}</span><br><span class="d">${esc(e.es || "")}</span></span></a>`).join("")}</div>` : ""}
      ${next.noPage ? "" : `<div class="btns">
        <a class="btn primary" href="${link(next)}#listen">🎧 开始预习</a>
        <a class="btn" href="${link(next)}#talk">💬 看讨论话题</a>
        ${next.script ? `<a class="btn" href="meetings/${next.date}/${esc(next.script)}" target="_blank" rel="noopener">📄 PDF</a>` : ""}
      </div>`}
    </section>`;
  } else {
    const pw = weeks.find(w => isUpcoming(w.date, today));
    html += `<section class="card notice"><div class="top"><span class="chip red">📢 下次聚会</span>${pw ? `<span class="dday">还有 ${daysBetween(today, pw.date)} 天</span>` : ""}</div>
      ${pw ? `<div class="chip yel">第${pw.week}周 · ${esc(pw.level || "HSK 1")}</div><h2>${esc(pw.emoji)} ${esc(pw.title)}</h2>
        <div class="msg">${fmtDate(pw.date)}的聚会按照进度表聊这个话题。详细资料很快会上传，可以先听听<a href="https://www.youtube.com/watch?v=${esc(pw.youtube)}" target="_blank" rel="noopener">YouTube 视频</a>！</div>`
      : `<h2>下次聚会的内容很快会通知</h2>`}
      <dl class="info"><dt>📅 时间</dt><dd>${pw ? fmtDate(pw.date) : esc(D.day)} ${esc(D.time)}</dd>
      <dt>📍 地点</dt><dd>${D.mapUrl ? `<a href="${esc(D.mapUrl)}" target="_blank" rel="noopener">${esc(D.place)}</a>` : esc(D.place)}${note(D.placeNote)}</dd>
      ${flow}<dt>🎒 准备</dt><dd>${esc(D.bring)}</dd></dl></section>`;
  }

  html += "<!--plan-->";

  const item = (m, chip) => `<a class="item" href="${m.noPage ? "#app" : link(m)}">
      <div class="em">${esc(m.emoji || "📗")}</div>
      <div><div class="d">${fmtDate(m.date)} · ${esc(lab(m))} ${chip}</div>
      <div class="t">${esc(m.title)}</div><div class="d">${esc(m.es || "")}${m.extras && m.extras.length ? ` · 📎 补充资料 ${m.extras.length} 份` : ""}</div></div>
      <div class="go">›</div></a>`;
  const upcoming = list.filter(m => isUpcoming(m.date, today) && m !== next);
  const past = list.filter(m => !isUpcoming(m.date, today)).reverse();
  if (upcoming.length) html += `<h3 class="sec">即将举行的聚会</h3><div class="list">${upcoming.map(m => item(m, '<span class="chip">预定</span>')).join("")}</div>`;
  if (next) html += `<h3 class="sec">${past.length ? "全部聚会资料" : "聚会资料"}</h3><div class="list">${item(next, `<span class="chip red">${next.date === today ? "今天" : "下次"}</span>`)}${past.map(m => item(m, '<span class="chip gray">已结束</span>')).join("")}</div>`;
  else html += `<h3 class="sec">往期聚会资料</h3><div class="list">${past.map(m => item(m, '<span class="chip gray">已结束</span>')).join("")}</div>`;

  // ---------- 학습 순서 (공지 카드 바로 아래) ----------
  let planHtml = "";
  if (weeks.length) {
    const done = weeks.filter(w => !isUpcoming(w.date, today)).length;
    const curW = weeks[done];
    const mByDate = Object.fromEntries(list.map(m => [m.date, m]));
    planHtml = `<h3 class="sec">📚 ${esc(plan.title)} · 共${weeks.length}周</h3>
    <section class="card plan">
      <p class="pnote">${esc(plan.note)}</p>
      <div class="pbar" role="progressbar" aria-valuemin="0" aria-valuemax="${weeks.length}" aria-valuenow="${done}"><i style="width:${(done / weeks.length * 100).toFixed(1)}%"></i></div>
      <div class="pstat">${done} / ${weeks.length} 周完成${curW ? (done === 0 ? ` · 第一次讨论会：<b>${fmtDate(curW.date)} ${esc(curW.title)}</b>` : ` · 本周：<b>第${curW.week}周 ${esc(curW.title)}</b>`) : " · 🎉 全部完成！"}</div>
      ${plan.stages.map((st, si) => {
        const ws = weeks.filter(w => w.si === si);
        const open = curW ? curW.si === si : si === plan.stages.length - 1;
        const nDone = ws.filter(w => !isUpcoming(w.date, today)).length;
        return `<details class="stage"${open ? " open" : ""}><summary><span>${esc(st.title)}</span><span class="sc">${nDone === ws.length ? "✅" : `${nDone}/${ws.length}`}</span></summary>
          ${ws.map(w => {
            const st2 = w === curW ? "cur" : isUpcoming(w.date, today) ? "" : "done";
            const m = mByDate[w.date];
            const href = m ? `meeting.html?d=${w.date}` : `https://www.youtube.com/watch?v=${esc(w.youtube)}`;
            return `<a class="wk ${st2}" href="${href}"${m ? "" : ' target="_blank" rel="noopener"'}>
              <span class="n">第${w.week}周</span><span class="em">${esc(w.emoji)}</span>
              <span class="b"><span class="t">${esc(w.title)}</span><span class="d">${fmtDate(w.date)}${w.duration ? " · " + esc(w.duration) : ""}${m ? " · 📘 资料" : " · ▶ YouTube"}${w.tip ? " · " + esc(w.tip) : ""}</span></span>
              <span class="st">${st2 === "done" ? "✓" : st2 === "cur" ? "本周" : ""}</span></a>`;
          }).join("")}</details>`;
      }).join("")}
      <a class="btn plist" href="${esc(plan.playlist)}" target="_blank" rel="noopener">${esc(plan.playlistLabel || "▶ 查看 YouTube 播放列表")}</a>
    </section>`;
  }

  app.innerHTML = html.replace("<!--plan-->", planHtml);
  document.getElementById("foot").innerHTML =
    `视频来源：${plan && plan.sourceUrl ? `<a href="${esc(plan.sourceUrl)}" target="_blank" rel="noopener">${esc(plan.source)}</a> · ` : ""}<a href="${esc(data.site.sourceUrl)}" target="_blank" rel="noopener">${esc(data.site.source)}</a><br>
     拼音、翻译和讨论话题是为学习会制作的学习资料。`;
})();
