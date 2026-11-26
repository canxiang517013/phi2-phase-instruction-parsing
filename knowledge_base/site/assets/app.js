/* Offline knowledge base for the phase-aware LLM × UAV swarm project.
   No external dependencies; data is loaded from ../data/*.json via serve.py. */
const DATA_FILES = ["project", "timeline", "papers", "learning", "graph", "stages"];
const COLORS = {
  claim: "#0f766e", experiment: "#2563eb", paper: "#7c3aed",
  issue: "#b42318", module: "#b45309"
};
const TYPE_LABEL = { claim: "主张", experiment: "实验", paper: "论文", issue: "问题", module: "模块" };
const VIEWER = "viewer.html?p=";
const viewerUrl = (path) => VIEWER + encodeURIComponent(String(path).replaceAll("\\", "/"));
const state = {
  data: null, view: "dashboard",
  timelineFilter: "all", expBlock: "all", expStatus: "all",
  paperKind: "all", paperQuery: "", graphTypes: new Set(Object.keys(COLORS))
};

const $ = (sel) => document.querySelector(sel);
const el = (tag, cls, html) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (html !== undefined) n.innerHTML = html;
  return n;
};
const esc = (s) => String(s == null ? "" : s)
  .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;").replaceAll("'", "&#39;");

async function loadData() {
  const out = {};
  for (const name of DATA_FILES) {
    const res = await fetch(`../data/${name}.json`, { cache: "no-store" });
    if (!res.ok) throw new Error(`${name}.json: ${res.status}`);
    out[name] = await res.json();
  }
  return out;
}

function statusClass(status) {
  const s = String(status || "");
  if (s.includes("撤回") || s.includes("retract")) return "retracted";
  if (s.includes("pilot") || s.includes("不可引用") || s.includes("not-integrated")) return "pilot";
  if (s.includes("历史") || s.includes("history")) return "history";
  return "current";
}

function statusGroup(status) {
  const s = String(status || "");
  if (s.startsWith("complete") || s === "training-done") return "complete";
  if (s === "pilot" || s === "not-integrated") return "pilot";
  if (s === "partial") return "partial";
  if (s === "retracted") return "retracted";
  return "other";
}
const STATUS_LABEL = { complete: "完整", pilot: "pilot", partial: "部分", retracted: "已撤回", other: "其他" };

function claimTag(claim) {
  if (claim.status === "main") return '<span class="tag main">主贡献</span>';
  if (claim.status === "main-downgraded") return '<span class="tag downgraded">主贡献 · 已降级</span>';
  if (claim.status === "boundary") return '<span class="tag boundary">边界</span>';
  return `<span class="tag">${esc(claim.status)}</span>`;
}

