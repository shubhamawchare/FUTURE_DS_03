"""
Future Interns - Data Science & Analytics Internship
Task 3: Marketing Funnel & Conversion Performance Analysis
=============================================================
Generates a realistic synthetic marketing funnel dataset, performs funnel &
conversion analysis (stage drop-offs, channel performance, CAC, campaign ROI),
and exports charts + an HTML dashboard.

Run:  python task3_funnel_analysis.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import json

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
for d in (DATA_DIR, OUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(11)
N_SESSIONS = 20_000

# --------------------------------------------------------------------------- #
# 1. Generate synthetic marketing funnel dataset
# --------------------------------------------------------------------------- #
CHANNELS = ["Organic Search", "Paid Search", "Paid Social", "Email", "Referral", "Direct"]
CAMPAIGNS = ["Spring Launch", "Summer Sale", "Back to School", "Holiday Promo", "Product Launch", "Evergreen"]
DEVICES = ["Mobile", "Desktop", "Tablet"]
COUNTRIES = ["US", "UK", "Canada", "Germany", "France", "Australia", "India", "Brazil"]
STAGES = ["Visitor", "Lead", "MQL", "SQL", "Opportunity", "Customer"]

session_dates = pd.to_datetime(RNG.integers(
    pd.Timestamp("2025-01-01").value // 10**9,
    pd.Timestamp("2025-12-01").value // 10**9,
    N_SESSIONS), unit="s")

# Channel quality: probability of advancing at least to Lead
channel_lead_prob = {"Organic Search": 0.18, "Paid Search": 0.14, "Paid Social": 0.10,
                     "Email": 0.26, "Referral": 0.30, "Direct": 0.22}
channel_cpa = {"Organic Search": 0, "Paid Search": 42, "Paid Social": 35,
               "Email": 6, "Referral": 4, "Direct": 0}

rows = []
for i in range(N_SESSIONS):
    sid = f"SID-{100000 + i}"
    channel = RNG.choice(CHANNELS, p=[0.25, 0.2, 0.18, 0.12, 0.1, 0.15])
    campaign = RNG.choice(CAMPAIGNS)
    device = RNG.choice(DEVICES, p=[0.55, 0.4, 0.05])
    country = RNG.choice(COUNTRIES)
    cost = float(channel_cpa[channel]) + float(RNG.uniform(0, 15))

    # Funnel progression
    stage = "Visitor"
    converted = 0
    lead_score = 0
    if RNG.random() < channel_lead_prob[channel]:
        stage = "Lead"
        lead_score = int(RNG.integers(30, 100))
        if RNG.random() < 0.55:
            stage = "MQL"
            if RNG.random() < 0.5:
                stage = "SQL"
                if RNG.random() < 0.45:
                    stage = "Opportunity"
                    if RNG.random() < 0.4:
                        stage = "Customer"
                        converted = 1

    time_on_site = float(RNG.exponential(180)) if stage != "Visitor" else float(RNG.exponential(45))
    pages_viewed = int(RNG.integers(1, 12)) if stage != "Visitor" else int(RNG.integers(1, 4))
    bounced = int(time_on_site < 30 and pages_viewed == 1)
    revenue = float(RNG.normal(250, 90)) if converted else 0.0

    rows.append({
        "Session_ID": sid,
        "Date": session_dates[i].strftime("%Y-%m-%d"),
        "User_ID": f"UID-{RNG.integers(1000, 9999)}",
        "Channel": channel,
        "Campaign": campaign,
        "Device": device,
        "Country": country,
        "Landing_Page": RNG.choice(["/", "/pricing", "/features", "/blog", "/demo", "/contact"]),
        "Funnel_Stage": stage,
        "Converted": converted,
        "Cost": round(cost, 2),
        "Revenue": round(max(revenue, 0), 2),
        "Time_on_Site_Seconds": round(time_on_site, 1),
        "Pages_Viewed": pages_viewed,
        "Bounced": bounced,
        "Lead_Score": lead_score,
    })

df = pd.DataFrame(rows)
df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
df.to_csv(DATA_DIR / "marketing_funnel.csv", index=False)
print(f"[Task 3] Dataset saved: {len(df)} sessions -> data/marketing_funnel.csv")

# --------------------------------------------------------------------------- #
# 2. Funnel analysis
# --------------------------------------------------------------------------- #
stage_order = STAGES
stage_counts = df["Funnel_Stage"].value_counts().reindex(stage_order).fillna(0).astype(int)
visitors = int(stage_counts["Visitor"])
customers = int(stage_counts["Customer"])
overall_conv = customers / visitors * 100

# Stage-to-stage conversion
funnel = pd.DataFrame({"Stage": stage_order, "Count": stage_counts.values})
funnel["Conversion_Rate"] = (funnel["Count"] / visitors * 100).round(2)
funnel["Drop_Off"] = (funnel["Count"].shift(1).fillna(visitors) - funnel["Count"])

# Channel performance
chan = (df.groupby("Channel")
        .agg(Sessions=("Session_ID", "count"), Leads=("Converted", lambda x: (df.loc[x.index, "Funnel_Stage"] == "Lead").sum()),
             Customers=("Converted", "sum"), Cost=("Cost", "sum"), Revenue=("Revenue", "sum"))
        .reset_index())
chan["Lead_Conv_Rate"] = (chan["Leads"] / chan["Sessions"] * 100).round(2)
chan["Customer_Conv_Rate"] = (chan["Customers"] / chan["Sessions"] * 100).round(2)
chan["CAC"] = (chan["Cost"] / chan["Customers"].replace(0, np.nan)).round(2)
chan["ROAS"] = (chan["Revenue"] / chan["Cost"].replace(0, np.nan)).round(2)

# Campaign performance
camp = (df.groupby("Campaign")
        .agg(Sessions=("Session_ID", "count"), Customers=("Converted", "sum"),
             Cost=("Cost", "sum"), Revenue=("Revenue", "sum"))
        .reset_index())
camp["Conv_Rate"] = (camp["Customers"] / camp["Sessions"] * 100).round(2)
camp["CAC"] = (camp["Cost"] / camp["Customers"].replace(0, np.nan)).round(2)
camp = camp.sort_values("Revenue", ascending=False)

# Device performance
dev = (df.groupby("Device")
       .agg(Sessions=("Session_ID", "count"), Customers=("Converted", "sum"),
            Revenue=("Revenue", "sum"))
       .reset_index())
dev["Conv_Rate"] = (dev["Customers"] / dev["Sessions"] * 100).round(2)

# Monthly trend
monthly = (df.groupby("Month")
           .agg(Sessions=("Session_ID", "count"), Customers=("Converted", "sum"),
                Revenue=("Revenue", "sum"))
           .reset_index())
monthly["Conv_Rate"] = (monthly["Customers"] / monthly["Sessions"] * 100).round(2)

total_cost = df["Cost"].sum()
total_revenue = df["Revenue"].sum()
roi = (total_revenue - total_cost) / total_cost * 100 if total_cost else 0

# --------------------------------------------------------------------------- #
# 3. Charts
# --------------------------------------------------------------------------- #
sns.set_style("whitegrid")
plt.rcParams["figure.autolayout"] = True

def save_fig(fig, name):
    fig.savefig(OUT_DIR / name, dpi=150, bbox_inches="tight")
    plt.close(fig)

# Funnel chart
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(funnel["Stage"], funnel["Count"], color=["#2E86AB", "#A23B72", "#F18F01", "#6A4C93", "#C73E1D", "#3FA796"])
for i, (c, d) in enumerate(zip(funnel["Count"], funnel["Drop_Off"])):
    ax.text(i, c + max(funnel["Count"]) * 0.01, f"{c:,}\n(−{d:,.0f})", ha="center", fontsize=9, fontweight="bold")
ax.set_title("Marketing Funnel — Visitors to Customers", fontsize=14, fontweight="bold")
ax.set_ylabel("Number of Users")
ax.tick_params(axis="x", rotation=15)
save_fig(fig, "funnel_stages.png")

# Conversion rate by channel
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(chan["Channel"], chan["Customer_Conv_Rate"], color="#2E86AB")
ax.set_title("Visitor→Customer Conversion Rate by Channel (%)", fontsize=14, fontweight="bold")
ax.set_ylabel("Conversion Rate (%)")
ax.tick_params(axis="x", rotation=15)
save_fig(fig, "conv_by_channel.png")

# CAC by channel
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(chan["Channel"], chan["CAC"].fillna(0), color="#C73E1D")
ax.set_title("Customer Acquisition Cost (CAC) by Channel ($)", fontsize=14, fontweight="bold")
ax.set_ylabel("CAC ($)")
ax.tick_params(axis="x", rotation=15)
save_fig(fig, "cac_by_channel.png")

# Revenue by campaign
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(camp["Campaign"], camp["Revenue"], color="#F18F01")
ax.set_title("Revenue by Campaign ($)", fontsize=14, fontweight="bold")
ax.set_ylabel("Revenue ($)")
ax.tick_params(axis="x", rotation=15)
save_fig(fig, "revenue_by_campaign.png")

# Conversion by device
fig, ax = plt.subplots(figsize=(7, 5))
ax.pie(dev["Conv_Rate"], labels=dev["Device"], autopct="%1.1f%%", startangle=90,
       colors=["#2E86AB", "#A23B72", "#F18F01"])
ax.set_title("Conversion Rate by Device", fontsize=14, fontweight="bold")
save_fig(fig, "conv_by_device.png")

# Plotly funnel
fig_p = go.Figure(go.Funnel(
    y=funnel["Stage"], x=funnel["Count"],
    textposition="inside", textinfo="value+percent initial",
    marker=dict(color=["#2E86AB", "#A23B72", "#F18F01", "#6A4C93", "#C73E1D", "#3FA796"]))
)
fig_p.update_layout(title="Conversion Funnel (Interactive)", template="plotly_white")
fig_p.write_html(OUT_DIR / "funnel_interactive.html")

# --------------------------------------------------------------------------- #
# 4. HTML Dashboard
# --------------------------------------------------------------------------- #
def img_tag(name, w="48%"):
    return f'<img src="{name}" style="width:{w}; margin:8px; border:1px solid #ddd; border-radius:6px;" alt="{name}">'

biggest_drop = funnel.loc[funnel["Drop_Off"].idxmax()]
best_channel = chan.loc[chan["Customer_Conv_Rate"].idxmax()]
worst_cac = chan.loc[chan["CAC"].fillna(9999).idxmax()]

dashboard = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Task 3 - Marketing Funnel & Conversion Dashboard</title>
<style>
  body{{font-family:Segoe UI,Roboto,Helvetica,Arial,sans-serif; margin:0; background:#f4f6f8; color:#222;}}
  .header{{background:#2d5a27; color:#fff; padding:24px 32px;}}
  .header h1{{margin:0; font-size:26px;}}
  .header p{{margin:6px 0 0; opacity:0.9; font-size:14px;}}
  .container{{max-width:1200px; margin:0 auto; padding:24px 32px;}}
  .kpi-row{{display:flex; gap:16px; margin-bottom:26px; flex-wrap:wrap;}}
  .kpi{{background:#fff; border:1px solid #e1e4e8; border-left:4px solid #2d5a27; border-radius:8px;
        padding:16px 20px; flex:1; min-width:170px; box-shadow:0 2px 6px rgba(0,0,0,0.04);}}
  .kpi .v{{font-size:26px; font-weight:700; color:#2d5a27;}}
  .kpi .l{{font-size:13px; color:#666; text-transform:uppercase; letter-spacing:.5px; margin-top:4px;}}
  .chart-grid{{display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:18px;}}
  .card{{background:#fff; border:1px solid #e1e4e8; border-radius:8px; padding:16px; box-shadow:0 2px 6px rgba(0,0,0,0.04);}}
  .card h3{{margin-top:0; font-size:15px; color:#2d5a27; border-bottom:2px solid #2d5a27; padding-bottom:6px;}}
  .insights{{background:#fff; border:1px solid #e1e4e8; border-radius:8px; padding:20px; margin-top:26px; box-shadow:0 2px 6px rgba(0,0,0,0.04);}}
  .insights h2{{font-size:17px; color:#2d5a27; margin-top:0;}}
  .insights ul{{padding-left:20px;}}
  .insights li{{margin-bottom:8px; line-height:1.5;}}
  .interactive{{margin-top:14px;}}
  .muted{{color:#666; font-size:13px;}}
  table{{border-collapse:collapse; width:100%; font-size:13px; margin-top:8px;}}
  th,td{{border:1px solid #ddd; padding:6px 8px; text-align:left;}}
  th{{background:#f2f2f2;}}
</style>
</head>
<body>
<div class="header">
  <h1>Task 3 — Marketing Funnel &amp; Conversion Analysis</h1>
  <p>Future Interns · Data Science &amp; Analytics · Funnel performance dashboard</p>
</div>
<div class="container">
  <div class="kpi-row">
    <div class="kpi"><div class="v">{visitors:,}</div><div class="l">Total Visitors</div></div>
    <div class="kpi"><div class="v">{customers:,}</div><div class="l">Customers</div></div>
    <div class="kpi"><div class="v">{overall_conv:.2f}%</div><div class="l">Overall Conv. Rate</div></div>
    <div class="kpi"><div class="v">${total_cost:,.0f}</div><div class="l">Total Marketing Cost</div></div>
    <div class="kpi"><div class="v">${total_revenue:,.0f}</div><div class="l">Total Revenue</div></div>
    <div class="kpi"><div class="v">{roi:.0f}%</div><div class="l">Marketing ROI</div></div>
  </div>

  <div class="chart-grid">
    <div class="card"><h3>Funnel Stages</h3>{img_tag("funnel_stages.png")}</div>
    <div class="card"><h3>Conversion by Channel</h3>{img_tag("conv_by_channel.png")}</div>
    <div class="card"><h3>CAC by Channel</h3>{img_tag("cac_by_channel.png")}</div>
    <div class="card"><h3>Revenue by Campaign</h3>{img_tag("revenue_by_campaign.png")}</div>
    <div class="card"><h3>Conversion by Device</h3>{img_tag("conv_by_device.png")}</div>
  </div>

  <div class="card interactive" style="grid-column:1/-1;">
    <h3>Interactive Conversion Funnel (Plotly)</h3>
    <iframe src="funnel_interactive.html" style="width:100%; height:420px; border:none; border-radius:6px;"></iframe>
  </div>

  <div class="insights">
    <h2>Key Funnel Insights &amp; Recommendations</h2>
    <ul>
      <li><strong>Funnel:</strong> {visitors:,} visitors produced {customers:,} customers — an end-to-end conversion rate of <b>{overall_conv:.2f}%</b>. The biggest drop-off is <b>{biggest_drop['Stage']}</b> (−{biggest_drop['Drop_Off']:,.0f} users), which is the stage to optimize first.</li>
      <li><strong>Channel quality:</strong> <b>{best_channel['Channel']}</b> converts visitors to customers at the highest rate ({best_channel['Customer_Conv_Rate']:.2f}%). Shift budget toward high-converting channels.</li>
      <li><strong>Efficiency:</strong> <b>{worst_cac['Channel']}</b> has the highest CAC (${worst_cac['CAC']:,.2f}) — re-evaluate spend there if ROAS doesn't justify it.</li>
      <li><strong>ROI:</strong> Marketing ROI is <b>{roi:.0f}%</b> (${total_revenue:,.0f} revenue vs ${total_cost:,.0f} cost).</li>
      <li><strong>Recommendation:</strong> (1) Fix the largest drop-off stage with better landing-page messaging and retargeting; (2) reallocate budget from high-CAC/low-conv channels to {best_channel['Channel']} and Email/Referral; (3) add lead-scoring nurture flows to move MQL→SQL→Opportunity faster; (4) A/B test landing pages and checkout to lift the visitor→lead rate.</li>
    </ul>
    <h3 style="margin-top:16px; font-size:14px;">Channel Performance Table</h3>
    {chan.sort_values('Customers', ascending=False).to_html(index=False, border=0, float_format=lambda x: f"{x:,.2f}")}
    <h3 style="margin-top:16px; font-size:14px;">Campaign Performance Table</h3>
    {camp.to_html(index=False, border=0, float_format=lambda x: f"{x:,.2f}")}
  </div>
  <p class="muted">Data: simulated marketing funnel (seeded, reproducible). Charts: Matplotlib + Plotly. Re-run <code>task3_funnel_analysis.py</code> to regenerate.</p>
</div>
</body>
</html>"""
OUT_DIR.joinpath("dashboard.html").write_text(dashboard, encoding="utf-8")

summary = {
    "visitors": int(visitors), "customers": int(customers), "overall_conversion_rate": round(overall_conv, 2),
    "total_cost": round(float(total_cost), 2), "total_revenue": round(float(total_revenue), 2), "roi": round(float(roi), 2),
    "biggest_drop_stage": biggest_drop["Stage"], "best_channel": best_channel.to_dict(),
}
OUT_DIR.joinpath("kpi_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
print("[Task 3] Charts + dashboard saved to outputs/")
print(f"         KPIs: visitors={visitors:,}, customers={customers:,}, conv={overall_conv:.2f}%, roi={roi:.0f}%")
