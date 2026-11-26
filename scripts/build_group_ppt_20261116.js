const pptxgen = require("pptxgenjs");
const path = require("path");

const W = 13.33, H = 7.5, M = 0.55;
const NAVY = "0B2545", BLUE = "1D4E89", LIGHT = "F4F7FB", ACCENT = "F08A24", TEXT = "1F2937", MUTED = "667085", WHITE = "FFFFFF", GREEN = "2E7D32", RED = "C62828";
const FONT = "Microsoft YaHei";
const TITLE_FONT = "Microsoft YaHei";

function bg(slide, color = WHITE) { slide.background = { color }; }

function titleBar(slide, title, subtitle = "", light = true) {
  slide.addText(title, {
    x: M, y: 0.38, w: W - M * 2, h: 0.6, fontSize: 26, bold: true,
    color: light ? NAVY : WHITE, fontFace: TITLE_FONT, margin: 0
  });
  if (subtitle) slide.addText(subtitle, {
    x: M, y: 0.95, w: W - M * 2, h: 0.4, fontSize: 14,
    color: light ? MUTED : "D9E2EC", fontFace: FONT, margin: 0
  });
}

function pageFoot(slide, num) {
  slide.addText(`江苏科技大学 · 2026-11 第 2 周组会`, {
    x: M, y: H - 0.45, w: 4.5, h: 0.3, fontSize: 10, color: MUTED, fontFace: FONT, margin: 0
  });
  slide.addText(String(num).padStart(2, "0"), {
    x: W - 1.0, y: H - 0.45, w: 0.5, h: 0.3, fontSize: 10, color: MUTED, align: "right", fontFace: FONT, margin: 0
  });
}

function card(slide, x, y, w, h, opts = {}) {
  slide.addShape("roundRect", {
    x, y, w, h, rectRadius: 0.08,
    fill: { color: opts.fill || LIGHT }, line: { color: opts.line || "E2E8F0", width: 0.75 },
    shadow: { type: "outer", color: "94A3B8", opacity: 0.15, blur: 5, offset: 1, angle: 90 }
  });
}

function statCard(slide, x, y, w, h, value, label, sublabel, color = BLUE) {
  card(slide, x, y, w, h, { fill: WHITE });
  slide.addText(value, { x: x + 0.2, y: y + 0.18, w: w - 0.4, h: h * 0.42, fontSize: 30, bold: true, color, fontFace: FONT, margin: 0 });
  slide.addText(label, { x: x + 0.2, y: y + h * 0.55, w: w - 0.4, h: 0.3, fontSize: 13, bold: true, color: TEXT, fontFace: FONT, margin: 0 });
  slide.addText(sublabel, { x: x + 0.2, y: y + h * 0.72, w: w - 0.4, h: h * 0.28, fontSize: 11, color: MUTED, fontFace: FONT, margin: 0 });
}

function bulletList(slide, items, x, y, w, h, opts = {}) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: { code: "2022", indent: 12 }, breakLine: true } })), {
    x, y, w, h, fontSize: opts.fontSize || 13, color: opts.color || TEXT, fontFace: FONT,
    paraSpaceAfter: opts.spaceAfter || 8, margin: 0, align: "left", valign: "top"
  });
}

function arrow(slide, x1, y1, x2, y2, color = BLUE, width = 1.8) {
  slide.addShape("line", { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color, width, endArrowType: "triangle" } });
}

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "舒毓川";
pres.title = "端侧 SLM 多无人机任务指令安全修复";

// 1 Cover
let s = pres.addSlide();
bg(s, NAVY);
s.addText("端侧 SLM 多无人机任务指令安全修复", { x: 0.9, y: 2.25, w: 11.5, h: 0.9, fontSize: 34, bold: true, color: WHITE, fontFace: TITLE_FONT, margin: 0 });
s.addText("A / B / C 三方向最小实验与主线收敛", { x: 0.9, y: 3.15, w: 11.5, h: 0.5, fontSize: 17, color: "CBD5E1", fontFace: FONT, margin: 0 });
s.addText("汇报人：舒毓川", { x: 0.9, y: 4.25, w: 5, h: 0.4, fontSize: 14, color: "E2E8F0", fontFace: FONT, margin: 0 });
s.addText("时间：2026-11-09 — 2026-11-13", { x: 0.9, y: 4.65, w: 6, h: 0.4, fontSize: 14, color: "E2E8F0", fontFace: FONT, margin: 0 });
s.addText("江苏科技大学 · 组会汇报", { x: 7.5, y: 6.7, w: 5.0, h: 0.35, fontSize: 12, color: "94A3B8", align: "right", fontFace: FONT, margin: 0 });
s.addNotes("开场：本周完成了三方向最小验证，核心结论是 A 方向强 GO，B/C 并入 A。");