/* ---------------- Dashboard ---------------- */
function acceptanceChart() {
  const data = [
    { name: "Q5", v: 50.8, color: "#0f766e" },
    { name: "Q4", v: 53.4, color: "#2563eb" },
    { name: "Qwen 0.5B", v: 19.3, color: "#b42318" }
  ];
  const W = 520, H = 170, pad = 34, bw = 72, gap = 54;
  const max = 60;
  const bars = data.map((d, i) => {
    const x = pad + i * (bw + gap);
    const h = (d.v / max) * (H - 58);
    const y = H - 32 - h;
    return `<g>
      <rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="6" fill="${d.color}" opacity=".88"/>
      <text x="${x + bw / 2}" y="${y - 7}" text-anchor="middle" font-size="12" fill="#344054">${d.v}%</text>
      <text x="${x + bw / 2}" y="${H - 12}" text-anchor="middle" font-size="11" fill="#667085">${d.name}</text>
    </g>`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" class="mini-chart" role="img" aria-label="P0-4 command acceptance">
    <line x1="${pad}" y1="${H - 32}" x2="${W - 10}" y2="${H - 32}" stroke="#e4e7ec"/>
    ${bars}
  </svg>`;
}

function completedWeeks() {
  let n = 0;
  for (let i = 0; i <= 8; i++) if (localStorage.getItem(`kb-week-${i}`)) n++;
  return n;
}

function renderDashboard() {
  const p = state.data.project;
  const claims = p.claims.map(c => `
    <article class="card claim ${esc(c.id)}">
      <h3>${esc(c.id)} · ${esc(c.title)} ${claimTag(c)}</h3>
      <p>${esc(c.summary)}</p>
      <p class="muted"><b>证据</b>：${esc(c.evidence)}</p>
      <p class="muted"><b>弱点</b>：${esc(c.weakness)}</p>
    </article>`).join("");
  const sevClass = (s) => s === "high" ? "sev-high" : s === "medium" ? "sev-med" : "sev-low";
  const issues = p.issues.slice(0, 6).map(i => `
    <tr data-issue="${esc(i.id)}" style="cursor:pointer">
      <td><b>${esc(i.id)}</b></td><td>${esc(i.title)}</td>
      <td><span class="sev ${sevClass(i.severity)}">${esc(i.severity)}</span></td>
      <td>${esc(i.next)}</td></tr>`).join("");
  const stats = [
    ["Q4 − Q8（phase）", "−0.17 ± 1.89 pp", "服务器 3 seeds；0/3 显著；basic ≥97.9%"],
    ["旧 Q4 悬崖", "−16.5 pp", "单产物，不可复现；同 adapter 复量化 −6.0 pp"],
    ["3D 10-seed", "50/50 成功", "80 项 Holm 0；F10 p_holm=0.210，只作边界"]
  ].map(([k, v, n]) => `<div class="card stat"><p class="muted">${esc(k)}</p><h3>${esc(v)}</h3><p class="muted">${esc(n)}</p></div>`).join("");
  const done = completedWeeks();

  $("#view-dashboard").innerHTML = `
    <section class="hero card">
      <div class="hero-main">
        <p class="kicker">PROJECT KNOWLEDGE BASE</p>
        <h2>${esc(p.meta.project)}</h2>
        <p class="hero-sub">长态势 → 10-token 相位 → 端侧 SLM → 安全层/PhaseLink → MAPPO/PX4</p>
        <div class="hero-tags">
          <span class="tag main">目标刊 · ${esc(p.meta.target_journal)}</span>
          <span class="tag">A/B/C 主贡献</span>
          <span class="tag boundary">D 边界</span>
          <span class="tag">截至 ${esc(p.meta.as_of)}</span>
        </div>
      </div>
      <div class="hero-side">
        <div class="learn-ring" style="--p:${Math.round(done / 9 * 100)}%">
          <div><b>${done}/9</b><span>学习阶段</span></div>
        </div>
        <a class="ghost" href="#learning">继续学习 →</a>
      </div>
    </section>

    <div class="grid three">${stats}</div>

    <div class="grid two">
      <div class="card">
        <p class="kicker">OFFLINE → CLOSED LOOP</p>
        <h3>P0-4 命令接受率</h3>
        ${acceptanceChart()}
        <p class="muted">Q5 50.8% vs Q4 53.4%（McNemar p=0.678）；Qwen 19.3%（p=3.0e-9）。Q4 没有可检测的闭环退化。</p>
      </div>
      <div class="card">
        <p class="kicker">NOW</p>
        <h3>现在能写 / 不能写</h3>
        <p>✅ 相位协议因果链；2.7B 上 Q4 无可检测代价；安全层兜住模型错误。</p>
        <p>⛔ Q4 悬崖；3D 优势；3v3 已验证；实机/SOTA。</p>
        <p class="muted">单一数字源：<code>${esc(p.meta.single_source_of_truth)}</code></p>
        <p class="muted">文档入口：
          <a href="${viewerUrl('/knowledge_base/content/01_project_overview.md')}">项目总览</a> ·
          <a href="${viewerUrl('/knowledge_base/content/02_timeline.md')}">时间线</a> ·
          <a href="${viewerUrl('/docs/01_实验基座_20261027.md')}">实验基座</a> ·
          <a href="${viewerUrl('/archive/deprecation_list.md')}">归档清单</a>
        </p>
      </div>
    </div>

    <h3 class="section-title">四条主张</h3>
    <div class="grid two">${claims}</div>

    <h3 class="section-title">未解决问题（前 6）</h3>
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>问题</th><th>严重度</th><th>建议</th></tr></thead>
      <tbody>${issues}</tbody>
    </table></div>`;
  document.querySelectorAll("[data-issue]").forEach(tr => tr.onclick = () => {
    const i = p.issues.find(x => x.id === tr.dataset.issue);
    openDetail(`<h3>${esc(i.id)} · ${esc(i.title)}</h3>
      <p><b>严重度</b>：${esc(i.severity)}</p>
      <p><b>证据</b>：${esc(i.evidence)}</p>
      <p><b>下一步</b>：${esc(i.next)}</p>`);
  });
}

/* ---------------- Timeline ---------------- */
function renderTimeline() {
  const t = state.data.timeline;
  const filters = [["all", "全部"], ["current", "现行"], ["history", "历史"], ["retracted", "已撤回"], ["pilot", "pilot"]];
  const chips = filters.map(([k, label]) => `<button class="chip ${state.timelineFilter === k ? "active" : ""}" data-tl="${k}">${label}</button>`).join("");
  const events = t.events.filter(e => state.timelineFilter === "all" || statusClass(e.status) === state.timelineFilter);
  const timeline = events.map(e => `
    <div class="tl-item ${statusClass(e.status)}">
      <div class="tl-date">${esc(e.date)} · ${esc(e.status)}</div>
      <div class="tl-title">${esc(e.title)}</div>
      <div class="tl-body">
        <p><b>目标</b>：${esc(e.goal)}</p>
        <p><b>工作</b>：${esc(e.work)}</p>
        <p><b>问题</b>：${esc(e.problem)}</p>
        <p><b>措施</b>：${esc(e.measure)}</p>
        <p><b>结果</b>：${esc(e.result)}</p>
        <p class="muted">证据：<code>${esc(e.evidence)}</code></p>
      </div>
    </div>`).join("");
  const turning = t.turning_points.map(p => `
    <div class="turning">
      <h4>${esc(p.id)} · ${esc(p.title)} <span class="tag ${statusClass(p.status)}">${esc(p.status)}</span></h4>
      <p><b>原结论</b>：${esc(p.before)}</p>
      <p><b>问题</b>：${esc(p.problem)}</p>
      <p><b>措施</b>：${esc(p.measure)}</p>
      <p><b>新结论</b>：${esc(p.after)}</p>
      <p class="muted">证据：<code>${esc(p.evidence)}</code></p>
    </div>`).join("");
  $("#view-timeline").innerHTML = `
    <div class="filters">${chips}</div>
    <div class="timeline">${timeline || '<p class="muted">该筛选下没有事件。</p>'}</div>
    <h3 class="section-title">七个关键转折</h3>
    <div class="grid two">${turning}</div>`;
  document.querySelectorAll("[data-tl]").forEach(b => b.onclick = () => {
    state.timelineFilter = b.dataset.tl; renderTimeline();
  });
}

/* ---------------- Experiments ---------------- */
function renderExperiments() {
  const exps = state.data.project.experiments;
  const blocks = ["all", ...new Set(exps.map(e => e.block))];
  const statuses = ["all", "complete", "pilot", "partial", "retracted"];
  const chip = (arr, cur, attr, labels) => arr.map(v =>
    `<button class="chip ${cur === v ? "active" : ""}" ${attr}="${esc(v)}">${v === "all" ? "全部" : esc(labels ? labels[v] : v)}</button>`).join("");
  const rows = exps.filter(e =>
    (state.expBlock === "all" || e.block === state.expBlock) &&
    (state.expStatus === "all" || statusGroup(e.status) === state.expStatus)
  ).map(e => `
    <tr data-exp="${esc(e.id)}" style="cursor:pointer">
      <td><b>${esc(e.id)}</b></td><td>${esc(e.title)}</td><td>${esc(e.block)}</td>
      <td><span class="tag ${statusClass(e.status)}" title="${esc(e.status)}">${esc(STATUS_LABEL[statusGroup(e.status)] || e.status)}</span></td>
      <td>${esc(e.results)}</td>
    </tr>`).join("");
  $("#view-experiments").innerHTML = `
    <div class="filters">${chip(blocks, state.expBlock, "data-eb")}</div>
    <div class="filters">${chip(statuses, state.expStatus, "data-es", STATUS_LABEL)}</div>
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>实验</th><th>板块</th><th>状态</th><th>结果</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="5" class="muted">没有匹配项。</td></tr>'}</tbody>
    </table></div>
    <p class="muted">点击行查看代码/结果/README；完整索引：<a href="../../experiments/README.md" target="_blank">experiments/README.md</a></p>`;
  document.querySelectorAll("[data-eb]").forEach(b => b.onclick = () => { state.expBlock = b.dataset.eb; renderExperiments(); });
  document.querySelectorAll("[data-es]").forEach(b => b.onclick = () => { state.expStatus = b.dataset.es; renderExperiments(); });
  document.querySelectorAll("[data-exp]").forEach(tr => tr.onclick = () => {
    const e = exps.find(x => x.id === tr.dataset.exp);
    openDetail(`<h3>${esc(e.id)} · ${esc(e.title)}</h3>
      <dl class="kv">
        <dt>板块</dt><dd>${esc(e.block)}</dd>
        <dt>状态</dt><dd><span class="tag ${statusClass(e.status)}">${esc(e.status)}</span></dd>
        <dt>代码</dt><dd><code>${esc(e.code)}</code></dd>
        <dt>结果</dt><dd>${esc(e.results)}</dd>
      </dl>
      <p><a href="${viewerUrl('/experiments/' + e.id + '/README.md')}">打开 ${esc(e.id)} README</a> ·
      <a href="${viewerUrl('/experiments/README.md')}">实验索引</a></p>`);
  });
}

/* ---------------- Papers ---------------- */
function renderPapers() {
  const papers = state.data.papers.papers;
  const kinds = ["all", "rl", "ast", "competitor", "review", "external"];
  const chips = kinds.map(k => `<button class="chip ${state.paperKind === k ? "active" : ""}" data-pk="${k}">${k === "all" ? "全部" : k}</button>`).join("");
  const q = state.paperQuery.toLowerCase();
  const list = papers.filter(p =>
    (state.paperKind === "all" || p.kind === state.paperKind) &&
    (!q || (p.title + " " + (p.authors || "") + " " + (p.venue || "") + " " + (p.problem || "") + " " + (p.method || "")).toLowerCase().includes(q))
  ).map(p => `
    <article class="card paper" data-paper="${esc(p.id)}">
      <div class="title">${esc(p.title)}</div>
      <div class="meta">${esc(p.kind)} · ${esc(p.year || "")} · ${esc(p.venue || "")} ${p.doi ? "· DOI " + esc(p.doi) : ""} ${p.arxiv ? "· arXiv " + esc(p.arxiv) : ""}</div>
      <div class="summary">${esc(p.problem || p.core_cn || "")}</div>
    </article>`).join("");
  $("#view-papers").innerHTML = `
    <div class="filters">${chips}
      <input id="paper-q" type="search" placeholder="筛选论文…" value="${esc(state.paperQuery)}"
        style="margin-left:auto;padding:6px 10px;border:1px solid var(--line);border-radius:8px;min-width:220px">
    </div>
    <div class="grid two">${list || '<p class="muted">没有匹配项。</p>'}</div>
    <p class="muted">阅读方法/双语策略：<a href="../content/learning/M1_papers.md" target="_blank">M1 论文库</a></p>`;
  document.querySelectorAll("[data-pk]").forEach(b => b.onclick = () => { state.paperKind = b.dataset.pk; renderPapers(); });
  const inp = $("#paper-q");
  if (inp) inp.oninput = () => { state.paperQuery = inp.value; renderPapers(); inp.focus(); };
  document.querySelectorAll("[data-paper]").forEach(card => card.onclick = () => {
    const p = papers.find(x => x.id === card.dataset.paper);
    const links = [];
    if (p.doi) links.push(`<a href="https://doi.org/${esc(p.doi)}" target="_blank">DOI</a>`);
    if (p.arxiv) links.push(`<a href="https://arxiv.org/abs/${esc(p.arxiv)}" target="_blank">arXiv</a>`);
    openDetail(`<h3>${esc(p.title)}</h3>
      <p class="muted">${esc(p.authors || "")} · ${esc(p.year || "")} · ${esc(p.venue || "")}</p>
      <dl class="kv">
        <dt>类型</dt><dd>${esc(p.kind)}</dd>
        <dt>获取</dt><dd>${esc(p.access || "")} / 双语：${esc(p.bilingual || "")}</dd>
        ${p.zotero ? `<dt>Zotero</dt><dd><code>${esc(p.zotero)}</code></dd>` : ""}
        <dt>问题</dt><dd>${esc(p.problem || "")}</dd>
        <dt>方法</dt><dd>${esc(p.method || p.core_cn || "")}</dd>
        <dt>与项目</dt><dd>${esc(p.difference || p.project_link || "")}</dd>
        <dt>复现</dt><dd>${esc(p.repro || "")}</dd>
      </dl>
      <p>${links.join(" · ")}</p>
      <p class="muted">笔记：<a href="${viewerUrl('/knowledge_base/content/learning/M1_papers.md')}">M1 论文库</a> ·
      <a href="${viewerUrl('/knowledge_base/content/learning/M1_paper_notes.md')}">详细笔记</a> · 本地 PDF 在 <code>knowledge_base/papers_local/</code></p>`);
  });
}

/* ---------------- Graph ---------------- */
function renderGraph() {
  const g = state.data.graph;
  const W = 920, H = 620, CX = W / 2, CY = H / 2;
  const types = Object.keys(COLORS);
  const byType = {};
  types.forEach(t => byType[t] = g.nodes.filter(n => n.type === t));
  const positions = {};
  const ring = { claim: 70, issue: 150, module: 220, experiment: 300, paper: 390 };
  types.forEach(t => {
    const arr = byType[t];
    arr.forEach((n, i) => {
      const a = (i / Math.max(arr.length, 1)) * Math.PI * 2 + (t === "paper" ? 0.2 : 0);
      const r = ring[t] || 300;
      positions[n.id] = { x: CX + r * Math.cos(a), y: CY + r * Math.sin(a) };
    });
  });
  const visible = new Set(g.nodes.filter(n => state.graphTypes.has(n.type)).map(n => n.id));
  const edges = g.edges.filter(e => visible.has(e.source) && visible.has(e.target)).map(e => {
    const a = positions[e.source], b = positions[e.target];
    return `<line class="edge" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}"/>`;
  }).join("");
  const nodes = g.nodes.filter(n => visible.has(n.id)).map(n => {
    const p = positions[n.id];
    const r = n.type === "claim" ? 11 : n.type === "module" ? 9 : 7;
    const label = n.type === "claim" || n.type === "experiment" || n.type === "module" ? n.label : "";
    return `<g class="node" data-node="${esc(n.id)}" transform="translate(${p.x},${p.y})">
      <title>${esc(n.label)} (${TYPE_LABEL[n.type]})</title>
      <circle r="${r}" fill="${COLORS[n.type]}"/>
      ${label ? `<text x="${r + 4}" y="3">${esc(label)}</text>` : ""}
    </g>`;
  }).join("");
  const legend = types.map(t => `<div><span style="background:${COLORS[t]}"></span>${TYPE_LABEL[t]} (${byType[t].length})
    <label style="margin-left:6px"><input type="checkbox" data-gt="${t}" ${state.graphTypes.has(t) ? "checked" : ""}> 显示</label></div>`).join("");
  $("#view-graph").innerHTML = `
    <div class="graph-wrap">
      <svg id="graph-svg" viewBox="0 0 ${W} ${H}">${edges}${nodes}</svg>
      <div class="card">
        <h3>图例</h3><div class="legend">${legend}</div>
        <p class="muted">节点：主张/实验/论文/问题/学习模块；连线表示“支撑/关联”。点击节点看详情。</p>
        <p class="muted">环半径：主张 70、问题 150、模块 220、实验 300、论文 390。</p>
      </div>
    </div>`;
  document.querySelectorAll("[data-gt]").forEach(cb => cb.onchange = () => {
    if (cb.checked) state.graphTypes.add(cb.dataset.gt); else state.graphTypes.delete(cb.dataset.gt);
    renderGraph();
  });
  document.querySelectorAll("[data-node]").forEach(n => n.onclick = () => {
    const id = n.dataset.node;
    const node = g.nodes.find(x => x.id === id);
    openDetail(`<h3>${esc(node.label)}</h3><p class="muted">${TYPE_LABEL[node.type]} · ${esc(id)}</p>` + graphDetail(id, node.type));
  });
}

