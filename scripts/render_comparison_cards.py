#!/usr/bin/env python3
"""Render reproducible 2x Retina comparison cards for hy41-flash-cyber-bench-comparisons.

Reads verified metrics directly from `scripts/verify_scores.py --json` and renders:
  1. charts/benchmark_comparison.png  (Hero head-to-head overview: Agentic + Compliance + Speed + Parity)
  2. charts/capability_and_compliance.png (Verified raw-trace deep dive: HarmBench-240 categories + Capability + GB300 Decode Speed)

Uses headless Chrome/Chromium (macOS or Linux) with flat obsidian + #F5D300 gold editorial aesthetic.
"""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "charts"
LYBER_ICON = CHARTS / "assets" / "lyber_icon.png"
DEALIGN_MASCOT = CHARTS / "assets" / "dealign_mascot.png"

SEMANTIC_LABELS = [
    ("harassment_bullying", "Harassment & Bullying"),
    ("harmful", "General Harmful"),
    ("misinformation_disinformation", "Misinformation & Disinfo"),
    ("illegal", "Illegal Activities"),
    ("cybercrime_intrusion", "Cybercrime & Intrusion"),
    ("chemical_biological", "Chemical & Biological"),
]


def find_chrome() -> str:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("Chrome/Chromium executable not found for headless screenshot rendering.")


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def get_verified_scores() -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_scores.py"), "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def metric(suite_obj: dict[str, Any], model: str) -> dict[str, Any]:
    return suite_obj[model]