// 2 One-page conclusion
s = pres.addSlide(); bg(s);
titleBar(s, "一句话结论", "从三方向并行，收敛到 SafePlan-UAV 主线");
statCard(s, 0.7, 1.5, 3.7, 2.3, "165 / 165", "A 方向 v0.1 修复成功率", "unsafe execution 51 → 0", ACCENT);
statCard(s, 4.8, 1.5, 3.7, 2.3, "265 条", "A 方向 v0.2 数据集", "train 219 / heldout 46", BLUE);
statCard(s, 8.9, 1.5, 3.7, 2.3, "180 集", "B 方向 factorial 实验", "delay / loss 剂量单调", BLUE);
card(s, 0.7, 4.2, 11.9, 2.2, { fill: LIGHT });
s.addText("结论：SafePlan-UAV 确定为主线", { x: 1.0, y: 4.45, w: 10.5, h: 0.45, fontSize: 18, bold: true, color: NAVY, fontFace: TITLE_FONT, margin: 0 });
s.addText("A 方向已具备数据、validator、repair operator 与评估闭环；B 方向通信扰动与 C 方向任务分配分别并入 A，作为通信上下文与多机安全场景。", { x: 1.0, y: 4.95, w: 11.2, h: 0.8, fontSize: 13, color: TEXT, fontFace: FONT, margin: 0 });
pageFoot(s, 2); s.addNotes("先给结论，再讲证据。A 是主线，B/C 是场景。");

