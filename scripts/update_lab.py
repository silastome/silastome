import hashlib
import json
import os
import sys
from datetime import datetime, timezone

STATE_FILE = os.path.join("assets", "lab_state.json")
SVG_FILE = os.path.join("assets", "football_lab.svg")

# Empirical medians and operational parameters grounded in Tomé (2026) - FMH-ULisboa
PHASE_PROFILES = {
    "MD-4": {"label": "MD-4 · Acquisition (Small/Medium Spaces)", "dist_min": 35.63, "pl_min": 1.750, "rsei": 0.844, "monotony": 1.05},
    "MD-3": {"label": "MD-3 · Match Replication (Large Spaces)", "dist_min": 42.18, "pl_min": 1.949, "rsei": 0.896, "monotony": 1.04},
    "MD-2": {"label": "MD-2 · Speed Exposure Window (>90% Vmáx)", "dist_min": 27.45, "pl_min": 1.484, "rsei": 0.945, "monotony": 1.02},
    "MD-1": {"label": "MD-1 · Pre-Match Tapering", "dist_min": 23.12, "pl_min": 1.385, "rsei": 0.710, "monotony": 1.21},
    "MD+1": {"label": "MD+1 · Recovery / Sub-Player Compensation", "dist_min": 45.37, "pl_min": 2.166, "rsei": 0.896, "monotony": 1.27},
}

CLUSTER_PROFILES = {
    "C1": {"label": "C1 · Low Load", "pl": 161.20, "hsr": 227.17, "sprint": 42.59, "duration": 62.0},
    "C2": {"label": "C2 · Moderate Load", "pl": 253.38, "hsr": 408.68, "sprint": 76.63, "duration": 74.0},
    "C3": {"label": "C3 · High Load", "pl": 343.08, "hsr": 576.52, "sprint": 108.10, "duration": 84.0},
    "C4": {"label": "C4 · Very High Load", "pl": 503.94, "hsr": 914.89, "sprint": 171.54, "duration": 95.0},
}

MD_BENCHMARK_DIST_MIN = 46.65  # Team competitive median in MD (m/min)
CHRONIC_BASELINE_EWMA = 295.0  # Reference EWMA_28d chronic load (a.u.)

DEFAULT_STATE = {
    "phase": "MD-3",
    "cluster": "C3",
    "nordbord": 6.4,
    "sprint": 93.5,
    "chronic": 91.0,
    "last_user": "silastome",
    "updated_at": "2026-12-09 18:30 UTC",
}


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = {**DEFAULT_STATE, **data}
            return merged
    return DEFAULT_STATE.copy()