function graphDetail(id, type) {
  const p = state.data.project;
  if (type === "claim") {
    const c = p.claims.find(x => x.id === id);
    return c ? `<p>${esc(c.summary)}</p><p class="muted">${esc(c.evidence)}</p>` : "";
  }
  if (type === "experiment") {
    const e = p.experiments.find(x => x.id === id);
    return e ? `<p><b>${esc(e.title)}</b></p><p>${esc(e.results)}</p><p class="muted"><code>${esc(e.code)}</code></p>` : "";
  }
  if (type === "issue") {
    const i = p.issues.find(x => x.id === id);
    return i ? `<p>${esc(i.title)}（${esc(i.severity)}）</p><p>${esc(i.evidence)}</p><p class="muted">${esc(i.next)}</p>` : "";
  }
  if (type === "paper") {
    const x = state.data.papers.papers.find(y => y.id === id);
    return x ? `<p>${esc(x.title)}</p><p>${esc(x.problem || x.core_cn || "")}</p>` : "";
  }
  if (type === "module") {
    const m = state.data.learning.modules.find(y => y.id === id);
    return m ? `<p>${esc(m.summary)}</p><p><a href="${viewerUrl('/knowledge_base/' + m.file)}">打开模块</a></p>` : "";
  }
  return "";
}