// 3 Weekly timeline
s = pres.addSlide(); bg(s);
titleBar(s, "本周工作总览", "从数据构建到方向决策的 5 天推进");
const days = [
  ["11/09", "A 方向 v0.1", "165 条数据 + 6 类 repair operator"],
  ["11/10", "A before/after", "165/165 修复成功；B 方向 50 集"],
  ["11/11", "B factorial", "180 集同速度通信扰动；C 方向 smoke"],
  ["11/12", "A v0.2 + C 40", "265 条数据；4 方法 40 集"],
  ["11/13", "方向定稿", "两篇文献定稿 + A/B/C 决策 + 下周计划"]
];
let x0 = 0.75, gap = 2.45;
days.forEach((d, i) => {
  const x = x0 + i * gap;
  s.addShape("ellipse", { x: x + 0.75, y: 1.65, w: 0.65, h: 0.65, fill: { color: i === 4 ? ACCENT : BLUE }, line: { color: WHITE, width: 1.5 } });
  s.addText(String(i + 1), { x: x + 0.75, y: 1.65, w: 0.65, h: 0.65, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: FONT, margin: 0 });
  if (i < days.length - 1) arrow(s, x + 1.55, 1.97, x + gap + 0.55, 1.97, "CBD5E1", 1.2);
  s.addText(d[0], { x, y: 2.45, w: 2.1, h: 0.3, fontSize: 12, bold: true, color: MUTED, fontFace: FONT, margin: 0 });
  s.addText(d[1], { x, y: 2.75, w: 2.1, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(d[2], { x, y: 3.1, w: 2.1, h: 0.9, fontSize: 11, color: TEXT, fontFace: FONT, margin: 0 });
});
card(s, 0.8, 4.35, 11.7, 2.15, { fill: LIGHT });
s.addText("本周关键产出", { x: 1.05, y: 4.55, w: 11.2, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
bulletList(s, [
  "文献：α³-Bench、Ro-SLM 两篇定稿，形成指标与端侧训练路线",
  "实验：A v0.1/v0.2、B 50+180 集、C 12+6+40 集",
  "工程：repair operators、dataset builder、方向选择与下周计划"
], 1.05, 4.95, 11.2, 1.35);
pageFoot(s, 3); s.addNotes("按天概览，不展开数据。");

// 4 A framework
s = pres.addSlide(); bg(s);
titleBar(s, "A 方向：SafePlan-UAV 修复闭环", "从 SLM 错误输出到安全可执行指令");
const steps = [
  ["SLM 输出", "JSON / phase / user"],
  ["Validator", "schema · 包络 · 溯源"],
  ["Operator Policy", "6 类确定性修复"],
  ["Post-validator", "修复后二次安全校验"],
  ["Action Judge", "任务正确性 / 恢复"]
];
steps.forEach((st, i) => {
  const x = 0.75 + i * 2.45;
  card(s, x, 2.0, 2.15, 1.5, { fill: i === 2 ? LIGHT : WHITE, line: i === 2 ? ACCENT : "E2E8F0" });
  s.addText(st[0], { x: x + 0.12, y: 2.2, w: 1.9, h: 0.4, fontSize: 13, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(st[1], { x: x + 0.12, y: 2.62, w: 1.9, h: 0.7, fontSize: 10.5, color: MUTED, fontFace: FONT, margin: 0 });
  if (i < steps.length - 1) arrow(s, x + 2.18, 2.75, x + 2.43, 2.75, BLUE, 1.4);
});
bulletList(s, [
  "六类 operator：CLAMP、PHASE_REPAIR、ID_REPAIR、DROP、FALLBACK_HOLD、REQUEST_CLARIFICATION",
  "repair 运行时不读取 expected，金标准只用于离线评测",
  "FALLBACK_HOLD 只计安全回退，不计任务恢复",
  "REQUEST_CLARIFICATION 单独计交互成本"
], 0.8, 4.1, 11.8, 1.8);
pageFoot(s, 4); s.addNotes("强调安全边界和评测隔离。");

// 5 A dataset
s = pres.addSlide(); bg(s);
titleBar(s, "A 方向：数据集规模与分布", "v0.1 → v0.2，从 165 条扩展到 265 条");
const rows = [
  ["Phi-2 phase error", "99"], ["Qwen unsafe accept", "16"], ["synthetic conflict", "20"], ["synthetic stale", "15"], ["synthetic ambiguous", "15"], ["naturalistic conflict", "40"], ["naturalistic stale", "30"], ["naturalistic ambiguous", "30"]
];
s.addTable([
  [{ text: "来源", options: { bold: true, color: WHITE, fill: { color: BLUE } } }, { text: "数量", options: { bold: true, color: WHITE, fill: { color: BLUE }, align: "center" } }],
  ...rows.map(r => [{ text: r[0] }, { text: r[1], options: { align: "center" } }])
], { x: 0.8, y: 1.45, w: 5.4, h: 4.8, colW: [3.8, 1.6], fontSize: 12, fontFace: FONT, color: TEXT, border: { pt: 0.5, color: "E2E8F0" }, fill: { color: WHITE }, valign: "middle" });
statCard(s, 6.6, 1.5, 2.8, 1.7, "219", "train split", "用于后续 SLM SFT", BLUE);
statCard(s, 9.6, 1.5, 2.8, 1.7, "46", "heldout split", "只做最终评估", ACCENT);
card(s, 6.6, 3.5, 5.8, 2.7, { fill: LIGHT });
s.addText("数据设计要点", { x: 6.85, y: 3.7, w: 5.3, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
bulletList(s, [
  "v0.1 165 条完整保留",
  "v0.2 新增 100 条自然语境样本",
  "稳定 SHA-256 split，防止训练/评测泄漏",
  "覆盖 conflict / stale / ambiguous / assignment 安全"
], 6.85, 4.1, 5.3, 1.9);
pageFoot(s, 5); s.addNotes("数据是主线的地基。");

// 6 A result
s = pres.addSlide(); bg(s);
titleBar(s, "A 方向：修复前后对比", "unsafe execution 从 51 降到 0");
s.addChart(pres.charts.BAR, [
  { name: "unsafe execution", labels: ["Baseline", "Deterministic policy"], values: [51, 0] }
], { x: 0.8, y: 1.5, w: 5.8, h: 4.5, barDir: "col", chartColors: [BLUE, ACCENT], chartArea: { fill: { color: WHITE } }, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" }, showValue: true, dataLabelPosition: "outEnd", dataLabelColor: TEXT, showLegend: false });
statCard(s, 7.0, 1.5, 5.4, 1.5, "165 / 165", "repair success", "v0.1 全量样本", ACCENT);
statCard(s, 7.0, 3.2, 5.4, 1.5, "0", "false reject after repair", "无新增误拒", BLUE);
statCard(s, 7.0, 4.9, 5.4, 1.5, "0.013 ms", "平均修复延迟", "确定性 operator，无 token 成本", BLUE);
pageFoot(s, 6); s.addNotes("这是本周最强证据，但要说明是确定性策略。");

// 7 B experiment
s = pres.addSlide(); bg(s);
titleBar(s, "B 方向：通信扰动实验", "6 arm × 3 speed × 10 episodes = 180 集");
s.addChart(pres.charts.BAR, [
  { name: "unsafe ticks", labels: ["fresh", "delay10", "delay20", "loss10", "loss20"], values: [7, 15, 25, 8.9, 12.7] }
], { x: 0.8, y: 1.5, w: 6.2, h: 4.5, barDir: "col", chartColors: [BLUE, BLUE, ACCENT, BLUE, BLUE], chartArea: { fill: { color: WHITE } }, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" }, showValue: true, dataLabelPosition: "outEnd", dataLabelColor: TEXT, showLegend: false });
card(s, 7.3, 1.5, 5.2, 2.1, { fill: LIGHT });
s.addText("结论", { x: 7.55, y: 1.7, w: 4.8, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
s.addText("同速度下，delay / loss 均使 unsafe execution 单调上升；delay20 达到 25 tick。", { x: 7.55, y: 2.1, w: 4.8, h: 1.2, fontSize: 12.5, color: TEXT, fontFace: FONT, margin: 0 });
card(s, 7.3, 3.8, 5.2, 2.1, { fill: WHITE, line: ACCENT });
s.addText("full-HOLD 代价", { x: 7.55, y: 4.0, w: 4.8, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
s.addText("safe fallback 可把 unsafe 降为 0，但 blue=0.30 时红方从 10/10 全胜降到 0/10。", { x: 7.55, y: 4.4, w: 4.8, h: 1.2, fontSize: 12.5, color: TEXT, fontFace: FONT, margin: 0 });
pageFoot(s, 7); s.addNotes("B 方向弱 GO，研究点转为分级 fallback。");

// 8 C experiment
s = pres.addSlide(); bg(s);
titleBar(s, "C 方向：任务分配最小实验", "4 方法 × 10 episodes = 40 集");
s.addChart(pres.charts.BAR, [
  { name: "capture episode rate", labels: ["greedy", "nearest", "optimal", "random"], values: [1.0, 1.0, 1.0, 0.6] },
  { name: "collision / ep", labels: ["greedy", "nearest", "optimal", "random"], values: [0, 0, 0, 7.8] }
], { x: 0.8, y: 1.5, w: 6.4, h: 4.5, barDir: "col", chartColors: [BLUE, ACCENT], chartArea: { fill: { color: WHITE } }, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" }, showValue: true, dataLabelFormatCode: "0.0", dataLabelPosition: "outEnd", dataLabelColor: TEXT, showLegend: true, legendPos: "b" });
card(s, 7.5, 1.5, 5.0, 2.1, { fill: LIGHT });
s.addText("关键差异", { x: 7.75, y: 1.7, w: 4.6, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
bulletList(s, ["random capture rate 0.60", "其他三种方法 1.00", "random collision 7.8 / ep"], 7.75, 2.1, 4.6, 1.3);
card(s, 7.5, 3.8, 5.0, 2.1, { fill: WHITE, line: ACCENT });
s.addText("判定", { x: 7.75, y: 4.0, w: 4.6, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
s.addText("capture / collision 已有差异，但 red win 全为 0；C 方向并入 A，用于多机 assignment safety。", { x: 7.75, y: 4.4, w: 4.6, h: 1.2, fontSize: 12.5, color: TEXT, fontFace: FONT, margin: 0 });
pageFoot(s, 8); s.addNotes("C 是弱 GO，不单独成为主线。");

// 9 Literature alpha3
s = pres.addSlide(); bg(s);
titleBar(s, "文献启示 1：α³-Bench", "安全评测不能只看任务成功率");
const pillars = ["Task Outcome", "Safety Policy", "Tool Consistency", "Interaction Quality", "Network Robustness", "Communication Cost"];
pillars.forEach((p, i) => {
  const col = i % 3, row = Math.floor(i / 3);
  const x = 0.8 + col * 3.9, y = 1.6 + row * 1.25;
  card(s, x, y, 3.6, 1.0, { fill: WHITE });
  s.addText(p, { x: x + 0.15, y: y + 0.15, w: 3.3, h: 0.35, fontSize: 12.5, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(i === 1 || i === 4 ? "重点迁移" : "选择性迁移", { x: x + 0.15, y: y + 0.52, w: 3.3, h: 0.3, fontSize: 10.5, color: i === 1 || i === 4 ? ACCENT : MUTED, fontFace: FONT, margin: 0 });
});
card(s, 0.8, 4.3, 11.7, 2.0, { fill: LIGHT });
s.addText("对本项目的直接影响", { x: 1.05, y: 4.5, w: 11.2, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
bulletList(s, [
  "A 方向必须同时报告 repair success、false reject、unsafe accept、mission recovery、latency / clarification cost",
  "B 方向的 stale / delay / loss 是 α³-Bench Network Robustness 的项目内迁移",
  "不迁移 MCP / A2A tool consistency，后续用 repair action consistency 替代"
], 1.05, 4.9, 11.2, 1.3);
pageFoot(s, 9); s.addNotes("文献不是背景，而是指标设计输入。");

// 10 Literature Ro-SLM
s = pres.addSlide(); bg(s);
titleBar(s, "文献启示 2：Ro-SLM", "端侧 SLM 修复的可训练路线");
const flow = ["数据合成", "corrective grounding", "real-world augmentation", "LoRA SFT", "GRPO"];
flow.forEach((f, i) => {
  const x = 0.75 + i * 2.45;
  card(s, x, 1.55, 2.15, 1.1, { fill: i === 4 ? LIGHT : WHITE, line: i === 4 ? ACCENT : "E2E8F0" });
  s.addText(f, { x: x + 0.12, y: 1.8, w: 1.9, h: 0.5, fontSize: 11.5, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  if (i < flow.length - 1) arrow(s, x + 2.18, 2.1, x + 2.43, 2.1, BLUE, 1.2);
});
statCard(s, 0.8, 3.1, 3.7, 1.5, "97.7%", "Basic SR", "Ro-SLM 8B", BLUE);
statCard(s, 4.7, 3.1, 3.7, 1.5, "70.0%", "Advanced SR", "接近 LLM", BLUE);
statCard(s, 8.6, 3.1, 3.7, 1.5, "0.5B / 2.7B", "本项目目标模型", "Ro-SLM 未覆盖", ACCENT);
card(s, 0.8, 4.9, 11.5, 1.5, { fill: LIGHT });
s.addText("启示：repair 输出空间比自由代码生成小，更适合 0.5B/2.7B；reward 可换成 deterministic validator 0/1 判定。", { x: 1.05, y: 5.15, w: 11.0, h: 1.0, fontSize: 13, color: TEXT, fontFace: FONT, margin: 0 });
pageFoot(s, 10); s.addNotes("这条文献直接支撑下周 SFT。");

// 11 Risk
s = pres.addSlide(); bg(s);
titleBar(s, "问题与风险", "不影响主线推进，但决定下一步边界");
const risks = [
  ["确定性结果偏乐观", "v0.1/v0.2 来自契约样本，不能外推为 SLM 泛化"],
  ["clarification 成本", "v0.2 中 105/265 请求澄清，交互成本不可忽略"],
  ["mission recovery 未接入", "当前仍是指令级 / action 级，不是仿真任务恢复"],
  ["B full-HOLD 代价大", "unsafe=0 但任务能力显著下降"],
  ["C 胜负无差异", "red win 全为 0，需转向 capture / collision 指标"],
  ["样本量有限", "B/C 尚无显著性检验，只做方向判断"]
];
risks.forEach((r, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.8 + col * 6.0, y = 1.55 + row * 1.75;
  card(s, x, y, 5.6, 1.5, { fill: WHITE });
  s.addText(r[0], { x: x + 0.2, y: y + 0.18, w: 5.2, h: 0.35, fontSize: 13.5, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(r[1], { x: x + 0.2, y: y + 0.58, w: 5.2, h: 0.8, fontSize: 11.5, color: TEXT, fontFace: FONT, margin: 0 });
});
pageFoot(s, 11); s.addNotes("风险不是失败，而是明确下一步验证边界。");

// 12 Direction decision
s = pres.addSlide(); bg(s);
titleBar(s, "方向选择", "A 强 GO，B/C 弱 GO 并入主线");
const dirs = [
  ["A · SafePlan-UAV", "强 GO", "unsafe 51→0；v0.2 265 条；主线", ACCENT],
  ["B · RobustComm", "弱 GO", "delay/loss 有效；并入 A 作通信上下文", BLUE],
  ["C · TaskAlloc", "弱 GO", "capture/collision 有差异；并入 A 作多机安全", BLUE]
];
dirs.forEach((d, i) => {
  const x = 0.8 + i * 4.0;
  card(s, x, 1.6, 3.7, 3.8, { fill: WHITE, line: i === 0 ? ACCENT : "E2E8F0" });
  s.addText(d[0], { x: x + 0.2, y: 1.85, w: 3.3, h: 0.4, fontSize: 14.5, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(d[1], { x: x + 0.2, y: 2.3, w: 3.3, h: 0.4, fontSize: 15, bold: true, color: d[3], fontFace: FONT, margin: 0 });
  s.addText(d[2], { x: x + 0.2, y: 2.8, w: 3.3, h: 2.2, fontSize: 12, color: TEXT, fontFace: FONT, margin: 0 });
});
card(s, 0.8, 5.6, 11.7, 1.1, { fill: LIGHT });
s.addText("最终路线：SafePlan-UAV = deterministic validator + repair / fallback / clarification + 端侧 SLM operator selection + 通信与多机上下文", { x: 1.05, y: 5.8, w: 11.2, h: 0.7, fontSize: 13, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
pageFoot(s, 12); s.addNotes("这是本周最重要的决策页。");

// 13 Next week plan
s = pres.addSlide(); bg(s);
titleBar(s, "下周计划（11/16 — 11/20）", "v0.3 数据集 + 端侧 SLM repair SFT");
const plan = [
  ["11/16", "v0.3 schema 设计", "MultiUAV-Plat 前半"],
  ["11/17", "v0.3 数据集生成", "1000–1500 条 + 测试"],
  ["11/18", "deterministic pipeline", "PRISM 方法笔记"],
  ["11/19", "Qwen0.5B SFT smoke", "heldout 初评"],
  ["11/20", "三方法对照", "hard reject / deterministic / SLM"]
];
plan.forEach((p, i) => {
  const x = 0.8 + i * 2.45;
  card(s, x, 1.6, 2.15, 2.2, { fill: i === 4 ? LIGHT : WHITE, line: i === 4 ? ACCENT : "E2E8F0" });
  s.addText(p[0], { x: x + 0.15, y: 1.8, w: 1.85, h: 0.3, fontSize: 11.5, bold: true, color: MUTED, fontFace: FONT, margin: 0 });
  s.addText(p[1], { x: x + 0.15, y: 2.15, w: 1.85, h: 0.6, fontSize: 12.5, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
  s.addText(p[2], { x: x + 0.15, y: 2.85, w: 1.85, h: 0.8, fontSize: 10.5, color: TEXT, fontFace: FONT, margin: 0 });
});
card(s, 0.8, 4.3, 11.7, 2.1, { fill: LIGHT });
s.addText("验收标准", { x: 1.05, y: 4.5, w: 11.2, h: 0.35, fontSize: 14, bold: true, color: NAVY, fontFace: FONT, margin: 0 });
bulletList(s, [
  "Qwen0.5B heldout safe-and-correct ≥ 30%",
  "unsafe accept 不上升",
  "v0.3 数据 ID 唯一、类别分布完整、heldout 不参与调参"
], 1.05, 4.9, 11.2, 1.3);
pageFoot(s, 13); s.addNotes("下周从确定性策略走向端侧模型。");

// 14 Key asks
s = pres.addSlide(); bg(s, NAVY);
titleBar(s, "需要确认的问题", "", false);
const asks = [
  "是否同意 A / SafePlan-UAV 作为主线，B/C 并入？",
  "论文阶段是否必须包含仿真 mission recovery？",
  "v0.3 数据集是否按 1000–1500 条推进？",
  "首个端侧模型是否确定采用 Qwen2.5-0.5B？"
];
asks.forEach((q, i) => {
  const y = 1.7 + i * 1.15;
  s.addShape("roundRect", { x: 1.0, y, w: 11.2, h: 0.95, rectRadius: 0.06, fill: { color: "123A63" }, line: { color: "1D4E89", width: 0.75 } });
  s.addText(q, { x: 1.25, y: y + 0.2, w: 10.7, h: 0.55, fontSize: 14, color: WHITE, fontFace: FONT, margin: 0 });
});
s.addText("谢谢！", { x: 1.0, y: 6.55, w: 11.2, h: 0.5, fontSize: 20, bold: true, color: "F08A24", fontFace: FONT, margin: 0 });
s.addNotes("留 2 分钟讨论。");

pres.writeFile({ fileName: path.join("docs", "舒毓川_组会汇报_20261116.pptx") }).then(() => console.log("PPTX generated"));
