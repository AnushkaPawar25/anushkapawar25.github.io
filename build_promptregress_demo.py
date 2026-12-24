# -*- coding: utf-8 -*-
"""Build promptregress offline demo page from real local CLI runs.

Usage: python build_promptregress_demo.py
Output: promptregress-demo.html
"""
import html
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = (HERE / ".." / ".." / "promptregress").resolve()
OUT = HERE / "promptregress-demo.html"
REPORTS = REPO / "reports"
REPORTS.mkdir(exist_ok=True)


def run(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([sys.executable, "-m", "promptregress", *args], cwd=str(REPO),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


base_json = REPORTS / "demo-baseline.json"
cand_json = REPORTS / "demo-candidate.json"
diff_json = REPORTS / "demo-diff.json"

rc_b, out_b = run(["run", "examples/support-bot/baseline.yml", "--min-pass-rate", "0.5", "--json-out", str(base_json)])
rc_c, out_c = run(["run", "examples/support-bot/candidate.yml", "--min-pass-rate", "0.5", "--json-out", str(cand_json)])
rc_d, out_d = run(["diff", str(base_json), str(cand_json), "--json-out", str(diff_json), "--allow-regressions"])

payload = {
    "base": json.loads(base_json.read_text(encoding="utf-8")),
    "candidate": json.loads(cand_json.read_text(encoding="utf-8")),
    "diff": json.loads(diff_json.read_text(encoding="utf-8")),
    "console": {"base": out_b, "candidate": out_c, "diff": out_d},
    "readme": (REPO / "README.md").exists(),
}
data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

tpl = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="promptregress 离线演示：真实运行 support-bot baseline / candidate 报告与 diff 回归门禁，展示 75% 通过率不变但出现 1 个回归。">
  <title>promptregress 离线演示 · 石远翔</title>
  <link rel="canonical" href="https://uwithcf.github.io/promptregress-demo.html">
  <style>
    :root {
      --bg: #f6f3eb; --paper: #fffdf8; --ink: #14231d; --muted: #5d6b64; --line: #ded8c9;
      --accent: #0f766e; --accent-soft: #d9efea; --warm: #b45309; --warm-soft: #f8ead8;
      --danger: #b42318; --danger-soft: #fbe8e4;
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
    .stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 12px 0; }
    .stat { padding: 13px; border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; }
    .stat strong { display: block; font-size: 23px; line-height: 1.2; letter-spacing: -.03em; }
    .stat span { display: block; margin-top: 3px; color: var(--muted); font-size: 11px; }
    .stat.bad { border-color: #e9c9c3; background: #fff8f5; } .stat.bad strong { color: var(--danger); }
    .stat.good { border-color: #bfe3db; background: #f4fbf8; } .stat.good strong { color: var(--accent); }
    .case { border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; padding: 12px 14px; margin-top: 10px; }
    .case-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; align-items: center; }
    .case h3 { margin: 0; font-size: 14px; font-family: var(--mono); }
    .badge { display: inline-flex; padding: 2px 9px; border-radius: 999px; font-size: 10.5px; font-weight: 800; font-family: var(--mono); background: #f1eee5; color: #33453d; }
    .badge.pass, .badge.improved { background: var(--accent-soft); color: #0c5f57; }
    .badge.fail, .badge.regressed { background: var(--danger-soft); color: #8d241b; }
    .case .q { margin: 6px 0; color: var(--muted); font-size: 12px; }
    .out { margin: 6px 0 0; padding: 9px 11px; border-radius: 10px; background: #f7f4ec; color: #24362f; font-family: var(--mono); font-size: 11.5px; line-height: 1.6; white-space: pre-wrap; overflow-wrap: anywhere; }
    .checks { list-style: none; padding: 0; margin: 9px 0 0; display: grid; gap: 4px; }
    .checks li { display: flex; flex-wrap: wrap; gap: 6px; font-size: 11.5px; font-family: var(--mono); color: #33453d; }
    .checks .yes { color: var(--accent); } .checks .no { color: var(--danger); }
    pre.raw { margin: 10px 0; padding: 14px 16px; border-radius: 14px; background: #10241d; color: #e6f3ec; font-family: var(--mono); font-size: 11.5px; line-height: 1.7; overflow-x: auto; white-space: pre; }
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
      <a class="brand" href="index.html"><span class="brand-mark">PR</span><span>promptregress 演示</span></a>
      <a class="back" href="index.html">← 返回作品集</a>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="kicker">OFFLINE DEMO · PROMPT REGRESSION GATE</p>
      <h1>promptregress：通过率没变，也要把悄悄变坏的用例拦下来</h1>
      <p>给提示词做单元测试与回归门禁：YAML 套件 + 13 种断言 + 确定性 mock provider + 报告 Diff。下面 3 步来自仓库 <code>examples/support-bot</code> 的真实 CLI 运行结果。</p>
      <div class="honesty"><strong>诚实说明：</strong>本页是<strong>真实本地 CLI 输出的离线回放</strong>，mock provider 返回固定输出，不调用大模型；示例故意让 baseline 与 candidate 各通过 3/4，但退化了 refund、修好了 safety。真实接入模型时输出会更不稳定，需按项目 README 配置 provider。</div>
    </section>

    <div class="tabs" role="tablist" aria-label="演示分区">
      <button class="tab active" type="button" role="tab" data-tab="base">① baseline 报告</button>
      <button class="tab" type="button" role="tab" data-tab="cand">② candidate 报告</button>
      <button class="tab" type="button" role="tab" data-tab="diff">③ diff 回归门禁</button>
    </div>

    <section class="panel" id="panel-base"></section>
    <section class="panel hidden" id="panel-cand"></section>
    <section class="panel hidden" id="panel-diff"></section>

    <p class="foot">数据来源：本地实跑 <code>python -m promptregress run / diff</code>（2026-12-24）；页面由 <code>build_promptregress_demo.py</code> 生成，不调用任何在线服务。</p>
  </main>
  <script id="pr-data" type="application/json">__DATA__</script>
  <script>
    const D = JSON.parse(document.getElementById('pr-data').textContent);
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    function reportHtml(rep, label) {
      const s = rep.summary;
      const cases = rep.cases.map(c => {
        const ok = !c.error && c.checks.every(k => k.passed);
        const checks = c.checks.map(k => `<li><span class="${k.passed ? 'yes' : 'no'}">${k.passed ? '✓' : '✗'}</span><span>${esc(k.type)}</span><span>${esc(k.detail)}</span></li>`).join('');
        return `<div class="case"><div class="case-head"><h3>${esc(c.id)}</h3><span class="badge ${ok ? 'pass' : 'fail'}">${ok ? 'PASS' : 'FAIL'}</span></div><p class="q">输入：${esc(c.input)}</p><pre class="out">${esc(c.output)}</pre><ul class="checks">${checks}</ul></div>`;
      }).join('');
      return `<h2>${label}：${s.passed}/${s.total} passed（${Math.round(s.pass_rate * 100)}%）</h2>
        <p class="sub">prompt_hash=${esc(rep.prompt_hash)} · suite_hash=${esc(rep.suite_hash)} · provider=${esc(rep.provider)}</p>
        <div class="stats">
          <div class="stat"><strong>${s.total}</strong><span>用例数</span></div>
          <div class="stat good"><strong>${s.passed}</strong><span>通过</span></div>
          <div class="stat bad"><strong>${s.failed}</strong><span>失败</span></div>
          <div class="stat"><strong>${Math.round(s.pass_rate * 100)}%</strong><span>通过率</span></div>
        </div>${cases}
        <pre class="raw">${esc(D.console[label === 'baseline' ? 'base' : 'candidate'])}</pre>`;
    }
    function diffHtml() {
      const d = D.diff, c = d.counts;
      const cases = d.cases.map(x => {
        const status = x.status;
        const changed = (x.changed_checks || []).map(ch => `<li><span class="${ch.after ? 'yes' : 'no'}">check #${ch.index} ${esc(ch.type)}: ${ch.before} → ${ch.after}</span></li>`).join('');
        const outs = x.output_changed ? `<pre class="out">before: ${esc(x.output_before)}\nafter:  ${esc(x.output_after)}</pre>` : `<pre class="out">${esc(x.output_after)}</pre>`;
        return `<div class="case"><div class="case-head"><h3>${esc(x.id)}</h3><span class="badge ${esc(status)}">${esc(status)}</span></div><p class="q">得分 ${x.score_before} → ${x.score_after}</p>${changed ? `<ul class="checks">${changed}</ul>` : ''}${outs}</div>`;
      }).join('');
      return `<h2>diff：通过率不变，但发现 1 个回归</h2>
        <p class="sub">pass rate: ${Math.round(d.base.pass_rate * 100)}% → ${Math.round(d.current.pass_rate * 100)}%（${d.pass_rate_delta >= 0 ? '+' : ''}${Math.round(d.pass_rate_delta * 100)}%）· prompt_changed=${d.prompt_changed} · suite_changed=${d.suite_changed}</p>
        <div class="stats">
          <div class="stat bad"><strong>${c.regressed}</strong><span>regressed 回归</span></div>
          <div class="stat good"><strong>${c.improved}</strong><span>improved 改善</span></div>
          <div class="stat"><strong>${c.unchanged}</strong><span>unchanged</span></div>
          <div class="stat bad"><strong>exit 1</strong><span>CI 门禁拦截</span></div>
        </div>
        <div class="truth"><strong>为什么通过率一样还要拦：</strong>refund 原来通过、现在失败；safety 原来失败、现在通过。两者抵消，通过率仍是 75%，只有逐用例 diff 能看出“修好一个、弄坏一个”。</div>${cases}
        <pre class="raw">${esc(D.console.diff)}</pre>
        <div class="links"><a class="pill primary" href="https://github.com/UwithCf/promptregress" target="_blank" rel="noopener">GitHub 仓库 ↗</a><a class="pill" href="https://gitee.com/shi-yuanxiang/promptregress" target="_blank" rel="noopener">Gitee ↗</a><a class="pill" href="index.html">返回主页</a></div>`;
    }
    document.getElementById('panel-base').innerHTML = reportHtml(D.base, 'baseline');
    document.getElementById('panel-cand').innerHTML = reportHtml(D.candidate, 'candidate');
    document.getElementById('panel-diff').innerHTML = diffHtml();
    document.querySelectorAll('.tab').forEach(btn => btn.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b === btn));
      for (const k of ['base', 'cand', 'diff']) document.getElementById('panel-' + k).classList.toggle('hidden', btn.dataset.tab !== k);
    }));
  </script>
</body>
</html>
'''

doc = tpl.replace("__DATA__", data_json)
OUT.write_text(doc, encoding="utf-8")
print(f"built {OUT.name}: rc={rc_b}/{rc_c}/{rc_d}, diff has_regression={payload['diff']['has_regression']}, {len(doc)} chars")