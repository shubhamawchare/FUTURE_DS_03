# Task 3 — Marketing Funnel & Conversion Performance Analysis

**Future Interns — Data Science & Analytics Internship (2026)**
**Track:** DS · **Repo format:** `FUTURE_DS_03`
**Task:** 03 — Marketing Funnel & Conversion Performance Analysis

---

## 📋 About the task

Analyze marketing and lead funnel data to understand where users drop off (visitors → leads → customers), which channels bring high-quality leads, and how conversion rates can be improved.

## 📊 Dataset

The analysis uses a simulated, self-created dataset (explicitly permitted by the task brief) that reflects a real-world marketing funnel scenario.

- **File:** `data/marketing_funnel.csv`
- **Rows:** 20,000

> The task allows any public, private, simulated, or self-created dataset aligned with the objective.
> Recommendations in the brief: Online Retail / Superstore (Task 1), Telco/SaaS churn (Task 2), Google Analytics / Bank Marketing (Task 3).

## 🛠️ Tools used

- Python (pandas, numpy, matplotlib, seaborn, plotly)
- Jupyter Notebook (analytical logic documented here: `notebooks/`)
- Matplotlib + Plotly for charts and interactive dashboards

> The brief is tool-flexible: Excel, Power BI, Tableau, Google Sheets, VS Code, Python, etc. are all acceptable.

## 📁 Repository structure

```
FUTURE_DS_03/
├── README.md                      # this file
├── task03_funnel_analysis.py   # reproducible analysis script (generates data + charts + dashboard)
├── data/
│   └── marketing_funnel.csv                 # analysis dataset
├── notebooks/
│   └── Task03_Funnel_Analysis.ipynb   # Jupyter notebook documenting the analysis
└── outputs/
    ├── dashboard.html             # client-ready HTML dashboard
    ├── kpi_summary.json           # headline KPIs (machine-readable)
    ├── *.png                      # static charts
    └── *.html                     # interactive Plotly charts
```

## 🔑 Key findings


- **Total visitors:** 16,294 — 173 customers (**1.06% end-to-end conversion**).
- **Total marketing cost:** ${summary['total_cost']:,.0f} — **total revenue:** ${summary['total_revenue']:,.0f} — **marketing ROI:** -91%.
- **Biggest drop-off stage:** Lead — the first stage to optimize.
- **Best-converting channel:** Direct (1.35% visitor→customer).


## 💡 Recommendations


1. Fix the largest drop-off stage first — improve landing-page messaging and add retargeting there.
2. Shift budget from high-CAC / low-conversion channels to the best-converting channel (and Email/Referral).
3. Add lead-scoring nurture flows to move MQL → SQL → Opportunity faster.
4. A/B test landing pages and checkout to lift the visitor → lead conversion rate.


## 🚀 How to reproduce

```bash
# 1. Clone / open this repository
# 2. Install dependencies
pip install pandas numpy matplotlib seaborn plotly jupyter nbformat openpyxl

# 3. Run the analysis (regenerates the dataset, charts and dashboard)
python task03_funnel_analysis.py

# 4. Open the client-ready dashboard
#    outputs/dashboard.html
# 5. Or explore the logic in the notebook
#    notebooks/Task03_Funnel_Analysis.ipynb
```

## 📣 Showcase your work

Per the internship guidelines:
1. Upload this project to a **public GitHub repository** named `FUTURE_DS_03`.
2. Add proper documentation (this README), files, and dashboard links.
3. Share a professional post on **LinkedIn** highlighting the problem, key insights, tools used and learnings.
4. Tag and follow **Future Interns**: https://www.linkedin.com/company/future-interns/

---

*Self-paced internship task. Dashboards/visualizations are optional but strongly recommended.
Treat each task as if it were for a real client — focus on insights, not just charts.*

