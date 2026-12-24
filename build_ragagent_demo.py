# -*- coding: utf-8 -*-
"""Build rag-agent offline demo page from real local CLI output.

Usage: python build_ragagent_demo.py
Output: ragagent-demo.html
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = (HERE / ".." / ".." / "rag-agent").resolve()
OUT = HERE / "ragagent-demo.html"

sys.path.insert(0, str(REPO))
from ragagent.backend import CampusRagBackend  # noqa: E402
from ragagent.eval import RulePlanner, evaluate, load_tasks  # noqa: E402
from ragagent.react import ReActAgent  # noqa: E402
from ragagent.tools import ToolRegistry  # noqa: E402

TASKS_PATH = REPO / "eval" / "tasks.jsonl"
tasks = load_tasks(TASKS_PATH)
backend = CampusRagBackend()
tools = ToolRegistry(backend)

samples = []
for t in tasks:
    res = ReActAgent(RulePlanner(), tools).run(t.question)
    used = list(res.tools_used)
    tool_ok = set(t.expected_tools) <= set(used)
    answer_ok = all(k in res.answer for k in t.expected_answer_contains) and all(
        re.search(p, res.answer) for p in t.expected_answer_regex
    )
    finished = res.stopped == "final"
    samples.append({
        "id": t.id, "question": t.question, "expected": list(t.expected_tools), "used": used,
        "ok": tool_ok and answer_ok and finished,
        "steps": [
            {"step": s.step, "kind": s.kind, "tool": s.tool, "args": s.args_raw, "output": s.output}
            for s in res.steps
        ],
        "answer": res.answer,
    })

summary = evaluate(tasks, tools, RulePlanner)
lines = [
    f"评测任务：{summary.total} 条",
    f"通过：{summary.passed}/{summary.total}（准确率 {summary.passed / summary.total:.1%}）",
    f"工具选择正确率：{summary.tool_accuracy:.1%}",
    f"回答通过率：{summary.answer_accuracy:.1%}",
]
for item in summary.outcomes:
    mark = "✓" if item.passed else "✗"
    lines.append(f"  {mark} {item.task_id}: 工具 {list(item.tools_used)} 工具覆盖={item.tool_ok} 完成={item.finished}")
eval_out = "\n".join(lines)

data_json = json.dumps(samples, ensure_ascii=False).replace("</", "<\\/")
eval_html = html.escape(eval_out)

tpl = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="rag-agent 离线演示：7 条工具选择评测任务回放，展示 ReAct 轨迹、工具调用、引用回答与证据不足拒答。">
  <title>rag-agent 离线演示 · 石远翔</title>
  <link rel="canonical" href="https://uwithcf.github.io/ragagent-demo.html">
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
    .layout { display: grid; grid-template-columns: minmax(0, 290px) minmax(0, 1fr); gap: 16px; align-items: start; }
    .q-list { display: grid; gap: 7px; }
    .q-btn { width: 100%; text-align: left; border: 1px solid #e5dfd2; border-radius: 13px; background: #fff; color: #24362f; padding: 10px 12px; font: inherit; font-size: 12.5px; cursor: pointer; line-height: 1.45; }
    .q-btn:hover { border-color: var(--accent); }
    .q-btn.active { border-color: var(--hero); background: var(--hero); color: var(--hero-text); }
    .q-btn .qid { display: block; font-family: var(--mono); font-size: 10px; color: var(--muted); margin-bottom: 2px; }
    .q-btn.active .qid { color: #8ce3c4; }
    .detail { border: 1px solid #e7e1d4; border-radius: 16px; background: #fff; padding: 14px; min-width: 0; }
    .q-title { margin: 0 0 8px; font-size: 17px; line-height: 1.35; }
    .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .chip { display: inline-flex; padding: 2px 8px; border-radius: 999px; background: #f1eee5; color: #33453d; font-family: var(--mono); font-size: 10.5px; font-weight: 700; }
    .chip.ok { background: var(--accent-soft); color: #0c5f57; }
    .chip.no { background: #fbe8e4; color: #8d241b; }
    .step { border-left: 3px solid #d7d0bf; padding: 2px 0 2px 11px; margin: 0 0 11px; }
    .step.action { border-left-color: var(--accent); }
    .step.final { border-left-color: #c98a2b; }
    .step h4 { margin: 0 0 4px; font-size: 12px; font-family: var(--mono); color: #33453d; }
    .step pre { margin: 0; padding: 9px 11px; border-radius: 10px; background: #f7f4ec; color: #24362f; font-family: var(--mono); font-size: 11.5px; line-height: 1.6; white-space: pre-wrap; overflow-wrap: anywhere; }
    .step.final pre { background: #fdf6e7; }
    .verdict { margin-top: 10px; padding: 9px 11px; border-radius: 11px; background: var(--accent-soft); color: #0c5f57; font-size: 12.5px; font-weight: 700; }
    pre.raw { margin: 10px 0; padding: 14px 16px; border-radius: 14px; background: #10241d; color: #e6f3ec; font-family: var(--mono); font-size: 11.5px; line-height: 1.7; overflow-x: auto; white-space: pre; }
    .points { margin: 10px 0 0; padding-left: 19px; color: #33453d; font-size: 13px; display: grid; gap: 5px; }
    .points code { font-family: var(--mono); font-size: 11.5px; background: #f0ece2; padding: 1px 5px; border-radius: 5px; overflow-wrap: anywhere; }
    .stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 14px 0 6px; }
    .stat { padding: 13px; border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; }
    .stat strong { display: block; font-size: 23px; line-height: 1.2; letter-spacing: -.03em; }
    .stat span { display: block; margin-top: 3px; color: var(--muted); font-size: 11px; }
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
      .layout { grid-template-columns: 1fr; }
      .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .panel { padding: 17px; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">RA</span><span>rag-agent 演示</span></a>
      <a class="back" href="index.html">← 返回作品集</a>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="kicker">OFFLINE DEMO · REACT TRACE REPLAY</p>
      <h1>rag-agent：把检索、置信度与引用包成 4 个工具的最小 ReAct Agent</h1>
      <p>纯 Python 标准库实现，可接任意 OpenAI 兼容接口。本页 7 条任务来自仓库 <code>eval/tasks.jsonl</code>，由离线规则规划器驱动真实 ReAct 循环与真实 campus-rag 检索。</p>
      <div class="honesty"><strong>诚实说明：</strong>本页是<strong>真实本地 CLI 输出的离线回放</strong>，不是浏览器里实时运行 Agent；离线规划器是确定性规则，不代表真实大模型能力。真实模型全量评测最好 6/7，详见仓库 <code>docs/VALIDATION.md</code>。</div>
    </section>

    <div class="tabs" role="tablist" aria-label="演示分区">
      <button class="tab active" type="button" role="tab" data-tab="replay">① 7 条评测任务回放</button>
      <button class="tab" type="button" role="tab" data-tab="eval">② 真实评测输出与边界</button>
    </div>

    <section class="panel" id="tab-replay">
      <h2>点左侧问题，看每一步工具调用</h2>
      <p class="sub">资料内问题：先 confidence，再 search，再 citation，带 [n] 引用作答；证据不足：confidence 判定后直接拒答，不编造。</p>
      <div class="layout">
        <div class="q-list" id="qList" role="tablist" aria-label="评测问题"></div>
        <div class="detail" id="detail" aria-live="polite"></div>
      </div>
    </section>

    <section class="panel hidden" id="tab-eval">
      <h2>离线评测真实输出</h2>
      <p class="sub">2026-12-24 本地复跑 <code>python main.py --eval eval/tasks.jsonl</code> 的原始输出。</p>
      <div class="stats">
        <div class="stat"><strong>7/7</strong><span>离线评测通过</span></div>
        <div class="stat"><strong>100%</strong><span>工具选择正确率</span></div>
        <div class="stat"><strong>10/10</strong><span>离线鲁棒性/安全评测</span></div>
        <div class="stat"><strong>6/7</strong><span>真实模型全量最好</span></div>
      </div>
      <pre class="raw" id="evalRaw">__EVAL__</pre>
      <ul class="points">
        <li>离线评测用确定性规则规划器，验证的是 <strong>ReAct 循环 / 工具调度 / 门控 / 引用</strong> 是否正确，不是模型智力。</li>
        <li>真实模型全量评测最好 6/7，仓库不宣称 7/7；失败样本保留在 <code>docs/VALIDATION.md</code>。</li>
        <li>鲁棒性 10/10：注入拦截 2/2、故障恢复 7/7、步数边界 1/1；测试 101 passed，语句 896 / 分支 198 覆盖 100%。</li>
      </ul>
      <div class="links">
        <a class="pill primary" href="https://github.com/UwithCf/rag-agent" target="_blank" rel="noopener">GitHub 仓库 ↗</a>
        <a class="pill" href="https://uwithcf.github.io/" target="_blank" rel="noopener">作品集</a>
        <a class="pill" href="index.html">返回主页</a>
      </div>
    </section>

    <p class="foot">数据来源：rag-agent 仓库 <code>eval/tasks.jsonl</code> 与本地 CLI 实跑输出；页面由 <code>build_ragagent_demo.py</code> 生成，不调用任何在线服务。</p>
  </main>
  <script id="ragagent-data" type="application/json">__DATA__</script>
  <script>
    const DATA = JSON.parse(document.getElementById('ragagent-data').textContent);
    const list = document.getElementById('qList');
    const detail = document.getElementById('detail');
    const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    function render(i) {
      const d = DATA[i];
      list.innerHTML = DATA.map((x, j) => `<button class="q-btn ${j === i ? 'active' : ''}" type="button" data-i="${j}" role="tab" aria-selected="${j === i}"><span class="qid">${x.id} · ${x.ok ? 'PASS' : 'FAIL'}</span>${esc(x.question)}</button>`).join('');
      const steps = d.steps.map(s => {
        const kind = s.kind === 'final' ? 'final' : 'action';
        const head = kind === 'final' ? `步骤 ${s.step} · final answer` : `步骤 ${s.step} · 调用 ${esc(s.tool)}(${esc(s.args || '')})`;
        return `<div class="step ${kind}"><h4>${head}</h4><pre>${esc(s.output)}</pre></div>`;
      }).join('');
      detail.innerHTML = `
        <h3 class="q-title">${esc(d.question)}</h3>
        <div class="chips">
          <span class="chip">期望工具：${d.expected.map(esc).join(', ')}</span>
          <span class="chip ok">实际工具：${d.used.map(esc).join(', ')}</span>
          <span class="chip ${d.ok ? 'ok' : 'no'}">${d.ok ? '通过' : '失败'}</span>
        </div>
        ${steps}
        <div class="verdict">${d.ok ? '✓ 工具覆盖与完成条件均满足（expected_tools ⊆ tools_used，stopped=final）' : '✗ 未满足期望'}</div>`;
    }
    list.addEventListener('click', e => {
      const b = e.target.closest('.q-btn');
      if (b) render(Number(b.dataset.i));
    });
    render(0);
    document.querySelectorAll('.tab').forEach(btn => btn.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b === btn));
      document.getElementById('tab-replay').classList.toggle('hidden', btn.dataset.tab !== 'replay');
      document.getElementById('tab-eval').classList.toggle('hidden', btn.dataset.tab !== 'eval');
    }));
  </script>
</body>
</html>
'''

doc = tpl.replace("__EVAL__", eval_html).replace("__DATA__", data_json)
OUT.write_text(doc, encoding="utf-8")
print(f"built {OUT.name}: {len(samples)} tasks, {sum(1 for s in samples if s['ok'])} passed, {len(doc)} chars")