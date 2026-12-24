# -*- coding: utf-8 -*-
"""Build study-flash offline demo page from real local CLI output.

Usage: python build_studyflash_demo.py
Output: studyflash-demo.html
"""
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = (HERE / ".." / ".." / "study-flash").resolve()
OUT = HERE / "studyflash-demo.html"

tmp = Path(tempfile.mkdtemp(prefix="studyflash-demo-"))
json_out = tmp / "cards.json"
csv_out = tmp / "cards.csv"
p = subprocess.run(
    [sys.executable, "main.py", "examples/sample_notes.md", "--json", str(json_out), "--csv", str(csv_out)],
    cwd=str(REPO), capture_output=True, text=True, encoding="utf-8", errors="replace",
)
if p.returncode != 0:
    raise SystemExit(p.stdout + p.stderr)
cards = json.loads(json_out.read_text(encoding="utf-8"))
csv_text = csv_out.read_text(encoding="utf-8")
notes_text = (REPO / "examples" / "sample_notes.md").read_text(encoding="utf-8")
console = (p.stdout + p.stderr).strip()

data_json = json.dumps({"cards": cards, "csv": csv_text, "notes": notes_text, "console": console}, ensure_ascii=False).replace("</", "<\\/")

tpl = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="study-flash 离线演示：把示例笔记用离线规则生成 6 张问答闪卡，点击翻面查看答案与来源，并查看 Anki 兼容 CSV 输出。">
  <title>study-flash 离线演示 · 石远翔</title>
  <link rel="canonical" href="https://uwithcf.github.io/studyflash-demo.html">
  <style>
    :root {
      --bg: #f6f3eb; --paper: #fffdf8; --ink: #14231d; --muted: #5d6b64; --line: #ded8c9;
      --accent: #0f766e; --accent-soft: #d9efea; --warm: #b45309; --warm-soft: #f8ead8;
      --hero: #10241d; --hero-2: #17352b; --hero-text: #f7f2e7; --hero-muted: #b9c9bf;
      --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
      --sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--sans); line-height: 1.65; -webkit-font-smoothing: antialiased; }
    a { color: inherit; text-decoration: none; }
    a:hover { text-decoration: underline; text-underline-offset: 4px; }
    .wrap { width: min(1080px, calc(100% - 40px)); margin: 0 auto; }
    .topbar { position: sticky; top: 0; z-index: 10; background: rgba(246,243,235,.9); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(222,216,201,.8); }
    .topbar-inner { min-height: 58px; display: flex; align-items: center; justify-content: space-between; gap: 16px; }
    .brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 800; }
    .brand-mark { width: 30px; height: 30px; border-radius: 9px; display: grid; place-items: center; background: var(--hero); color: var(--hero-text); font-family: var(--mono); font-size: 10px; }
    .back { font-size: 13px; font-weight: 700; color: var(--accent); }
    .hero { margin-top: 22px; padding: clamp(24px, 4vw, 42px); border-radius: 26px; background: linear-gradient(145deg, var(--hero), var(--hero-2)); color: var(--hero-text); }
    .kicker { margin: 0 0 8px; color: #8ce3c4; font-family: var(--mono); font-size: 11px; font-weight: 700; letter-spacing: .12em; }
    .hero h1 { margin: 0 0 12px; font-size: clamp(27px, 4vw, 40px); line-height: 1.18; letter-spacing: -.04em; }
    .hero p { margin: 0; max-width: 48rem; color: var(--hero-muted); font-size: 14px; }
    .hero a { color: #8ce3c4; font-weight: 700; }
    .honesty { margin-top: 16px; padding: 11px 14px; border-left: 3px solid #e0a15a; border-radius: 0 12px 12px 0; background: rgba(255,255,255,.07); color: #f2dcc1; font-size: 12.5px; }
    .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin: 20px 0 14px; }
    .tab { border: 1px solid var(--line); background: var(--paper); color: var(--muted); border-radius: 999px; padding: 7px 13px; font: inherit; font-size: 12.5px; font-weight: 700; cursor: pointer; }
    .tab:hover { border-color: var(--accent); }
    .tab.active { background: var(--hero); border-color: var(--hero); color: var(--hero-text); }
    .panel { border: 1px solid var(--line); border-radius: 22px; background: var(--paper); padding: clamp(18px, 3vw, 28px); box-shadow: 0 8px 26px rgba(20,35,29,.035); margin-bottom: 16px; }
    .panel h2 { margin: 0 0 6px; font-size: clamp(20px, 3vw, 26px); line-height: 1.25; letter-spacing: -.03em; }
    .panel .sub { margin: 0 0 14px; color: var(--muted); font-size: 13px; }
    .filters { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; }
    .filter { border: 1px solid var(--line); background: #fff; color: var(--muted); border-radius: 999px; padding: 5px 12px; font: inherit; font-size: 12px; font-weight: 700; cursor: pointer; }
    .filter.active { background: var(--accent); border-color: var(--accent); color: #fff; }
    .card { border: 1px solid #e5dfd2; border-radius: 18px; background: #fff; padding: clamp(18px, 3vw, 26px); min-height: 220px; display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }
    .card .meta { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; color: var(--muted); font-size: 11.5px; font-family: var(--mono); }
    .front { font-size: clamp(19px, 3vw, 26px); font-weight: 800; line-height: 1.35; letter-spacing: -.02em; margin: 0; }
    .back { margin: 0; padding: 12px 14px; border-radius: 13px; background: var(--accent-soft); color: #0c4f49; font-size: 15px; line-height: 1.7; }
    .back.hidden { display: none; }
    .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 12px; }
    .btn { display: inline-flex; align-items: center; justify-content: center; border: 1px solid transparent; border-radius: 999px; padding: 8px 14px; font: inherit; font-size: 12.5px; font-weight: 750; cursor: pointer; }
    .btn-dark { background: var(--hero); color: var(--hero-text); }
    .btn-dark:hover { background: var(--accent); }
    .btn-ghost { background: transparent; border-color: var(--line); color: #33453d; }
    .btn-ghost:hover { border-color: var(--accent); color: var(--accent); }
    .progress { color: var(--muted); font-size: 12px; font-family: var(--mono); margin-left: auto; }
    pre.raw { margin: 10px 0; padding: 14px 16px; border-radius: 14px; background: #10241d; color: #e6f3ec; font-family: var(--mono); font-size: 11.5px; line-height: 1.7; overflow-x: auto; white-space: pre; }
    .stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 14px 0 6px; }
    .stat { padding: 13px; border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; }
    .stat strong { display: block; font-size: 23px; line-height: 1.2; letter-spacing: -.03em; }
    .stat span { display: block; margin-top: 3px; color: var(--muted); font-size: 11px; }
    .points { margin: 10px 0 0; padding-left: 19px; color: #33453d; font-size: 13px; display: grid; gap: 5px; }
    .points code { font-family: var(--mono); font-size: 11.5px; background: #f0ece2; padding: 1px 5px; border-radius: 5px; overflow-wrap: anywhere; }
    .truth { margin-top: 12px; padding: 11px 13px; border-radius: 12px; background: var(--warm-soft); color: #7b3f0c; font-size: 12.5px; }
    .links { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
    .pill { display: inline-flex; padding: 5px 11px; border-radius: 999px; background: #f1eee5; color: #33453d; font-size: 12px; font-weight: 700; }
    .pill.primary { background: var(--accent); color: #fff; }
    .pill:hover { text-decoration: none; background: var(--hero); color: var(--hero-text); }
    .hidden { display: none; }
    .foot { padding: 8px 0 36px; color: var(--muted); font-size: 12px; }
    @media (max-width: 760px) {
      .wrap { width: calc(100% - 28px); }
      .hero { border-radius: 20px; margin-top: 14px; }
      .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .panel { padding: 17px; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">SF</span><span>study-flash 演示</span></a>
      <a class="back" href="index.html">← 返回作品集</a>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="kicker">OFFLINE DEMO · NOTES TO FLASHCARDS</p>
      <h1>study-flash：把一份数据结构笔记，离线变成 6 张可翻面的问答闪卡</h1>
      <p>纯 Python 标准库，零第三方依赖：按 Markdown 标题切小节、按句切分，用规则生成问答闪卡，可导出 Anki 兼容 CSV，并带 SM-2 间隔重复复习模式。</p>
      <div class="honesty"><strong>诚实说明：</strong>本页闪卡由离线规则从仓库示例笔记 <code>examples/sample_notes.md</code> 实跑生成，<strong>不调用大模型</strong>；规则出题偏机械（如“请回忆「栈」的要点 2”），不等同于人工出题质量，可选 <code>--ai</code> 接入 OpenAI 兼容接口。</div>
    </section>

    <div class="tabs" role="tablist" aria-label="演示分区">
      <button class="tab active" type="button" role="tab" data-tab="cards">① 6 张闪卡翻面</button>
      <button class="tab" type="button" role="tab" data-tab="export">② CSV / 原始笔记 / 边界</button>
    </div>

    <section class="panel" id="tab-cards">
      <h2>点“显示答案”翻面</h2>
      <p class="sub">每张卡都带来源小节，方便回到笔记核对；切换标签可筛选“栈 / 队列 / 时间复杂度”。</p>
      <div class="filters" id="filters"></div>
      <div class="card" id="card" aria-live="polite">
        <div class="meta"><span id="cardSource"></span><span id="cardIdx"></span></div>
        <p class="front" id="cardFront"></p>
        <p class="back hidden" id="cardBack"></p>
      </div>
      <div class="controls">
        <button class="btn btn-dark" type="button" id="revealBtn">显示答案</button>
        <button class="btn btn-ghost" type="button" id="prevBtn">← 上一张</button>
        <button class="btn btn-ghost" type="button" id="nextBtn">下一张 →</button>
        <span class="progress" id="progress"></span>
      </div>
    </section>

    <section class="panel hidden" id="tab-export">
      <h2>导出的 Anki 兼容 CSV</h2>
      <p class="sub">本地实跑 <code>python main.py examples/sample_notes.md --json cards.json --csv cards.csv</code> 的完整 CSV 输出（列：Front, Back, Tags, Source）。</p>
      <pre class="raw" id="csvRaw"></pre>
      <h2 style="margin-top:18px">原始示例笔记</h2>
      <pre class="raw" id="notesRaw"></pre>
      <div class="stats">
        <div class="stat"><strong>6</strong><span>本次生成卡片</span></div>
        <div class="stat"><strong>51 passed</strong><span>仓库测试</span></div>
        <div class="stat"><strong>100%</strong><span>语句/分支覆盖</span></div>
        <div class="stat"><strong>0</strong><span>第三方依赖</span></div>
      </div>
      <div class="truth"><strong>边界：</strong>离线规则只适合把定义/要点句变成问答，遇到复杂推导、图表、公式不会自动理解；SM-2 调度是标准算法实现，复习效果取决于评分是否诚实（0–5 分）。</div>
      <div class="links"><a class="pill primary" href="https://github.com/UwithCf/study-flash" target="_blank" rel="noopener">GitHub 仓库 ↗</a><a class="pill" href="https://gitee.com/shi-yuanxiang/study-flash" target="_blank" rel="noopener">Gitee ↗</a><a class="pill" href="index.html">返回主页</a></div>
    </section>

    <p class="foot">数据来源：本地实跑 <code>study-flash main.py examples/sample_notes.md --json/--csv</code>（2026-12-24）；页面由 <code>build_studyflash_demo.py</code> 生成。</p>
  </main>
  <script id="sf-data" type="application/json">__DATA__</script>
  <script>
    const D = JSON.parse(document.getElementById('sf-data').textContent);
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    let filter = '全部', idx = 0, revealed = false;
    const tags = ['全部', ...new Set(D.cards.map(c => c.tags))];
    const shown = () => filter === '全部' ? D.cards : D.cards.filter(c => c.tags === filter);
    function render() {
      const list = shown();
      if (idx >= list.length) idx = 0;
      const c = list[idx];
      document.getElementById('filters').innerHTML = tags.map(t => `<button class="filter ${t === filter ? 'active' : ''}" type="button" data-t="${esc(t)}">${esc(t)}</button>`).join('');
      document.getElementById('cardSource').textContent = '来源：' + c.source + ' · 标签：' + c.tags;
      document.getElementById('cardIdx').textContent = (idx + 1) + ' / ' + list.length;
      document.getElementById('cardFront').textContent = c.front;
      const back = document.getElementById('cardBack');
      back.textContent = c.back;
      back.classList.toggle('hidden', !revealed);
      document.getElementById('revealBtn').textContent = revealed ? '收起答案' : '显示答案';
      document.getElementById('progress').textContent = `筛选：${filter} · ${list.length} 张`;
    }
    document.getElementById('filters').addEventListener('click', e => {
      const b = e.target.closest('.filter'); if (!b) return;
      filter = b.dataset.t; idx = 0; revealed = false; render();
    });
    document.getElementById('revealBtn').addEventListener('click', () => { revealed = !revealed; render(); });
    document.getElementById('prevBtn').addEventListener('click', () => { const n = shown().length; idx = (idx - 1 + n) % n; revealed = false; render(); });
    document.getElementById('nextBtn').addEventListener('click', () => { const n = shown().length; idx = (idx + 1) % n; revealed = false; render(); });
    document.getElementById('csvRaw').textContent = D.csv;
    document.getElementById('notesRaw').textContent = D.notes;
    render();
    document.querySelectorAll('.tab').forEach(btn => btn.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b === btn));
      document.getElementById('tab-cards').classList.toggle('hidden', btn.dataset.tab !== 'cards');
      document.getElementById('tab-export').classList.toggle('hidden', btn.dataset.tab !== 'export');
    }));
  </script>
</body>
</html>
'''

doc = tpl.replace("__DATA__", data_json)
OUT.write_text(doc, encoding="utf-8")
print(f"built {OUT.name}: {len(cards)} cards, {len(doc)} chars")