def apply_event(state, event_title, actor):
    if not event_title:
        return state
    title = event_title.strip()
    if title.startswith("lab:phase="):
        val = title.split("=", 1)[1].strip()
        if val in PHASE_PROFILES:
            state["phase"] = val
    elif title.startswith("lab:cluster="):
        val = title.split("=", 1)[1].strip()
        if val in CLUSTER_PROFILES:
            state["cluster"] = val
    elif title.startswith("rtp:nordbord="):
        try:
            state["nordbord"] = round(float(title.split("=", 1)[1].strip()), 1)
        except ValueError:
            pass
    elif title.startswith("rtp:sprint="):
        try:
            state["sprint"] = round(float(title.split("=", 1)[1].strip()), 1)
        except ValueError:
            pass
    elif title.startswith("rtp:chronic="):
        try:
            state["chronic"] = round(float(title.split("=", 1)[1].strip()), 1)
        except ValueError:
            pass

    if actor:
        state["last_user"] = actor
    state["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return state


def compute_metrics(state):
    p = PHASE_PROFILES[state["phase"]]
    c = CLUSTER_PROFILES[state["cluster"]]

    # Continuous EWMA (7:28) step update (Williams et al., 2017)
    lambda_7 = 2.0 / (7.0 + 1.0)    # 0.250
    lambda_28 = 2.0 / (28.0 + 1.0)  # 0.069

    prev_acute = 290.0
    prev_chronic = CHRONIC_BASELINE_EWMA

    ewma_acute = c["pl"] * lambda_7 + (1.0 - lambda_7) * prev_acute
    ewma_chronic = c["pl"] * lambda_28 + (1.0 - lambda_28) * prev_chronic
    acwr = round(ewma_acute / ewma_chronic, 2)

    if acwr < 0.80:
        acwr_zone, acwr_color = "UNDERTRAINING (<0.80)", "#38bdf8"
    elif acwr <= 1.30:
        acwr_zone, acwr_color = "SWEET SPOT (0.80–1.30)", "#10b981"
    elif acwr <= 1.50:
        acwr_zone, acwr_color = "MODERATE ALERT (1.31–1.50)", "#f59e0b"
    else:
        acwr_zone, acwr_color = "ACUTE SPIKE (>1.50)", "#ef4444"

    # Match-Day Specificity (%MD)
    pct_md = round((p["dist_min"] / MD_BENCHMARK_DIST_MIN) * 100.0, 1)

    # RSEI (Vmáx / P95) adjusted slightly by session cluster intensity
    cluster_factor = {"C1": 0.94, "C2": 0.98, "C3": 1.00, "C4": 1.04}[state["cluster"]]
    rsei = round(p["rsei"] * cluster_factor, 3)
    if rsei < 0.85:
        rsei_flag, rsei_color = "SUB-EXPOSURE (<0.85)", "#38bdf8"
    elif rsei <= 1.05:
        rsei_flag, rsei_color = "OPTIMAL WINDOW (0.85–1.05)", "#10b981"
    else:
        rsei_flag, rsei_color = "SUPRAMAXIMAL (>1.05)", "#f59e0b"

    # Foster Monotony & Weekly Strain
    monotony = p["monotony"]
    weekly_load = round(c["pl"] * 3.85, 1)
    strain = round(weekly_load * monotony, 1)

    # RTP 3 Blocking Gates
    g1_pass = state["nordbord"] < 10.0
    g2_pass = state["sprint"] >= 90.0
    g3_pass = state["chronic"] >= 85.0
    all_cleared = g1_pass and g2_pass and g3_pass

    payload = json.dumps({**state, "acwr": acwr, "rsei": rsei, "pct_md": pct_md}, sort_keys=True)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]

    return {
        "phase_label": p["label"],
        "cluster_label": c["label"],
        "pl": c["pl"],
        "pl_min": p["pl_min"],
        "dist_min": p["dist_min"],
        "acwr": acwr,
        "acwr_zone": acwr_zone,
        "acwr_color": acwr_color,
        "rsei": rsei,
        "rsei_flag": rsei_flag,
        "rsei_color": rsei_color,
        "pct_md": pct_md,
        "monotony": monotony,
        "strain": strain,
        "g1_pass": g1_pass,
        "g2_pass": g2_pass,
        "g3_pass": g3_pass,
        "all_cleared": all_cleared,
        "sha256": digest,
    }


