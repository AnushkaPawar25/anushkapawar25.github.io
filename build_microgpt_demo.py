# -*- coding: utf-8 -*-
"""Build micro-gpt offline demo page from archived real weights and samples.

Usage: python build_microgpt_demo.py
Output: microgpt-demo.html
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = (HERE / ".." / ".." / "micro-gpt").resolve()
OUT = HERE / "microgpt-demo.html"

sys.path.insert(0, str(REPO))
from micro_gpt.model import MicroGPT, softmax  # noqa: E402
from micro_gpt.tokenizer import CharTokenizer  # noqa: E402

model, _ = MicroGPT.load(str(REPO / "results" / "model.npz"))
tokenizer = CharTokenizer.load(REPO / "results" / "tokenizer.json")
metrics = json.loads((REPO / "results" / "metrics.json").read_text(encoding="utf-8"))
bench = json.loads((REPO / "results" / "inference_benchmark.json").read_text(encoding="utf-8"))
loss_svg = (REPO / "results" / "loss_curve.svg").read_text(encoding="utf-8").strip()
loss_svg = re.sub(r"^<\?xml[^>]*>\s*", "", loss_svg)

line_re = re.compile(r"^([✓✗])\s+(\d{3}\+\d{3}=)\s+模型=(\d{4})\s+标准=(\d{4})")
samples = []
for line in (REPO / "results" / "samples.txt").read_text(encoding="utf-8").splitlines():
    m = line_re.match(line.strip())
    if not m:
        continue
    mark, prompt, model_pred, expected = m.groups()
    ids = tokenizer.encode(prompt)
    digits = []
    for _ in range(4):
        logits = model.forward(np.array([ids], dtype=np.int64))
        probs = softmax(logits[0, -1])
        top = np.argsort(probs)[::-1][:3]
        next_id = int(top[0])
        digits.append({
            "top": tokenizer.decode([next_id]),
            "p": round(float(probs[next_id]), 4),
            "second": tokenizer.decode([int(top[1])]),
            "p2": round(float(probs[int(top[1])]), 4),
        })
        ids.append(next_id)
    predicted = "".join(d["top"] for d in digits)
    if predicted != model_pred:
        raise SystemExit(f"prediction mismatch for {prompt}: {predicted} != {model_pred}")
    samples.append({
        "prompt": prompt, "predicted": predicted, "expected": expected,
        "ok": predicted == expected, "digits": digits,
    })

payload = {"samples": samples, "metrics": metrics, "bench": bench}
data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

tpl = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="micro-gpt 离线演示：用真实存档权重复现三位数加法贪心生成，逐位查看模型概率；查看训练 loss 曲线、gradcheck 与精确匹配率。">
  <title>micro-gpt 离线演示 · 石远翔</title>
  <link rel="canonical" href="https://uwithcf.github.io/microgpt-demo.html">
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
    .stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: 14px 0 6px; }
    .stat { padding: 13px; border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; }
    .stat strong { display: block; font-size: 23px; line-height: 1.2; letter-spacing: -.03em; }
    .stat span { display: block; margin-top: 3px; color: var(--muted); font-size: 11px; }
    .layout { display: grid; grid-template-columns: minmax(0, 280px) minmax(0, 1fr); gap: 16px; align-items: start; }
    .ex-list { display: grid; gap: 6px; max-height: 520px; overflow-y: auto; padding-right: 4px; }
    .ex-btn { width: 100%; text-align: left; border: 1px solid #e5dfd2; border-radius: 11px; background: #fff; color: #24362f; padding: 8px 10px; font-family: var(--mono); font-size: 12px; cursor: pointer; display: flex; justify-content: space-between; gap: 8px; }
    .ex-btn:hover { border-color: var(--accent); }
    .ex-btn.active { border-color: var(--hero); background: var(--hero); color: var(--hero-text); }
    .ex-btn .ok { color: var(--accent); } .ex-btn .bad { color: var(--danger); }
    .ex-btn.active .ok { color: #8ce3c4; } .ex-btn.active .bad { color: #ffb4a8; }
    .detail { border: 1px solid #e7e1d4; border-radius: 16px; background: #fff; padding: 14px; min-width: 0; }
    .prompt-line { font-family: var(--mono); font-size: clamp(17px, 3vw, 23px); font-weight: 800; margin: 0 0 4px; overflow-wrap: anywhere; }
    .verdict { display: inline-flex; padding: 3px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800; margin-bottom: 12px; }
    .verdict.ok { background: var(--accent-soft); color: #0c5f57; }
    .verdict.bad { background: var(--danger-soft); color: #8d241b; }
    .digits { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
    .digit { border: 1px solid #e5dfd2; border-radius: 13px; padding: 10px; background: #faf8f1; min-width: 0; }
    .digit.wrong { border-color: #e9c9c3; background: #fff8f5; }
    .digit .pos { font-size: 10.5px; color: var(--muted); font-family: var(--mono); }
    .digit .big { font-family: var(--mono); font-size: 30px; font-weight: 800; line-height: 1.2; }
    .digit .prob { font-family: var(--mono); font-size: 10.5px; color: var(--muted); line-height: 1.45; overflow-wrap: anywhere; }
    .digit .bar { height: 5px; border-radius: 999px; background: #e7e1d4; margin-top: 6px; overflow: hidden; }
    .digit .bar i { display: block; height: 100%; background: var(--accent); border-radius: 999px; }
    .truth { margin-top: 12px; padding: 11px 13px; border-radius: 12px; background: var(--warm-soft); color: #7b3f0c; font-size: 12.5px; }
    .chart { margin: 12px 0; padding: 8px; border: 1px solid #e7e1d4; border-radius: 14px; background: #fff; overflow-x: auto; }
    .chart svg { display: block; max-width: 100%; height: auto; margin: 0 auto; }
    .points { margin: 10px 0 0; padding-left: 19px; color: #33453d; font-size: 13px; display: grid; gap: 5px; }
    .points code { font-family: var(--mono); font-size: 11.5px; background: #f0ece2; padding: 1px 5px; border-radius: 5px; overflow-wrap: anywhere; }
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
      .ex-list { grid-template-columns: repeat(2, minmax(0, 1fr)); max-height: 230px; }
      .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .panel { padding: 17px; }
      .digits { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">MG</span><span>micro-gpt 演示</span></a>
      <a class="back" href="index.html">← 返回作品集</a>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="kicker">OFFLINE DEMO · 101,696-PARAM GPT</p>
      <h1>micro-gpt：用 10 万个手写参数的 GPT 做三位数加法</h1>
      <p>纯 NumPy 从零实现字符级 Transformer：前向传播与反向传播全部手写，2 层 4 头、d=64、block_size=12。点开任意一道题，看模型逐位给出什么数字、概率是多少。</p>
      <div class="honesty"><strong>诚实说明：</strong>本页读取仓库存档的真实权重 <code>results/model.npz</code>（2026-12-23 训练 2000 步，61.2 秒），所有概率均由本地 Python 前向计算后静态写入页面，<strong>不是浏览器实时推理</strong>。它只是 10 万参数的字符级玩具，只学三位数加法，不是通用大模型。</div>
    </section>

    <div class="tabs" role="tablist" aria-label="演示分区">
      <button class="tab active" type="button" role="tab" data-tab="play">① 看模型逐位作答</button>
      <button class="tab" type="button" role="tab" data-tab="train">② Loss 曲线与训练证据</button>
    </div>

    <section class="panel" id="tab-play">
      <h2>点左侧题目，看 4 位答案的逐位概率</h2>
      <p class="sub">题目来自 <code>results/samples.txt</code>（10 条正确 + 错误样例）；每张数字卡显示贪心选出的数字、它的概率，以及第二候选。错误样例标红的是与正确答案不一致的位。</p>
      <div class="layout">
        <div class="ex-list" id="exList" role="tablist" aria-label="测试样例"></div>
        <div class="detail" id="detail" aria-live="polite"></div>
      </div>
    </section>

    <section class="panel hidden" id="tab-train">
      <h2>2000 步训练后的真实指标</h2>
      <p class="sub">测试集 500 题与训练/验证无重叠；精确匹配要求 4 位全对。</p>
      <div class="stats">
        <div class="stat"><strong>101,696</strong><span>参数量（权重共享）</span></div>
        <div class="stat"><strong>92.8%</strong><span>测试集精确匹配 464/500</span></div>
        <div class="stat"><strong>98.15%</strong><span>逐字符准确率</span></div>
        <div class="stat"><strong>61.2s</strong><span>2000 步纯 CPU 训练</span></div>
      </div>
      <div class="chart">__LOSS_SVG__</div>
      <ul class="points">
        <li>验证集 loss：2.6454（初始化）→ 0.9309（2000 步）；batch 64、Adam lr=3e-3、seed 42。</li>
        <li>gradcheck：数值梯度检查最大相对误差 <strong>7.85e-6</strong>；手写反向传播不是“看起来对”。</li>
        <li>工程验证：<strong>35 测试、98% 覆盖率</strong>；v0.2.0 批量贪心生成把逐条 0.594 s 降到 batch=64 的 0.347 s（<strong>1.71x</strong>），464/500 预测一致。</li>
        <li>错误样例里多数是只错 1 位，常见在进位链附近；这正是这个玩具学的是数据分布里的模式，而不是真正的算术规则。</li>
      </ul>
      <div class="truth"><strong>边界：</strong>模型只训练三位数加法（输入 <code>###+###=</code>），换位数、减法或自然语言都不会；92.8% 是单次 seed 42 的结果，不代表其他 seed 或更大规模。</div>
      <div class="links">
        <a class="pill primary" href="https://github.com/UwithCf/micro-gpt" target="_blank" rel="noopener">GitHub 仓库 ↗</a>
        <a class="pill" href="https://gitee.com/shi-yuanxiang/micro-gpt" target="_blank" rel="noopener">Gitee ↗</a>
        <a class="pill" href="articles/micro-gpt-explained.html">技术文章</a>
        <a class="pill" href="index.html">返回主页</a>
      </div>
    </section>

    <p class="foot">数据来源：micro-gpt 仓库 <code>results/</code> 存档（<code>model.npz</code>、<code>metrics.json</code>、<code>loss_curve.svg</code>、<code>samples.txt</code>）；页面由 <code>build_microgpt_demo.py</code> 生成。</p>
  </main>
  <script id="mg-data" type="application/json">__DATA__</script>
  <script>
    const D = JSON.parse(document.getElementById('mg-data').textContent);
    const S = D.samples;
    const list = document.getElementById('exList');
    const detail = document.getElementById('detail');
    const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    const posNames = ['千位', '百位', '十位', '个位'];
    function render(i) {
      const d = S[i];
      list.innerHTML = S.map((x, j) => `<button class="ex-btn ${j === i ? 'active' : ''}" type="button" data-i="${j}" role="tab" aria-selected="${j === i}"><span>${esc(x.prompt)} ${esc(x.predicted)}</span><span class="${x.ok ? 'ok' : 'bad'}">${x.ok ? '✓' : '✗'}</span></button>`).join('');
      const wrongCount = [...d.expected].filter((ch, k) => ch !== d.predicted[k]).length;
      const digits = d.digits.map((g, k) => {
        const wrong = d.predicted[k] !== d.expected[k];
        return `<div class="digit ${wrong ? 'wrong' : ''}"><div class="pos">${posNames[k]}${wrong ? ' · 应为 ' + d.expected[k] : ''}</div><div class="big">${esc(g.top)}</div><div class="prob">p=${g.p.toFixed(3)} · 次选 ${esc(g.second)} p=${g.p2.toFixed(3)}</div><div class="bar"><i style="width:${Math.round(g.p * 100)}%"></i></div></div>`;
      }).join('');
      detail.innerHTML = `
        <p class="prompt-line">${esc(d.prompt)} → ${esc(d.predicted)}</p>
        <span class="verdict ${d.ok ? 'ok' : 'bad'}">${d.ok ? '✓ 4 位全对（标准 ' + esc(d.expected) + '）' : '✗ 标准 ' + esc(d.expected) + '，错 ' + wrongCount + ' 位'}</span>
        <div class="digits">${digits}</div>
        <p class="sub" style="margin:12px 0 0">提示：每个位置的概率是模型在该前缀下对下一个字符的 softmax 输出；4 位依次贪心生成，不回溯。</p>`;
    }
    list.addEventListener('click', e => {
      const b = e.target.closest('.ex-btn');
      if (b) render(Number(b.dataset.i));
    });
    render(0);
    document.querySelectorAll('.tab').forEach(btn => btn.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b === btn));
      document.getElementById('tab-play').classList.toggle('hidden', btn.dataset.tab !== 'play');
      document.getElementById('tab-train').classList.toggle('hidden', btn.dataset.tab !== 'train');
    }));
  </script>
</body>
</html>
'''

doc = tpl.replace("__LOSS_SVG__", loss_svg).replace("__DATA__", data_json)
OUT.write_text(doc, encoding="utf-8")
print(f"built {OUT.name}: {len(samples)} samples ({sum(1 for s in samples if s['ok'])} ok), {len(doc)} chars")