/* ---------------- Learning ---------------- */
function docLink(path) {
  if (/^https?:\/\//i.test(path)) return path;
  if (!String(path).endsWith(".md")) return path.startsWith("/") ? path : "/" + path;
  return viewerUrl(path.startsWith("/") ? path : "/" + path);
}

function stageMaterialHtml(s) {
  const list = (arr, fn) => arr && arr.length ? arr.map(fn).join("") : '<p class="muted">—</p>';
  return `<h3>${esc(s.id)} · ${esc(s.title)}</h3>
    <p class="muted">${esc(s.phase)} · Week ${s.week}</p>
    <p><b>目标</b>：${esc(s.goal)}</p>
    <p><b>前置</b>：${esc((s.prerequisites || []).join("；"))}</p>
    <h4>必读论文</h4>
    ${list(s.readings, r => `<p>· <a href="${docLink(r.link)}" target="_blank">${esc(r.title)}</a><br><span class="muted">${esc(r.why)}</span></p>`)}
    <h4>项目文档</h4>
    ${list(s.docs, d => `<p>· <a href="${docLink(d.path)}">${esc(d.path.split("/").pop())}</a><br><span class="muted">${esc(d.focus)}</span></p>`)}
    <h4>代码 / 命令</h4>
    ${list(s.code, c => `<p><code>${esc(c.path)}</code></p><pre><code>${esc(c.cmd)}</code></pre><p class="muted">预期：${esc(c.expect)}</p>`)}
    <h4>核心概念</h4>
    <p>${(s.concepts || []).map(x => `<span class="tag">${esc(x)}</span>`).join("")}</p>
    <h4>练习</h4>
    <ul>${(s.exercises || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>
    <h4>验收</h4>
    <ul>${(s.acceptance || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>
    <h4>常见坑</h4>
    <ul>${(s.pitfalls || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>
    <p><b>交付物</b>：${esc(s.deliverable)}</p>`;
}

function renderLearning() {
  const l = state.data.learning;
  const stages = state.data.stages.stages;
  const done = completedWeeks();
  const modules = l.modules.map(m => `
    <details class="card">
      <summary><b>${esc(m.id)} · ${esc(m.title)}</b></summary>
      <p>${esc(m.summary)}</p>
      <p>${m.topics.map(t => `<span class="tag">${esc(t)}</span>`).join("")}</p>
      <p class="muted">练习：${m.exercises.map(esc).join("；")}</p>
      <p><a href="${docLink('/knowledge_base/' + m.file)}">打开学习材料</a></p>
    </details>`).join("");
  const cards = stages.map(s => {
    const key = `kb-week-${s.week}`;
    const checked = localStorage.getItem(key) ? "checked" : "";
    return `<article class="card stage ${checked ? "done" : ""}" data-stage="${esc(s.id)}">
      <div class="stage-head">
        <div><span class="stage-week">W${s.week}</span> <b>${esc(s.title)}</b></div>
        <label class="stage-check" onclick="event.stopPropagation()">
          <input type="checkbox" data-week="${s.week}" ${checked}> 完成
        </label>
      </div>
      <p class="muted">${esc(s.phase)} · ${esc(s.goal)}</p>
      <div class="stage-counts">
        <span>${(s.readings || []).length} 篇论文</span>
        <span>${(s.docs || []).length} 份文档</span>
        <span>${(s.code || []).length} 个代码</span>
        <span>${(s.exercises || []).length} 道练习</span>
      </div>
      <button class="stage-open" data-open="${esc(s.id)}">查看材料包 →</button>
    </article>`;
  }).join("");
  $("#view-learning").innerHTML = `
    <div class="card learn-head">
      <div>
        <p class="kicker">LEARNING PATH</p>
        <h3>8 周 + 入门周：从 RL 基础到论文写作</h3>
        <p class="muted">每个阶段是一份可执行材料包：论文 + 项目文档 + 代码命令 + 概念 + 练习 + 验收 + 常见坑。</p>
      </div>
      <div class="learn-progress"><b>${done}/9</b><span>完成</span></div>
    </div>
    <h3 class="section-title">阶段材料包</h3>
    <div class="grid three stage-grid">${cards}</div>
    <h3 class="section-title">五个学习模块</h3>
    <div class="grid two">${modules}</div>`;
  document.querySelectorAll("[data-week]").forEach(cb => cb.onchange = () => {
    const key = `kb-week-${cb.dataset.week}`;
    if (cb.checked) localStorage.setItem(key, "1"); else localStorage.removeItem(key);
    cb.closest(".stage").classList.toggle("done", cb.checked);
    renderLearning();
  });
  document.querySelectorAll("[data-open]").forEach(btn => btn.onclick = (e) => {
    e.stopPropagation();
    const s = stages.find(x => x.id === btn.dataset.open);
    openDetail(stageMaterialHtml(s));
  });
  document.querySelectorAll("[data-stage]").forEach(card => card.onclick = () => {
    const s = stages.find(x => x.id === card.dataset.stage);
    openDetail(stageMaterialHtml(s));
  });
}

/* ---------------- Detail panel ---------------- */
function ensureDetail() {
  let d = $("#detail");
  if (!d) {
    d = el("aside", "detail"); d.id = "detail";
    d.innerHTML = '<button class="close" onclick="document.getElementById(\'detail\').classList.remove(\'open\')">关闭</button><div id="detail-body"></div>';
    document.body.appendChild(d);
  }
  return d;
}
function openDetail(html) {
  const d = ensureDetail();
  $("#detail-body").innerHTML = html;
  d.classList.add("open");
}

/* ---------------- Search ---------------- */
function searchAll(q) {
  const s = q.trim().toLowerCase();
  if (!s) return [];
  const out = [];
  const add = (type, title, text, action, id) => {
    if ((title + " " + text).toLowerCase().includes(s)) out.push({ type, title, text, action, id });
  };
  state.data.project.claims.forEach(c => add("claim", `${c.id} ${c.title}`, c.summary + " " + c.evidence, "dashboard", c.id));
  state.data.project.experiments.forEach(e => add("experiment", `${e.id} ${e.title}`, e.results + " " + e.code, "experiments", e.id));
  state.data.project.issues.forEach(i => add("issue", `${i.id} ${i.title}`, i.evidence + " " + i.next, "dashboard", i.id));
  state.data.papers.papers.forEach(p => add("paper", p.title, (p.problem || "") + " " + (p.method || "") + " " + (p.difference || ""), "papers", p.id));
  state.data.timeline.events.forEach(e => add("timeline", `${e.date} ${e.title}`, e.work + " " + e.result, "timeline", e.id));
  state.data.timeline.turning_points.forEach(p => add("timeline", `${p.id} ${p.title}`, p.before + " " + p.after, "timeline", p.id));
  state.data.learning.modules.forEach(m => add("module", `${m.id} ${m.title}`, m.summary + " " + m.topics.join(" "), "learning", m.id));
  return out.slice(0, 24);
}
function renderSearch(q) {
  const box = $("#search-results");
  if (!box) return;
  const res = searchAll(q);
  if (!q.trim()) { box.classList.add("hidden"); box.innerHTML = ""; return; }
  box.classList.remove("hidden");
  box.innerHTML = `<div class="card"><h3>搜索：${esc(q)} <span class="muted">(${res.length})</span></h3>` +
    (res.length ? res.map(r => `<div class="result" data-r-type="${esc(r.type)}" data-r-id="${esc(r.id)}">
      <div class="r-type">${esc(r.type)}</div><div class="r-title">${esc(r.title)}</div>
      <div class="muted">${esc(r.text).slice(0, 140)}</div></div>`).join("") : '<p class="muted">没有匹配项。</p>') + "</div>";
  document.querySelectorAll(".result").forEach(x => x.onclick = () => {
    const t = x.dataset.rType, id = x.dataset.rId;
    if (t === "paper") { go("papers"); setTimeout(() => document.querySelector(`[data-paper="${id}"]`)?.click(), 50); }
    else if (t === "experiment") { go("experiments"); setTimeout(() => document.querySelector(`[data-exp="${id}"]`)?.click(), 50); }
    else if (t === "module") go("learning");
    else if (t === "timeline") go("timeline");
    else { go("dashboard"); openDetail(searchDetail(t, id)); }
    $("#search").value = ""; box.classList.add("hidden");
  });
}
function searchDetail(type, id) {
  const p = state.data.project;
  if (type === "claim") { const c = p.claims.find(x => x.id === id); return `<h3>${esc(c.id)} · ${esc(c.title)}</h3><p>${esc(c.summary)}</p><p class="muted">${esc(c.evidence)}</p>`; }
  if (type === "issue") { const i = p.issues.find(x => x.id === id); return `<h3>${esc(i.id)} · ${esc(i.title)}</h3><p>${esc(i.evidence)}</p><p class="muted">${esc(i.next)}</p>`; }
  return "";
}

/* ---------------- Navigation ---------------- */
const VIEW_TITLE = { dashboard: "总览", timeline: "时间线", experiments: "实验", papers: "论文", graph: "知识图谱", learning: "学习路径" };
function go(view) {
  state.view = view;
  document.querySelectorAll(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.view === view));
  document.querySelectorAll(".view").forEach(v => v.classList.add("hidden"));
  const target = $(`#view-${view}`);
  if (target) target.classList.remove("hidden");
  $("#view-title").textContent = VIEW_TITLE[view] || view;
  location.hash = view;
  const box = $("#search-results");
  if (box) box.classList.add("hidden");
}

