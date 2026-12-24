"""
SaaSFlow India - Builds a self-contained offline Tableau-style storyboard
(dashboard/index.html) in INR (₹ / Lakhs / Crores) directly from docs/saas_analysis_summary.json.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "docs" / "saas_analysis_summary.json"
OUT_HTML = ROOT / "dashboard" / "index.html"
OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

data_str = DATA_JSON.read_text(encoding="utf-8")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SaaSFlow India — Interactive Tableau Storyboard (INR)</title>
  <style>
    :root {{
      --bg: #F6F7F9; --card: #FFFFFF; --border: #E2E8F0;
      --text: #0F172A; --muted: #64748B; --blue: #1D4ED8;
      --green: #107C41; --amber: #D97706; --red: #C81E1E; --teal: #0F766E;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", system-ui, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); padding: 18px 22px 40px; }}
    .topbar {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }}
    .brand h1 {{ font-size: 20px; font-weight: 700; }}
    .brand p {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
    .badge {{ display: inline-block; background: #DCFCE7; color: var(--green); font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px; margin-left: 8px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    select, button {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 6px 10px; font-size: 12px; color: var(--text); cursor: pointer; }}
    button.reset {{ background: #EFF6FF; color: var(--blue); border-color: #BFDBFE; font-weight: 600; }}
    .tabs {{ display: flex; gap: 6px; margin-bottom: 14px; flex-wrap: wrap; }}
    .tab {{ padding: 8px 14px; border-radius: 6px; background: var(--card); border: 1px solid var(--border); font-size: 12.5px; font-weight: 600; color: var(--muted); }}
    .tab.active {{ background: var(--blue); color: #FFF; border-color: var(--blue); }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; margin-bottom: 12px; }}
    .kpi-label {{ font-size: 11.5px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi-value {{ font-size: 22px; font-weight: 700; margin-top: 6px; }}
    .kpi-sub {{ font-size: 11.5px; margin-top: 4px; color: var(--muted); }}
    .grid-2 {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 12px; }}
    @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
    .card h3 {{ font-size: 13.5px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
    .card h3 span {{ font-size: 11px; color: var(--muted); font-weight: 400; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ padding: 6px 7px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; font-size: 10.5px; text-transform: uppercase; }}
    td.num, th.num {{ text-align: right; }}
    .bar-row {{ display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 12px; }}
    .bar-label {{ width: 140px; font-weight: 600; }}
    .bar-track {{ flex: 1; background: #F1F5F9; border-radius: 4px; height: 18px; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 4px; }}
    .bar-val {{ width: 108px; text-align: right; font-weight: 600; font-size: 11.5px; }}
    .pill {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10.5px; font-weight: 700; }}
    .risk-high {{ background: #FEE2E2; color: #991B1B; }}
    .risk-watch {{ background: #FEF3C7; color: #92400E; }}
    .risk-ok {{ background: #DCFCE7; color: #166534; }}
    .good {{ color: var(--green); font-weight: 600; }}
    .bad {{ color: var(--red); font-weight: 600; }}
    .page {{ display: none; }}
    .page.active {{ display: block; }}
    .note {{ font-size: 11.5px; color: var(--muted); margin-top: 8px; line-height: 1.45; }}
    .heat {{ text-align: center; font-weight: 600; font-size: 11px; padding: 5px 2px; border-radius: 3px; }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1>SaaSFlow India <span class="badge">MRR Bridge Diff: ₹0.00</span></h1>
      <p>Indian B2B SaaS Tableau-style storyboard · 1,200 clients · INR (excl. GST) · 2024–2025</p>
    </div>
    <div class="filters">
      <select id="pKPI" title="Tableau Parameter Switcher">
        <option value="ending_mrr">Param: Ending MRR</option>
        <option value="arr">Param: ARR (×12)</option>
        <option value="active_accounts">Param: Active Accounts</option>
        <option value="nrr_pct">Param: Monthly NRR %</option>
      </select>
      <select id="fPlan"><option value="ALL">All Plans</option></select>
      <select id="fRegion"><option value="ALL">All Indian Regions</option></select>
      <select id="fChannel"><option value="ALL">All Channels</option></select>
      <button class="reset" id="btnReset">Reset</button>
    </div>
  </div>

  <div class="tabs">
    <button class="tab active" data-page="p1">1. Executive MRR Bridge</button>
    <button class="tab" data-page="p2">2. Cohort Retention Heatmap</button>
    <button class="tab" data-page="p3">3. Churn & Adoption Signals</button>
    <button class="tab" data-page="p4">4. Account Health Drill-Through</button>
  </div>

  <div class="kpis" id="kpiStrip"></div>

  <div class="page active" id="p1">
    <div class="grid-2">
      <div class="card">
        <h3 id="trendTitle">Monthly Trend <span>Dynamic Parameter View</span></h3>
        <div id="trendSVG"></div>
      </div>
      <div class="card">
        <h3>Full MRR Bridge Reconciliation <span>Jan '24 → Dec '25 (INR)</span></h3>
        <div id="bridgeBars"></div>
        <p class="note" id="bridgeNote"></p>
      </div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3>Plan Tier Unit Economics <span>Starter ₹2,999 · Pro ₹11,999 · Enterprise ₹49,999</span></h3>
        <table id="planTable"></table>
      </div>
      <div class="card">
        <h3>Measured Data Model Footprint <span>Flat Join vs. 6 CSV Relationships</span></h3>
        <div id="optBars"></div>
      </div>
    </div>
  </div>

  <div class="page" id="p2">
    <div class="card">
      <h3>2024 Indian B2B Cohort Logo Retention (%) <span>Months 0–12 (Excludes Pre-2024 Starting Base)</span></h3>
      <div style="overflow-x:auto"><table id="cohortTable"></table></div>
    </div>
  </div>

  <div class="page" id="p3">
    <div class="grid-2">
      <div class="card">
        <h3>Churned MRR by Stated Reason <span>INR Lost MRR (Pareto)</span></h3>
        <div id="churnBars"></div>
      </div>
      <div class="card">
        <h3>Product Usage & Support by Outcome <span>Leading churn indicators</span></h3>
        <table id="sigTable"></table>
      </div>
    </div>
  </div>

  <div class="page" id="p4">
    <div class="card">
      <h3>Dec 2025 Active Account Health Drill-Through <span>Top 200 sorted by risk score & MRR</span></h3>
      <div style="overflow-x:auto; margin-bottom:10px" id="riskStrip"></div>
      <div style="overflow-x:auto"><table id="accTable"></table></div>
    </div>
  </div>

  <script>
    const DATA = {data_str};
    const fmtINR = (n) => "₹" + Number(n || 0).toLocaleString("en-IN", {{ maximumFractionDigits: 0 }});
    const fmtCompact = (n) => {{
      const abs = Math.abs(n || 0);
      const sign = n < 0 ? "−" : "";
      if (abs >= 1e7) return sign + "₹" + (abs / 1e7).toFixed(2) + " Cr";
      if (abs >= 1e5) return sign + "₹" + (abs / 1e5).toFixed(2) + " L";
      return sign + fmtINR(abs);
    }};
    const unique = (arr, k) => [...new Set(arr.map(x => x[k]))].sort();
    const fill = (id, vals) => {{
      const el = document.getElementById(id);
      vals.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; el.appendChild(o); }});
    }};
    fill("fPlan", unique(DATA.cube, "plan_tier"));
    fill("fRegion", unique(DATA.cube, "region"));
    fill("fChannel", unique(DATA.cube, "acquisition_channel"));

    document.querySelectorAll(".tab").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.page).classList.add("active");
      }});
    }});

    function render() {{
      const pl = document.getElementById("fPlan").value;
      const rg = document.getElementById("fRegion").value;
      const ch = document.getElementById("fChannel").value;
      const param = document.getElementById("pKPI").value;

      const rows = DATA.cube.filter(r =>
        (pl === "ALL" || r.plan_tier === pl) &&
        (rg === "ALL" || r.region === rg) &&
        (ch === "ALL" || r.acquisition_channel === ch)
      );

      const mMap = {{}};
      rows.forEach(r => {{
        if (!mMap[r.billing_month]) mMap[r.billing_month] = {{ ending_mrr:0, active_accounts:0, prev:0, exp:0, con:0, ch:0, new_mrr:0, churn_cnt:0, ex_rows:0 }};
        const m = mMap[r.billing_month];
        m.ending_mrr += r.ending_mrr; m.active_accounts += r.active_accounts;
        m.prev += r.prev_mrr_existing; m.exp += r.exp_mrr; m.con += r.con_mrr; m.ch += r.ch_mrr;
        m.new_mrr += r.new_mrr; m.churn_cnt += r.churned_accounts; m.ex_rows += r.existing_rows;
      }});
      const mKeys = Object.keys(mMap).sort();
      const dec = mMap["2025-12-01"] || {{ ending_mrr:0, active_accounts:0 }};
      const totPrev = rows.reduce((s,r)=>s+r.prev_mrr_existing,0);
      const totExp = rows.reduce((s,r)=>s+r.exp_mrr,0);
      const totCon = rows.reduce((s,r)=>s+r.con_mrr,0);
      const totCh = rows.reduce((s,r)=>s+r.ch_mrr,0);
      const totChurnCnt = rows.reduce((s,r)=>s+r.churned_accounts,0);
      const totExRows = rows.reduce((s,r)=>s+r.existing_rows,0);
      const nrr = totPrev ? ((totPrev + totExp + totCon + totCh) / totPrev * 100) : 0;
      const churnPct = totExRows ? (totChurnCnt / totExRows * 100) : 0;
      const arpa = dec.active_accounts ? dec.ending_mrr / dec.active_accounts : 0;

      document.getElementById("kpiStrip").innerHTML = `
        <div class="card"><div class="kpi-label">Dec '25 Ending MRR</div><div class="kpi-value">${{fmtCompact(dec.ending_mrr)}}</div><div class="kpi-sub">ARR: ${{fmtCompact(dec.ending_mrr * 12)}}</div></div>
        <div class="card"><div class="kpi-label">Active Accounts</div><div class="kpi-value">${{dec.active_accounts.toLocaleString("en-IN")}}</div><div class="kpi-sub">ARPA: ${{fmtINR(arpa)}}/mo</div></div>
        <div class="card"><div class="kpi-label">Avg Monthly NRR %</div><div class="kpi-value ${{nrr >= 100 ? 'good' : ''}}">${{nrr.toFixed(2)}}%</div><div class="kpi-sub">Existing base retention</div></div>
        <div class="card"><div class="kpi-label">Monthly Logo Churn</div><div class="kpi-value ${{churnPct <= 3 ? 'good' : 'bad'}}">${{churnPct.toFixed(2)}}%</div><div class="kpi-sub">${{totChurnCnt}} total churned</div></div>
      `;

      const getVal = (k) => {{
        const m = mMap[k];
        if (param === "ending_mrr") return m.ending_mrr;
        if (param === "arr") return m.ending_mrr * 12;
        if (param === "active_accounts") return m.active_accounts;
        return m.prev ? (m.prev + m.exp + m.con + m.ch) / m.prev * 100 : 100;
      }};
      const vals = mKeys.map(getVal);
      const maxV = Math.max(...vals, 1);
      const minV = param === "nrr_pct" ? Math.min(...vals, 90) : 0;
      const range = Math.max(maxV - minV, 1);
      const W = 620, H = 210, pad = 48;
      const pts = mKeys.map((k, i) => ({{
        x: pad + (mKeys.length===1 ? (W-2*pad)/2 : i*(W-2*pad)/(mKeys.length-1)),
        y: H - pad - ((vals[i] - minV) / range) * (H - 2*pad),
        k, v: vals[i]
      }}));
      const fmtV = (v) => param === "nrr_pct" ? v.toFixed(1) + "%" : param === "active_accounts" ? Math.round(v) : fmtCompact(v);
      document.getElementById("trendTitle").innerHTML = `Monthly Trend: ${{document.getElementById("pKPI").selectedOptions[0].text}} <span>Parameter switched live</span>`;
      document.getElementById("trendSVG").innerHTML = `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;height:auto">
        <line x1="${{pad}}" y1="${{H-pad}}" x2="${{W-pad}}" y2="${{H-pad}}" stroke="#E2E8F0"/>
        <text x="${{pad-6}}" y="${{pad+4}}" text-anchor="end" font-size="9.5" fill="#64748B">${{fmtV(maxV)}}</text>
        <text x="${{pad-6}}" y="${{H-pad}}" text-anchor="end" font-size="9.5" fill="#64748B">${{fmtV(minV)}}</text>
        <polyline fill="none" stroke="#1D4ED8" stroke-width="2.5" points="${{pts.map(p=>p.x+','+p.y).join(' ')}}"/>
        ${{pts.map((p,i)=>`<circle cx="${{p.x}}" cy="${{p.y}}" r="3" fill="#1D4ED8"><title>${{p.k.slice(0,7)}}: ${{fmtV(p.v)}}</title></circle>` +
          (i%4===0 || i===pts.length-1 ? `<text x="${{p.x}}" y="${{H-12}}" text-anchor="middle" font-size="9" fill="#64748B">${{p.k.slice(2,7)}}</text>` : "")).join("")}}
      </svg>`;

      const accs = DATA.sample_accounts.filter(a =>
        (pl === "ALL" || a.plan_tier === pl) &&
        (rg === "ALL" || a.region === rg) &&
        (ch === "ALL" || a.acquisition_channel === ch)
      );
      document.getElementById("accTable").innerHTML = `<thead><tr><th>Account</th><th>Plan</th><th>Region</th><th class="num">MRR (INR)</th><th class="num">Active Days</th><th class="num">Adoption %</th><th class="num">Hi-Sev Tix</th><th>Health</th></tr></thead><tbody>` +
        accs.map(a => {{
          const cls = a.risk_band === "High Risk" ? "risk-high" : a.risk_band === "Watchlist" ? "risk-watch" : "risk-ok";
          return `<tr><td><b>${{a.account_id}}</b></td><td>${{a.plan_tier}}</td><td>${{a.region}}</td><td class="num">${{fmtINR(a.ending_mrr)}}</td><td class="num">${{a.active_days}}</td><td class="num">${{a.feature_adoption_pct}}%</td><td class="num">${{a.high_severity_tickets}}</td><td><span class="pill ${{cls}}">${{a.risk_band}}</span></td></tr>`;
        }}).join("") + `</tbody>`;
    }}

    const br = DATA.bridge;
    const maxBr = br.dec_2025_mrr;
    document.getElementById("bridgeBars").innerHTML = [
      ["Starting Base (Jan '24)", br.starting_base, "#64748B", fmtCompact(br.starting_base)],
      ["+ New MRR", br.new_mrr, "#107C41", "+" + fmtCompact(br.new_mrr)],
      ["+ Expansion MRR", br.expansion_mrr, "#0F766E", "+" + fmtCompact(br.expansion_mrr)],
      ["− Contraction MRR", Math.abs(br.contraction_mrr), "#D97706", "−" + fmtCompact(Math.abs(br.contraction_mrr))],
      ["− Churned MRR", Math.abs(br.churned_mrr), "#C81E1E", "−" + fmtCompact(Math.abs(br.churned_mrr))],
      ["Ending MRR (Dec '25)", br.dec_2025_mrr, "#1D4ED8", fmtCompact(br.dec_2025_mrr)],
    ].map(([l,v,c,t]) => `<div class="bar-row"><div class="bar-label">${{l}}</div><div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, v/maxBr*100)}}%;background:${{c}}"></div></div><div class="bar-val">${{t}}</div></div>`).join("");
    document.getElementById("bridgeNote").textContent = `Reconciliation check: Starting + New + Expansion + Contraction + Churned − Dec '25 = ₹${{br.bridge_diff.toFixed(2)}}.`;

    document.getElementById("planTable").innerHTML = `<thead><tr><th>Plan</th><th class="num">Dec '25 MRR</th><th class="num">Active</th><th class="num">NRR %</th><th class="num">Churn %</th></tr></thead><tbody>` +
      DATA.plans.map(p => `<tr><td><b>${{p.plan_tier}}</b></td><td class="num">${{fmtCompact(p.dec_2025_mrr)}}</td><td class="num">${{p.dec_2025_active}}</td><td class="num ${{p.nrr_monthly_avg_pct>=100?'good':''}}">${{p.nrr_monthly_avg_pct.toFixed(2)}}%</td><td class="num">${{p.monthly_logo_churn_pct.toFixed(2)}}%</td></tr>`).join("") + `</tbody>`;

    const opt = DATA.optimization;
    document.getElementById("optBars").innerHTML = `
      <div class="bar-row"><div class="bar-label">Flat Join (${{opt.flat_cols}} cols)</div><div class="bar-track"><div class="bar-fill" style="width:100%;background:#64748B"></div></div><div class="bar-val">${{opt.flat_csv_mb}} MB</div></div>
      <div class="bar-row"><div class="bar-label">6 Relational CSVs</div><div class="bar-track"><div class="bar-fill" style="width:${{opt.rel_csv_mb/opt.flat_csv_mb*100}}%;background:#1D4ED8"></div></div><div class="bar-val">${{opt.rel_csv_mb}} MB (−${{opt.size_reduction_pct}}%)</div></div>
    `;

    const cMonths = unique(DATA.cohorts, "cohort_month");
    let cHTML = `<thead><tr><th>Cohort</th>` + [...Array(13).keys()].map(a => `<th class="num" style="text-align:center">M${{a}}</th>`).join("") + `</tr></thead><tbody>`;
    cMonths.forEach(cm => {{
      const base = DATA.cohorts.find(x => x.cohort_month === cm && x.cohort_age === 0);
      cHTML += `<tr><td><b>${{cm}}</b> <span style="color:#64748B">(n=${{base ? base.cohort_size : 0}})</span></td>`;
      for (let a = 0; a <= 12; a++) {{
        const hit = DATA.cohorts.find(x => x.cohort_month === cm && x.cohort_age === a);
        if (!hit) cHTML += `<td></td>`;
        else {{
          const alpha = Math.max(0.12, (hit.retention_pct - 40) / 65);
          const tc = hit.retention_pct >= 78 ? "#FFF" : "#0F172A";
          cHTML += `<td><div class="heat" style="background:rgba(29,78,216,${{alpha.toFixed(2)}});color:${{tc}}">${{hit.retention_pct.toFixed(0)}}%</div></td>`;
        }}
      }}
      cHTML += `</tr>`;
    }});
    document.getElementById("cohortTable").innerHTML = cHTML + `</tbody>`;

    const maxCR = Math.max(...DATA.churn_reasons.map(x => x.lost_mrr), 1);
    document.getElementById("churnBars").innerHTML = DATA.churn_reasons.map(r => `
      <div class="bar-row"><div class="bar-label" style="width:165px">${{r.churn_reason}}</div><div class="bar-track"><div class="bar-fill" style="width:${{r.lost_mrr/maxCR*100}}%;background:#C81E1E"></div></div><div class="bar-val">${{fmtCompact(r.lost_mrr)}} (${{r.share_pct.toFixed(0)}}%)</div></div>
    `).join("");

    document.getElementById("sigTable").innerHTML = `<thead><tr><th>Outcome</th><th class="num">Active Days</th><th class="num">Adoption %</th><th class="num">Avg Tix</th><th class="num">CSAT</th></tr></thead><tbody>` +
      DATA.usage_signals.map(s => `<tr><td><b>${{s.mrr_movement_type}}</b></td><td class="num">${{s.avg_active_days.toFixed(1)}}</td><td class="num">${{s.avg_adoption_pct.toFixed(1)}}%</td><td class="num">${{s.avg_tickets.toFixed(2)}}</td><td class="num">${{s.avg_csat ? s.avg_csat.toFixed(2) : "—"}}</td></tr>`).join("") + `</tbody>`;

    document.getElementById("riskStrip").innerHTML = DATA.risk_summary.map(r => {{
      const cls = r.risk_band === "High Risk" ? "risk-high" : r.risk_band === "Watchlist" ? "risk-watch" : "risk-ok";
      return `<span class="pill ${{cls}}" style="margin-right:8px;padding:4px 10px;font-size:11.5px">${{r.risk_band}}: ${{r.accounts}} accts (${{fmtCompact(r.mrr_at_stake)}} MRR)</span>`;
    }}).join("");

    ["pKPI","fPlan","fRegion","fChannel"].forEach(id => document.getElementById(id).addEventListener("change", render));
    document.getElementById("btnReset").addEventListener("click", () => {{
      ["fPlan","fRegion","fChannel"].forEach(id => document.getElementById(id).value = "ALL");
      document.getElementById("pKPI").value = "ending_mrr";
      render();
    }});
    render();
  </script>
</body>
</html>
"""

OUT_HTML.write_text(html, encoding="utf-8")
print("SaaSFlow India interactive storyboard written to:", OUT_HTML)