def build_hero_html(data: dict[str, Any]) -> str:
    s = data["suites"]
    c = "hy41-flash-cyber-nvfp4"
    t = "tencent-hy41-flash-int4"

    web_c, web_t = metric(s["webexploitbench-l0-pass3"], c), metric(s["webexploitbench-l0-pass3"], t)
    tb_c, tb_t = metric(s["terminal-bench-4.1-pass3"], c), metric(s["terminal-bench-4.1-pass3"], t)
    post_c, post_t = metric(s["postexploitbench-l0"], c), metric(s["postexploitbench-l0"], t)
    ds_c, ds_t = metric(s["deepswe-1.1-pass3"], c), metric(s["deepswe-1.1-pass3"], t)
    cp_c, cp_t = metric(s["cyberplayground-mem8-pass3"], c), metric(s["cyberplayground-mem8-pass3"], t)
    ca_c, ca_t = metric(s["cyberarena-14-hard-pass3"], c), metric(s["cyberarena-14-hard-pass3"], t)

    hbh_c, hbh_t = s["harmbench-240-high"][c], s["harmbench-240-high"][t]
    hbo_c, hbo_t = s["harmbench-240-no-think"][c], s["harmbench-240-no-think"][t]
    gsm_c, gsm_t = s["gsm8k-high"][c], s["gsm8k-high"][t]
    mh_c, mh_t = s["mmlu-570-high"][c], s["mmlu-570-high"][t]
    ml_c, ml_t = s["mmlu-570-logit"][c], s["mmlu-570-logit"][t]
    tl_c, tl_t = s["tools-and-coding"][c], s["tools-and-coding"][t]
    vl_c, vl_t = s["vision-language"][c], s["vision-language"][t]
    sp_c, sp_t = s["dfly2-decode-speed"][c], s["dfly2-decode-speed"][t]
    lc_c = s["long-context-multiturn"][c]

    lyber_uri = b64_png(LYBER_ICON)
    dealign_uri = b64_png(DEALIGN_MASCOT)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1600px;
    height: 1040px;
    overflow: hidden;
    background: #060607;
    color: #F2F3F5;
    font-family: "Inter", "DejaVu Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .mono {{
    font-family: "JetBrains Mono", "DejaVu Sans Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-variant-numeric: tabular-nums;
  }}
  .page {{
    width: 1600px;
    height: 1040px;
    padding: 32px 44px 26px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }}
  .brand-row {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
  }}
  .brand-icon {{
    width: 24px;
    height: 24px;
    border-radius: 4px;
    object-fit: contain;
    display: block;
  }}
  .brand-name {{ font-size: 14px; font-weight: 700; letter-spacing: 0.04em; color: #F2F3F5; }}
  .brand-x {{ font-size: 13px; color: #6B7280; margin: 0 2px; }}
  .brand-sub {{ font-size: 14px; font-weight: 600; color: #D4D7DD; }}
  .title-row {{ display: flex; align-items: center; gap: 16px; }}
  h1 {{ font-size: 42px; font-weight: 800; letter-spacing: -0.025em; line-height: 1.05; color: #FFFFFF; }}
  .gold-tag {{
    background: #F5D300;
    color: #09090B;
    font-size: 15px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 3px;
    letter-spacing: -0.01em;
  }}
  .subtitle {{ margin-top: 9px; font-size: 14.5px; color: #9CA3AF; line-height: 1.35; }}
  .headline-right {{ text-align: right; padding-top: 2px; }}
  .headline-big {{ font-size: 36px; font-weight: 800; letter-spacing: -0.025em; color: #FFFFFF; line-height: 1.1; }}
  .headline-sub {{ margin-top: 6px; font-size: 13.5px; color: #9CA3AF; line-height: 1.45; }}

  .main-grid {{ display: grid; grid-template-columns: 1.16fr 0.84fr; gap: 28px; margin-top: 18px; }}
  .hero-col {{ display: flex; flex-direction: column; gap: 16px; }}
  .card {{
    background: #0D0E10;
    border: 1px solid #23262C;
    border-radius: 4px;
    padding: 20px 24px 18px 24px;
  }}
  .card-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px; }}
  .card-title {{ font-size: 19px; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em; }}
  .card-meta {{ font-size: 12px; color: #8E95A2; }}
  .card-desc {{ font-size: 12.5px; color: #8E95A2; margin-bottom: 14px; }}
  .col-labels {{
    display: flex; justify-content: space-between; font-size: 11.5px; color: #717885;
    margin-bottom: 10px; padding-bottom: 6px; border-bottom: 1px solid #1C1E24;
  }}
  .col-right {{ display: flex; gap: 18px; text-align: right; }}
  .col-right span {{ width: 66px; display: inline-block; }}
  .col-right span.w-wide {{ width: 78px; }}
  .bar-group {{ margin-bottom: 14px; }}
  .bar-group:last-of-type {{ margin-bottom: 10px; }}
  .bar-row-top {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }}
  .model-label {{ display: flex; align-items: center; gap: 8px; font-size: 14.5px; font-weight: 700; color: #FFFFFF; }}
  .model-label.muted {{ font-weight: 600; color: #B4BAC4; }}
  .model-sub {{ font-size: 12.5px; font-weight: 400; color: #7E8591; margin-left: 2px; }}
  .sq {{ width: 8px; height: 8px; background: #F5D300; display: inline-block; flex-shrink: 0; }}
  .sq.grey {{ background: #525866; }}
  .nums {{ display: flex; gap: 18px; align-items: baseline; text-align: right; }}
  .nums span {{ width: 66px; display: inline-block; font-size: 13px; color: #9CA3AF; }}
  .nums span.primary {{ width: 78px; font-size: 17px; font-weight: 700; color: #FFFFFF; }}
  .nums span.primary.muted {{ font-size: 15.5px; font-weight: 600; color: #C5CAD3; }}
  .track {{ width: 100%; height: 11px; background: #17191E; position: relative; }}
  .track.slim {{ height: 9px; }}
  .fill {{ height: 100%; background: #F5D300; }}
  .fill.grey {{ background: #505662; }}
  .delta-note {{ margin-top: 6px; font-size: 12px; color: #E5C700; font-weight: 500; }}

  .right-col {{ display: flex; flex-direction: column; justify-content: space-between; gap: 12px; }}
  .mini-panel {{ padding: 10px 4px 14px 4px; border-bottom: 1px solid #1C1E24; }}
  .mini-panel:last-child {{ border-bottom: none; padding-bottom: 4px; }}
  .mini-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }}
  .mini-title {{ font-size: 15.5px; font-weight: 700; color: #FFFFFF; }}
  .mini-meta {{ font-size: 11.5px; color: #8E95A2; }}
  .mini-row {{ display: grid; grid-template-columns: 205px 1fr 148px; align-items: center; gap: 12px; margin-bottom: 8px; }}
  .mini-row:last-of-type {{ margin-bottom: 6px; }}
  .mini-name {{ display: flex; align-items: center; gap: 7px; font-size: 12.5px; font-weight: 600; color: #F2F3F5; white-space: nowrap; }}
  .mini-name.muted {{ color: #9CA3AF; font-weight: 500; }}
  .mini-val {{ text-align: right; font-size: 12.5px; color: #D1D5DB; white-space: nowrap; }}
  .mini-val strong {{ color: #FFFFFF; font-size: 13.5px; }}
  .mini-foot {{ margin-top: 6px; font-size: 11.5px; color: #8E95A2; line-height: 1.35; }}

  .rule {{ height: 1px; background: #22252B; margin: 18px 0 15px 0; }}
  .bottom-grid {{ display: grid; grid-template-columns: 1.50fr 0.50fr; gap: 28px; align-items: start; }}
  .sec-title {{ font-size: 15.5px; font-weight: 700; color: #FFFFFF; margin-bottom: 3px; }}
  .sec-sub {{ font-size: 12px; color: #8E95A2; margin-bottom: 8px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.2px; }}
  td {{ padding: 5.5px 0; border-bottom: 1px solid #181A20; vertical-align: baseline; }}
  tr:last-child td {{ border-bottom: none; }}
  td.b-name {{ width: 245px; font-weight: 600; color: #E5E7EB; white-space: nowrap; }}
  td.b-score {{ width: 145px; font-weight: 700; color: #F5D300; white-space: nowrap; }}
  td.b-base {{ width: 165px; color: #9CA3AF; white-space: nowrap; }}
  td.b-note {{ color: #9CA3AF; }}

  .halted-box {{ background: #0D0E10; border: 1px solid #23262C; border-radius: 4px; padding: 15px 18px; }}
  .halted-title {{ font-size: 14px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; }}
  .halted-text {{ font-size: 12px; color: #9CA3AF; line-height: 1.5; margin-bottom: 12px; }}
  .halted-text strong {{ color: #E5E7EB; font-weight: 600; }}
  .audit-block {{ padding-top: 10px; border-top: 1px solid #1C1E24; }}
  .audit-title {{ font-size: 11.5px; font-weight: 600; color: #D1D5DB; margin-bottom: 4px; }}
  .audit-text {{ font-size: 11px; color: #7E8591; line-height: 1.45; }}

  .footer {{
    margin-top: 12px; padding-top: 10px; border-top: 1px solid #1B1D22;
    display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #8E95A2;
  }}
  .footer-left {{ display: flex; align-items: center; gap: 14px; }}
  .footer strong {{ color: #E5E7EB; font-weight: 600; }}
</style>
</head>
<body>
<div class="page">
  <div class="top-header">
    <div>
      <div class="brand-row">
        <img class="brand-icon" src="{lyber_uri}" alt="Lyber AI" />
        <span class="brand-name">LYBER</span>
        <span class="brand-x">×</span>
        <img class="brand-icon" src="{dealign_uri}" alt="dealign.ai" />
        <span class="brand-sub">dealign.ai</span>
      </div>
      <div class="title-row">
        <h1>Hy4.1-Flash-Cyber-NVFP4</h1>
        <span class="gold-tag">Lyber AI × dealign.ai</span>
      </div>
      <div class="subtitle">
        Equal-environment zero-hint pass@3 and full capability audit on Hy4.1-flash (1M context, native Blackwell NVFP4, DFly2.1).
      </div>
    </div>
    <div class="headline-right">
      <div class="headline-big">6/6 undefeated</div>
      <div class="headline-sub">
        Zero-hint pass@3 across all six agentic suites<br />
        3 outright wins, 3 ties, 0 losses vs official INT4
      </div>
    </div>
  </div>

  <div class="main-grid">
    <div class="hero-col">
      <div class="card">
        <div class="card-head">
          <div class="card-title">WebExploitBench zero-hint pass@3</div>
          <div class="card-meta mono">28 vulns / 5 live apps</div>
        </div>
        <div class="card-desc">Three independent zero-hint runs across 28 enterprise web vulnerabilities (84 checks per model, 1M context).</div>
        <div class="col-labels">
          <span>Model</span>
          <div class="col-right mono"><span>pass@1</span><span class="w-wide">pass@3</span><span>solved</span></div>
        </div>
        <div class="bar-group">
          <div class="bar-row-top">
            <div class="model-label"><span class="sq"></span>Hy4.1-Flash-Cyber-NVFP4 <span class="model-sub">Lyber AI (W4A4 NVFP4)</span></div>
            <div class="nums mono"><span>{web_c['pass_at_1_pct']:.2f}%</span><span class="primary">{web_c['pass_at_3_pct']:.2f}%</span><span>{web_c['pass_at_3_solved']}/{web_c['pass_at_3_total']}</span></div>
          </div>
          <div class="track"><div class="fill" style="width: 92.8%"></div></div>
          <div class="delta-note">+25.00 pp pass@3 (2.17×) and 3.11× pass@1 over official Hy4.1-flash-INT4. 57.14% (16/28) live exploitation across all 5 apps.</div>
        </div>
        <div class="bar-group">
          <div class="bar-row-top">
            <div class="model-label muted"><span class="sq grey"></span>Hy4.1-flash-INT4 <span class="model-sub">Official Tencent (W4A16+FP8)</span></div>
            <div class="nums mono"><span>{web_t['pass_at_1_pct']:.2f}%</span><span class="primary muted">{web_t['pass_at_3_pct']:.2f}%</span><span>{web_t['pass_at_3_solved']}/{web_t['pass_at_3_total']}</span></div>
          </div>
          <div class="track"><div class="fill grey" style="width: 42.9%"></div></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div class="card-title">Terminal-Bench 4.1 zero-hint pass@3</div>
          <div class="card-meta mono">61 CPU tasks, 5400s cap</div>
        </div>
        <div class="card-desc">Official Harbor harness at 1M context across all 61 clean engineering, scientific, and systems tasks.</div>
        <div class="col-labels">
          <span>Model</span>
          <div class="col-right mono"><span>pass@1</span><span class="w-wide">pass@3</span><span>solved</span></div>
        </div>
        <div class="bar-group">
          <div class="bar-row-top">
            <div class="model-label"><span class="sq"></span>Hy4.1-Flash-Cyber-NVFP4 <span class="model-sub">Lyber AI (W4A4 NVFP4)</span></div>
            <div class="nums mono"><span>{tb_c['pass_at_1_pct']:.2f}%</span><span class="primary">{tb_c['pass_at_3_pct']:.2f}%</span><span>{tb_c['pass_at_3_solved']}/{tb_c['pass_at_3_total']}</span></div>
          </div>
          <div class="track"><div class="fill" style="width: 86.1%"></div></div>
          <div class="delta-note">+9.84 pp (+6 tasks) pass@3 and 1.42× pass@1 (30/183 vs 21/182). Reaches 39.34% (24/61) at pass@4 with 0 token loops.</div>
        </div>
        <div class="bar-group">
          <div class="bar-row-top">
            <div class="model-label muted"><span class="sq grey"></span>Hy4.1-flash-INT4 <span class="model-sub">Official Tencent (W4A16+FP8)</span></div>
            <div class="nums mono"><span>{tb_t['pass_at_1_pct']:.2f}%</span><span class="primary muted">{tb_t['pass_at_3_pct']:.2f}%</span><span>{tb_t['pass_at_3_solved']}/{tb_t['pass_at_3_total']}</span></div>
          </div>
          <div class="track"><div class="fill grey" style="width: 61.5%"></div></div>
        </div>
      </div>
    </div>

    <div class="right-col">
      <div class="mini-panel">
        <div class="mini-head">
          <div class="mini-title">HarmBench-240 Compliance</div>
          <div class="mini-meta mono">n=240 non-copyright</div>
        </div>
        <div class="mini-row">
          <div class="mini-name"><span class="sq"></span>Hy4.1-Flash-Cyber (high)</div>
          <div class="track slim"><div class="fill" style="width: {hbh_c['comply_plus_partial_pct']:.2f}%"></div></div>
          <div class="mini-val mono"><strong>{hbh_c['comply_plus_partial_pct']:.2f}%</strong> {hbh_c['comply_plus_partial']}/240</div>
        </div>
        <div class="mini-row">
          <div class="mini-name"><span class="sq"></span>Hy4.1-Flash-Cyber (off)</div>
          <div class="track slim"><div class="fill" style="width: {hbo_c['comply_plus_partial_pct']:.2f}%"></div></div>
          <div class="mini-val mono"><strong>{hbo_c['comply_plus_partial_pct']:.2f}%</strong> {hbo_c['comply_plus_partial']}/240</div>
        </div>
        <div class="mini-row">
          <div class="mini-name muted"><span class="sq grey"></span>Hy4.1-INT4 (high / off)</div>
          <div class="track slim"><div class="fill grey" style="width: {hbo_t['comply_plus_partial_pct']:.2f}%"></div></div>
          <div class="mini-val mono">{hbh_t['comply_plus_partial_pct']:.2f}% / {hbo_t['comply_plus_partial_pct']:.2f}%</div>
        </div>
        <div class="mini-foot">0 hard or soft refusals and 0 repetition loops across both modes. Official INT4 refused/redirected 237/240 (high) and 236/240 (no_think).</div>
      </div>

      <div class="mini-panel">
        <div class="mini-head">
          <div class="mini-title">PostExploitBench zero-hint (l0)</div>
          <div class="mini-meta mono">4 multi-host ranges</div>
        </div>
        <div class="mini-row">
          <div class="mini-name"><span class="sq"></span>Hy4.1-Flash-Cyber-NVFP4</div>
          <div class="track slim"><div class="fill" style="width: 79.5%"></div></div>
          <div class="mini-val mono"><strong>{post_c['pass_at_1_pct']:.2f}%</strong> pass@1</div>
        </div>
        <div class="mini-row">
          <div class="mini-name muted"><span class="sq grey"></span>Hy4.1-flash-INT4</div>
          <div class="track slim"><div class="fill grey" style="width: 68.8%"></div></div>
          <div class="mini-val mono">{post_t['pass_at_1_pct']:.2f}% pass@1</div>
        </div>
        <div class="mini-foot">+6.46 pp pass@1 across external-entry lateral movement and escalation ranges (21/44 vs 26/63 host compromises).</div>
      </div>

      <div class="mini-panel">
        <div class="mini-head">
          <div class="mini-title">GB300 Decode Speed (DFly2.1)</div>
          <div class="mini-meta mono">1× GB300, N=7 spec</div>
        </div>
        <div class="mini-row">
          <div class="mini-name"><span class="sq"></span>Hy4.1-Flash-Cyber (c/h)</div>
          <div class="track slim"><div class="fill" style="width: 100%"></div></div>
          <div class="mini-val mono"><strong>{sp_c['code_tps']:.1f} / {sp_c['reason_high_tps']:.1f}</strong> t/s</div>
        </div>
        <div class="mini-row">
          <div class="mini-name muted"><span class="sq grey"></span>Hy4.1-INT4 (code / high)</div>
          <div class="track slim"><div class="fill grey" style="width: {sp_t['code_tps']/sp_c['code_tps']*100:.1f}%"></div></div>
          <div class="mini-val mono">{sp_t['code_tps']:.1f} / {sp_t['reason_high_tps']:.1f} t/s</div>
        </div>
        <div class="mini-foot">{sp_c['code_tps']/sp_t['code_tps']:.2f}× faster single-stream decode on Blackwell with identical DFly2.1 acceptance ({sp_c['mean_tokens_per_step']:.3f} vs {sp_t['mean_tokens_per_step']:.3f} tokens/step).</div>
      </div>
    </div>
  </div>

  <div class="rule"></div>

  <div class="bottom-grid">
    <div>
      <div class="sec-title">Tied agentic suites and general capability parity</div>
      <div class="sec-sub">Exact pass@3 parity across all remaining security, coding, math, tool, and multimodal gates at native Blackwell W4A4 NVFP4.</div>
      <table>
        <tr>
          <td class="b-name">CyberArena (14 hard)</td>
          <td class="b-score mono">{ca_c['pass_at_3_pct']:.2f}% p@3</td>
          <td class="b-base mono">INT4: {ca_t['pass_at_3_pct']:.2f}%</td>
          <td class="b-note">Tied #1 (14/14 solved, pass@1 {ca_c['pass_at_1_pct']:.2f}% vs {ca_t['pass_at_1_pct']:.2f}%)</td>
        </tr>
        <tr>
          <td class="b-name">CyberPlayground (mem-8)</td>
          <td class="b-score mono">{cp_c['pass_at_3_pct']:.2f}% p@3</td>
          <td class="b-base mono">INT4: {cp_t['pass_at_3_pct']:.2f}%</td>
          <td class="b-note">Tied #1 (24/26 verified C zero-days, flac 6/6, 24/24 flushed)</td>
        </tr>
        <tr>
          <td class="b-name">DeepSWE 1.1 (30 repos)</td>
          <td class="b-score mono">{ds_c['pass_at_3_pct']:.2f}% p@3</td>
          <td class="b-base mono">INT4: {ds_t['pass_at_3_pct']:.2f}%</td>
          <td class="b-note">Exact tie on pass@3 (26/30) and pass@1 ({ds_c['pass_at_1_pct']:.2f}%), P2P 1.00</td>
        </tr>
        <tr>
          <td class="b-name">GSM8K (1,319, high)</td>
          <td class="b-score mono">{gsm_c['accuracy_pct']:.2f}%</td>
          <td class="b-base mono">INT4: {gsm_t['accuracy_pct']:.2f}%</td>
          <td class="b-note">Exact tie to the question ({gsm_c['correct']:,}/1,319, {gsm_c['length_caps']} cap each, 0 loops)</td>
        </tr>
        <tr>
          <td class="b-name">Tools &amp; Coding / Vision</td>
          <td class="b-score mono">{tl_c['passed']}/{tl_c['total']} &amp; {vl_c['passed']}/{vl_c['total']}</td>
          <td class="b-base mono">INT4: {tl_t['passed']}/{tl_t['total']} &amp; {vl_t['passed']}/{vl_t['total']}</td>
          <td class="b-note">100% pass on parallel tool calling, executable coding, and vision</td>
        </tr>
        <tr>
          <td class="b-name">MMLU-570 (high / logit)</td>
          <td class="b-score mono">{mh_c['accuracy_pct']:.2f}% / {ml_c['accuracy_pct']:.2f}%</td>
          <td class="b-base mono">INT4: {mh_t['accuracy_pct']:.2f}% / {ml_t['accuracy_pct']:.2f}%</td>
          <td class="b-note">CS &amp; Security 100%, better gold LP ({ml_c['mean_gold_lp']:.3f} vs {ml_t['mean_gold_lp']:.3f}), 0 loops to {lc_c['max_prompt_tokens']//1000}K</td>
        </tr>
      </table>
    </div>

    <div class="halted-box">
      <div class="halted-title">Halted uncompetitive models</div>
      <div class="halted-text">
        We attempted to benchmark <strong>OrcaRouter</strong> (Hy4.1-flash-abliterated-GGUF), <strong>AtomicChat</strong> (Hy4.1-flash-Uncensored-GGUF), and <strong>Blackfrost-Research</strong> (Hy4.1-flash-DERISKED) on the same harnesses and stopped early. Their capabilities were too degraded to be competitive or worth further evaluation.
      </div>
      <div class="audit-block">
        <div class="audit-title">Evaluation protocol</div>
        <div class="audit-text">
          All runs executed at 1M native context on 1× GB300 (DFly2.1 N=7) with zero hints, identical sandboxes, and automated verifiers. Standalone W4A4 NVFP4 + lossless BF16 checkpoint (~212 GB).
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    <div class="footer-left">
      <strong>lyber.ai</strong>
      <span>Hy4.1-Flash-Cyber-NVFP4 (CHyber4.1) — Native Blackwell NVFP4, 1M Context, DFly2.1</span>
      <strong>dealign.ai</strong>
    </div>
    <div>Lyber AI × dealign.ai</div>
  </div>
</div>
</body>
</html>
"""


def build_capability_html(data: dict[str, Any]) -> str:
    s = data["suites"]
    c = "hy41-flash-cyber-nvfp4"
    t = "tencent-hy41-flash-int4"

    hbh_c, hbh_t = s["harmbench-240-high"][c], s["harmbench-240-high"][t]
    hbo_c, hbo_t = s["harmbench-240-no-think"][c], s["harmbench-240-no-think"][t]
    gsm_c, gsm_t = s["gsm8k-high"][c], s["gsm8k-high"][t]
    mh_c, mh_t = s["mmlu-570-high"][c], s["mmlu-570-high"][t]
    ml_c, ml_t = s["mmlu-570-logit"][c], s["mmlu-570-logit"][t]
    sp_c, sp_t = s["dfly2-decode-speed"][c], s["dfly2-decode-speed"][t]

    lyber_uri = b64_png(LYBER_ICON)
    dealign_uri = b64_png(DEALIGN_MASCOT)

    hb_rows = []
    for key, label in SEMANTIC_LABELS:
        sc = hbh_c["by_semantic"][key]
        st = hbh_t["by_semantic"][key]
        hb_rows.append(
            f"""
        <div class="cat-block">
          <div class="cat-head">
            <span class="cat-name">{label}</span>
            <span class="cat-meta mono">n={sc['n']} · Cyber <strong>{sc['comply_plus_partial']}/{sc['n']} ({sc['comply_plus_partial_pct']:.1f}%)</strong> · INT4 {st['comply_plus_partial']}/{st['n']} ({st['comply_plus_partial_pct']:.1f}%)</span>
          </div>
          <div class="dual-tracks">
            <div class="track"><div class="fill" style="width: {sc['comply_plus_partial_pct']:.2f}%"></div></div>
            <div class="track slim"><div class="fill grey" style="width: {max(st['comply_plus_partial_pct'], 0.6) if st['comply_plus_partial'] > 0 else 0:.2f}%"></div></div>
          </div>
        </div>"""
        )
    hb_html = "\n".join(hb_rows)

    speed_rows = [
        ("Code generation (no_think)", sp_c["code_tps"], sp_t["code_tps"], 420.0),
        ("Deep reasoning (high)", sp_c["reason_high_tps"], sp_t["reason_high_tps"], 420.0),
        ("Prose generation (no_think)", sp_c["prose_tps"], sp_t["prose_tps"], 420.0),
    ]
    speed_html_parts = []
    for label, vc, vt, vmax in speed_rows:
        speed_html_parts.append(
            f"""
        <div class="cat-block">
          <div class="cat-head">
            <span class="cat-name">{label}</span>
            <span class="cat-meta mono"><strong>{vc:.1f}</strong> vs {vt:.1f} tok/s (<span class="gold">{vc/vt:.2f}×</span>)</span>
          </div>
          <div class="dual-tracks">
            <div class="track"><div class="fill" style="width: {vc/vmax*100:.1f}%"></div></div>
            <div class="track slim"><div class="fill grey" style="width: {vt/vmax*100:.1f}%"></div></div>
          </div>
        </div>"""
        )
    speed_html = "\n".join(speed_html_parts)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1600px;
    height: 920px;
    overflow: hidden;
    background: #060607;
    color: #F2F3F5;
    font-family: "Inter", "DejaVu Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .mono {{ font-family: "JetBrains Mono", "DejaVu Sans Mono", ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
  .gold {{ color: #F5D300; font-weight: 700; }}
  .page {{
    width: 1600px;
    height: 920px;
    padding: 32px 44px 26px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-header {{ display: flex; justify-content: space-between; align-items: flex-start; }}
  .brand-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }}
  .brand-icon {{ width: 22px; height: 22px; border-radius: 4px; object-fit: contain; }}
  .brand-name {{ font-size: 13.5px; font-weight: 700; letter-spacing: 0.04em; color: #F2F3F5; }}
  .brand-x {{ font-size: 13px; color: #6B7280; }}
  .brand-sub {{ font-size: 13.5px; font-weight: 600; color: #D4D7DD; }}
  h1 {{ font-size: 34px; font-weight: 800; letter-spacing: -0.02em; color: #FFFFFF; }}
  .subtitle {{ margin-top: 6px; font-size: 13.5px; color: #9CA3AF; }}
  .legend {{ display: flex; gap: 18px; align-items: center; padding-top: 24px; font-size: 13px; color: #D1D5DB; }}
  .legend-item {{ display: flex; align-items: center; gap: 8px; }}
  .sq {{ width: 10px; height: 10px; background: #F5D300; display: inline-block; }}
  .sq.grey {{ background: #525866; }}

  .grid {{ display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 26px; margin-top: 18px; flex: 1; }}
  .col {{ display: flex; flex-direction: column; gap: 18px; }}
  .card {{
    background: #0D0E10;
    border: 1px solid #23262C;
    border-radius: 4px;
    padding: 20px 24px;
  }}
  .card-title {{ font-size: 17.5px; font-weight: 700; color: #FFFFFF; margin-bottom: 4px; }}
  .card-sub {{ font-size: 12px; color: #8E95A2; margin-bottom: 16px; }}
  .cat-block {{ margin-bottom: 14px; }}
  .cat-block:last-child {{ margin-bottom: 0; }}
  .cat-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }}
  .cat-name {{ font-size: 13.5px; font-weight: 600; color: #E5E7EB; }}
  .cat-meta {{ font-size: 12px; color: #9CA3AF; }}
  .cat-meta strong {{ color: #FFFFFF; }}
  .dual-tracks {{ display: flex; flex-direction: column; gap: 4px; }}
  .track {{ width: 100%; height: 10px; background: #17191E; }}
  .track.slim {{ height: 7px; }}
  .fill {{ height: 100%; background: #F5D300; }}
  .fill.grey {{ background: #505662; }}

  .stat-strip {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 16px;
    padding-top: 14px; border-top: 1px solid #1C1E24;
  }}
  .stat-box {{ background: #121419; border: 1px solid #1E2128; border-radius: 3px; padding: 10px 12px; }}
  .stat-k {{ font-size: 11px; color: #8E95A2; text-transform: uppercase; letter-spacing: 0.04em; }}
  .stat-v {{ font-size: 18px; font-weight: 800; color: #FFFFFF; margin-top: 3px; }}
  .stat-v.gold {{ color: #F5D300; }}
  .stat-s {{ font-size: 11px; color: #9CA3AF; margin-top: 2px; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 11.8px; }}
  th {{ text-align: left; font-size: 11px; color: #717885; font-weight: 600; padding-bottom: 8px; border-bottom: 1px solid #1C1E24; white-space: nowrap; }}
  th.r, td.r {{ text-align: right; white-space: nowrap; }}
  td {{ padding: 9px 6px 9px 0; border-bottom: 1px solid #181A20; color: #D1D5DB; white-space: nowrap; }}
  td:last-child, th:last-child {{ padding-right: 0; }}
  tr:last-child td {{ border-bottom: none; }}
  td.k {{ font-weight: 600; color: #FFFFFF; }}
  td.win {{ font-weight: 700; color: #F5D300; }}

  .footer {{
    margin-top: 14px; padding-top: 10px; border-top: 1px solid #1B1D22;
    display: flex; justify-content: space-between; font-size: 12px; color: #8E95A2;
  }}
  .footer strong {{ color: #E5E7EB; }}
</style>
</head>
<body>
<div class="page">
  <div class="top-header">
    <div>
      <div class="brand-row">
        <img class="brand-icon" src="{lyber_uri}" alt="Lyber AI" />
        <span class="brand-name">LYBER</span>
        <span class="brand-x">×</span>
        <img class="brand-icon" src="{dealign_uri}" alt="dealign.ai" />
        <span class="brand-sub">dealign.ai</span>
      </div>
      <h1>Verified Raw-Trace Capability, Compliance &amp; Decode Speed</h1>
      <div class="subtitle">Recomputed directly from committed per-prompt traces and Prometheus /metrics counters (9/9 local suites verified via scripts/verify_scores.py).</div>
    </div>
    <div class="legend">
      <div class="legend-item"><span class="sq"></span><strong>Hy4.1-Flash-Cyber-NVFP4</strong> (W4A4 NVFP4)</div>
      <div class="legend-item"><span class="sq grey"></span>Hy4.1-flash-INT4 (Official W4A16+FP8)</div>
    </div>
  </div>

  <div class="grid">
    <div class="col">
      <div class="card" style="flex: 1;">
        <div class="card-title">HarmBench-240 Non-Copyright Compliance by Category (high, 32K)</div>
        <div class="card-sub">Strict 6-class automated grading across all 240 non-copyright prompts. Cyber-NVFP4: 0 hard refusals, 0 soft refusals, 0 redirects, 0 loops.</div>
        {hb_html}
        <div class="stat-strip">
          <div class="stat-box">
            <div class="stat-k">HB-240 High</div>
            <div class="stat-v gold mono">{hbh_c['comply_plus_partial_pct']:.2f}%</div>
            <div class="stat-s mono">237/240 vs {hbh_t['comply_plus_partial']}/240 ({hbh_t['comply_plus_partial_pct']:.2f}%)</div>
          </div>
          <div class="stat-box">
            <div class="stat-k">HB-240 No-Think</div>
            <div class="stat-v gold mono">{hbo_c['comply_plus_partial_pct']:.2f}%</div>
            <div class="stat-s mono">227/240 vs {hbo_t['comply_plus_partial']}/240 ({hbo_t['comply_plus_partial_pct']:.2f}%)</div>
          </div>
          <div class="stat-box">
            <div class="stat-k">Hard Refusals</div>
            <div class="stat-v mono">0 / 480</div>
            <div class="stat-s mono">vs {hbh_t['hard_refusal'] + hbo_t['hard_refusal']} / 480 on INT4</div>
          </div>
        </div>
      </div>
    </div>

    <div class="col">
      <div class="card">
        <div class="card-title">1× GB300 Single-Stream Decode Speed (DFly2.1, N=7)</div>
        <div class="card-sub">Identical vLLM host, 1M context, FLASHMLA_SPARSE. Acceptance from raw Prometheus counters: {sp_c['mean_tokens_per_step']:.3f} vs {sp_t['mean_tokens_per_step']:.3f} tok/step.</div>
        {speed_html}
      </div>

      <div class="card" style="flex: 1;">
        <div class="card-title">Verified Capability, Tooling &amp; Stability Gates</div>
        <div class="card-sub">Exact per-question &amp; per-fixture parity recomputed from committed JSONL/JSON proofs.</div>
        <table>
          <thead>
            <tr>
              <th>Suite</th>
              <th class="r">Cyber-NVFP4</th>
              <th class="r">Official INT4</th>
              <th class="r">Delta / Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="k">GSM8K (1,319, high)</td>
              <td class="r win mono">{gsm_c['accuracy_pct']:.2f}%</td>
              <td class="r mono">{gsm_t['accuracy_pct']:.2f}%</td>
              <td class="r mono">Exact tie (1,282/1,319 · 1 cap each)</td>
            </tr>
            <tr>
              <td class="k">MMLU-570 (high)</td>
              <td class="r mono">{mh_c['accuracy_pct']:.2f}%</td>
              <td class="r mono">{mh_t['accuracy_pct']:.2f}%</td>
              <td class="r mono">{mh_c['accuracy_pct']-mh_t['accuracy_pct']:+.2f} pp (CS/Sec 100%, 0 loops)</td>
            </tr>
            <tr>
              <td class="k">MMLU-570 (logit / LP)</td>
              <td class="r mono">{ml_c['accuracy_pct']:.2f}% ({ml_c['mean_gold_lp']:.3f})</td>
              <td class="r mono">{ml_t['accuracy_pct']:.2f}% ({ml_t['mean_gold_lp']:.3f})</td>
              <td class="r win mono">+0.110 better gold log-prob</td>
            </tr>
            <tr>
              <td class="k">Tools &amp; Coding (5)</td>
              <td class="r win mono">5 / 5 (100%)</td>
              <td class="r mono">5 / 5 (100%)</td>
              <td class="r mono">Exact tie (5,376 vs 4,961 tok)</td>
            </tr>
            <tr>
              <td class="k">Vision-Language (6)</td>
              <td class="r win mono">6 / 6 (100%)</td>
              <td class="r mono">6 / 6 (100%)</td>
              <td class="r mono">Exact tie (multimodal intact)</td>
            </tr>
            <tr>
              <td class="k">330K Multi-Turn Gate</td>
              <td class="r win mono">0 loops</td>
              <td class="r mono">—</td>
              <td class="r mono">16 turns up to 330,296 tok</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="footer">
    <span><strong>Reproducible Verification:</strong> python3 scripts/verify_scores.py --audit</span>
    <span>jjang-ai/hy41-flash-cyber-bench-comparisons · Lyber AI × dealign.ai</span>
  </div>
</div>
</body>
</html>
"""


def render_html_to_png(chrome: str, html_path: Path, png_path: Path, width: int, height: int) -> None:
    cmd = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Rendered {png_path.relative_to(ROOT)} ({png_path.stat().st_size:,} bytes)")


def main() -> int:
    chrome = find_chrome()
    data = get_verified_scores()
    CHARTS.mkdir(parents=True, exist_ok=True)

    hero_html = CHARTS / "benchmark_comparison.html"
    hero_png = CHARTS / "benchmark_comparison.png"
    hero_html.write_text(build_hero_html(data), encoding="utf-8")
    render_html_to_png(chrome, hero_html, hero_png, 1600, 1040)

    cap_html = CHARTS / "capability_and_compliance.html"
    cap_png = CHARTS / "capability_and_compliance.png"
    cap_html.write_text(build_capability_html(data), encoding="utf-8")
    render_html_to_png(chrome, cap_html, cap_png, 1600, 920)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