async function init() {
  document.querySelectorAll(".nav-item").forEach(b => b.onclick = () => go(b.dataset.view));
  // Any remaining raw .md link opens the server-rendered reader.
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest('a[href$=".md"]');
    if (!a) return;
    const href = a.getAttribute("href") || "";
    if (href.startsWith("viewer.html") || href.includes("?p=")) return;
    const abs = new URL(href, location.href);
    e.preventDefault();
    location.href = viewerUrl(abs.pathname);
  });
  const search = $("#search");
  search.addEventListener("input", () => renderSearch(search.value));
  window.addEventListener("hashchange", () => {
    const v = location.hash.replace("#", "");
    if (VIEW_TITLE[v] && v !== state.view) go(v);
  });
  try {
    state.data = await loadData();
    $("#data-status").textContent = `已加载 · ${DATA_FILES.length} 个数据集`;
    $("#data-status").classList.remove("bad");
  } catch (e) {
    $("#data-status").textContent = "数据加载失败";
    $("#data-status").classList.add("bad");
    $("#file-banner").classList.remove("hidden");
    return;
  }
  const box = el("section", "view"); box.id = "search-results"; box.className = "view hidden";
  $("main").insertBefore(box, $("#view-dashboard"));
  renderDashboard(); renderTimeline(); renderExperiments(); renderPapers(); renderGraph(); renderLearning();
  const initial = location.hash.replace("#", "") || "dashboard";
  go(VIEW_TITLE[initial] ? initial : "dashboard");
}

init();