def render_svg(state, m):
    acwr_bar_w = min(max((m["acwr"] / 1.8) * 340, 20), 340)
    rsei_bar_w = min(max((m["rsei"] / 1.2) * 340, 20), 340)
    md_bar_w = min(max((m["pct_md"] / 115.0) * 340, 20), 340)

    g1_col = "#10b981" if m["g1_pass"] else "#ef4444"
    g2_col = "#10b981" if m["g2_pass"] else "#ef4444"
    g3_col = "#10b981" if m["g3_pass"] else "#ef4444"

    g1_txt = "PASS (<10%)" if m["g1_pass"] else "BLOCK (≥10%)"
    g2_txt = "PASS (≥90%)" if m["g2_pass"] else "BLOCK (<90%)"
    g3_txt = "PASS (≥85%)" if m["g3_pass"] else "BLOCK (<85%)"

    verdict_bg = "#064e3b" if m["all_cleared"] else "#7f1d1d"
    verdict_border = "#10b981" if m["all_cleared"] else "#ef4444"
    verdict_text = "CLEARED FOR FULL TEAM TRAINING" if m["all_cleared"] else "HOLD · INDIVIDUAL RECONDITIONING"

    svg = f"""<svg width="920" height="395" viewBox="0 0 920 395" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .title {{ font: 700 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #f8fafc; letter-spacing: 0.4px; }}
    .sub {{ font: 500 10.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #94a3b8; }}
    .lbl {{ font: 600 10.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #cbd5e1; }}
    .val {{ font: 700 12px 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; fill: #f8fafc; }}
    .tag {{ font: 700 9.5px 'SFMono-Regular', Consolas, monospace; }}
    .foot {{ font: 400 9.5px 'SFMono-Regular', Consolas, monospace; fill: #64748b; }}
  </style>

  <!-- Outer Frame -->
  <rect width="920" height="395" rx="10" fill="#0d1117" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Top Telemetry Bar -->
  <rect x="14" y="12" width="892" height="32" rx="6" fill="#161b22" stroke="#1e293b"/>
  <circle cx="28" cy="28" r="4.5" fill="#10b981"/>
  <text x="40" y="31.5" class="title">DUAL-MODE FOOTBALL PERFORMANCE DSS</text>
  <text x="330" y="31.5" class="sub">FMH-ULisboa MSc Engine × Apex Performance AMS</text>
  <text x="894" y="31.5" text-anchor="end" class="foot">SHA-256: {m['sha256']} · @{state['last_user']}</text>

  <!-- LEFT PANEL: MICROCYCLE & EXTERNAL LOAD LAB -->
  <rect x="14" y="54" width="440" height="296" rx="8" fill="#111827" stroke="#1e293b"/>
  <text x="28" y="75" class="title">1 · MICROCYCLE &amp; EXTERNAL LOAD LAB</text>
  <text x="28" y="91" class="sub">{m['phase_label']} | {m['cluster_label']}</text>
  <line x1="28" y1="101" x2="440" y2="101" stroke="#1e293b"/>

  <!-- Metric 1: ACWR (EWMA 7:28) -->
  <text x="28" y="121" class="lbl">ACWR (Continuous EWMA 7:28 · λ₇=0.250, λ₂₈=0.069)</text>
  <text x="440" y="121" text-anchor="end" class="val">{m['acwr']:.2f} a.u.</text>
  <rect x="28" y="128" width="340" height="7" rx="3.5" fill="#1e293b"/>
  <rect x="28" y="128" width="{acwr_bar_w:.1f}" height="7" rx="3.5" fill="{m['acwr_color']}"/>
  <text x="376" y="135" class="tag" fill="{m['acwr_color']}">{m['acwr_zone'].split(' ')[0]}</text>

  <!-- Metric 2: RSEI (Vmáx / P95) -->
  <text x="28" y="162" class="lbl">RSEI (Session Vmáx / Individual Historical P95)</text>
  <text x="440" y="162" text-anchor="end" class="val">{m['rsei']:.3f} a.u.</text>
  <rect x="28" y="169" width="340" height="7" rx="3.5" fill="#1e293b"/>
  <rect x="28" y="169" width="{rsei_bar_w:.1f}" height="7" rx="3.5" fill="{m['rsei_color']}"/>
  <text x="376" y="176" class="tag" fill="{m['rsei_color']}">{m['rsei_flag'].split(' ')[0]}</text>

  <!-- Metric 3: Match Specificity (%MD) -->
  <text x="28" y="203" class="lbl">Match Specificity (%MD vs. 46.65 m·min⁻¹ MD Median)</text>
  <text x="440" y="203" text-anchor="end" class="val">{m['pct_md']:.1f}% ({m['dist_min']:.1f} m/min)</text>
  <rect x="28" y="210" width="340" height="7" rx="3.5" fill="#1e293b"/>
  <rect x="28" y="210" width="{md_bar_w:.1f}" height="7" rx="3.5" fill="#10b981"/>
  <text x="376" y="217" class="tag" fill="#10b981">REL-MD</text>

  <!-- Bottom KPI Grid (Left) -->
  <rect x="28" y="234" width="132" height="52" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="38" y="252" class="sub">PlayerLoad (PL)</text>
  <text x="38" y="272" class="val">{m['pl']:.1f} a.u.</text>

  <rect x="168" y="234" width="132" height="52" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="178" y="252" class="sub">Foster Monotony</text>
  <text x="178" y="272" class="val">{m['monotony']:.2f} (&lt;2.0)</text>

  <rect x="308" y="234" width="132" height="52" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="318" y="252" class="sub">Weekly Strain</text>
  <text x="318" y="272" class="val">{m['strain']:.0f} a.u.</text>

  <text x="28" y="308" class="foot">Status: {m['acwr_zone']} · {m['rsei_flag']}</text>
  <text x="28" y="324" class="foot">Posture: Descriptive DSS deviation flags (Impellizzeri et al., 2021)</text>
  <text x="28" y="339" class="foot">Dataset Calibration: N=1,299 valid 10Hz GNSS sessions (Liga 3)</text>

  <!-- RIGHT PANEL: RETURN-TO-PLAY (RTP) GATEKEEPER -->
  <rect x="466" y="54" width="440" height="296" rx="8" fill="#111827" stroke="#1e293b"/>
  <text x="480" y="75" class="title">2 · RETURN-TO-PLAY (RTP) CLINICAL GATEKEEPER</text>
  <text x="480" y="91" class="sub">Objective Multi-Gate Clearance Protocol (Ardern et al., 2016)</text>
  <line x1="480" y1="101" x2="892" y2="101" stroke="#1e293b"/>

  <!-- Gate 1 -->
  <rect x="480" y="114" width="412" height="46" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="492" y="133" class="lbl">GATE 1 · NordBord Eccentric Hamstring Asymmetry</text>
  <text x="492" y="149" class="sub">Opar et al. (2015) · Threshold: &lt; 10.0% bilateral deficit</text>
  <text x="880" y="133" text-anchor="end" class="val">{state['nordbord']:.1f}%</text>
  <text x="880" y="149" text-anchor="end" class="tag" fill="{g1_col}">{g1_txt}</text>

  <!-- Gate 2 -->
  <rect x="480" y="168" width="412" height="46" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="492" y="187" class="lbl">GATE 2 · High-Speed Running &amp; Max Sprint Exposure</text>
  <text x="492" y="203" class="sub">Mendiguchia et al. (2020) · Threshold: ≥ 90.0% Vmáx P95</text>
  <text x="880" y="187" text-anchor="end" class="val">{state['sprint']:.1f}%</text>
  <text x="880" y="203" text-anchor="end" class="tag" fill="{g2_col}">{g2_txt}</text>

  <!-- Gate 3 -->
  <rect x="480" y="222" width="412" height="46" rx="6" fill="#161b22" stroke="#1e293b"/>
  <text x="492" y="241" class="lbl">GATE 3 · Chronic Workload Tolerance (EWMA 28d)</text>
  <text x="492" y="257" class="sub">Ardern et al. (2016) · Threshold: ≥ 85.0% pre-injury baseline</text>
  <text x="880" y="241" text-anchor="end" class="val">{state['chronic']:.1f}%</text>
  <text x="880" y="257" text-anchor="end" class="tag" fill="{g3_col}">{g3_txt}</text>

  <!-- Final Decision Banner -->
  <rect x="480" y="282" width="412" height="42" rx="6" fill="{verdict_bg}" stroke="{verdict_border}" stroke-width="1.2"/>
  <text x="686" y="307" text-anchor="middle" class="title">{verdict_text}</text>

  <text x="480" y="339" class="foot">Rule: All 3 gates are strictly blocking prior to unrestricted match selection</text>

  <!-- Bottom Footer -->
  <text x="16" y="376" class="foot">Last simulation update: {state['updated_at']} · Click any parameter link below the card to run a new scenario</text>
  <text x="904" y="376" text-anchor="end" class="foot">github.com/silastome</text>
</svg>
"""
    os.makedirs("assets", exist_ok=True)
    with open(SVG_FILE, "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    state = load_state()
    event_title = os.environ.get("ISSUE_TITLE", "")
    actor = os.environ.get("ISSUE_ACTOR", "silastome")
    if len(sys.argv) > 1:
        event_title = sys.argv[1]
    state = apply_event(state, event_title, actor)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    metrics = compute_metrics(state)
    render_svg(state, metrics)


if __name__ == "__main__":
    main()
