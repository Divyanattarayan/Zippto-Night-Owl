# 🌙 Zippto Night Owl Analytics
### Are Late-Night Grocery Deliveries Profitable?

## 📌 Project Overview

Zippto is a 10-minute grocery delivery platform operating late-night services between 12 AM and 4 AM across four Indian cities.

This project investigates whether late-night orders contribute to business profitability or create financial losses.

The analysis evaluates order performance, unit economics, customer purchasing behaviour, and a free-delivery A/B experiment to provide data-driven business recommendations.

## 🎯 Business Objectives

- Evaluate the profitability of late-night orders.
- Compare night and daytime business performance.
- Identify city-level differences in contribution margin.
- Understand customer retention and purchasing behaviour.
- Measure the impact of free delivery on order frequency and profitability.
- Forecast night-order demand for the next four weeks.

## 🛠️ Tools & Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Plotly
- Streamlit
- Jupyter Notebook
- Git & GitHub

## 📊 Key Business Findings

| Metric | Result |
|---|---:|
| Total delivered orders since launch | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Daytime contribution margin per order | ₹97.17 |
| Night contribution margin per order | -₹21.52 |
| Night repeat customer rate | 85.72% |
| Night customer daytime overlap | 86.31% |

### A/B Experiment Findings

- Free delivery increased night orders per assigned user by 14.85%.
- Contribution margin per assigned user decreased from ₹40.30 to ₹27.82.
- The experiment indicates a trade-off between order growth and profitability.
- A blanket free-delivery rollout is not recommended.

### Bonus Analysis

**1. Daytime Customer Behaviour**

86.31% of night customers also placed daytime orders. However, they did not demonstrate higher daytime order frequency or spending per customer than non-night customers.

**2. Four-Week Night Demand Forecast**

A Linear Regression model was used to forecast weekly night orders based on eight weeks of historical observations.

| Week Starting | Forecast Orders |
|---|---:|
| 23 November 2026 | 3,436 |
| 30 November 2026 | 3,384 |
| 7 December 2026 | 3,332 |
| 14 December 2026 | 3,281 |

These are estimates based on the observed trend, not guaranteed demand.

## 📈 Interactive Dashboard

Explore the deployed dashboard to interact with Zippto's business performance data.

### 🚀 [Open Live Streamlit Dashboard](https://zippto-night-owl-data-insights-2026.streamlit.app/)

The interactive dashboard includes:

- Executive business performance KPIs.
- Day vs Night performance comparisons.
- City-level performance analysis.
- Hourly order analysis.
- Delivery performance.
- Free-delivery A/B experiment analysis.
- Weekly order and GMV trends.
- Customer behaviour insights.
- Four-week night-demand forecast.
- Six sidebar filters for exploring the available aggregated data.

The public dashboard uses aggregated datasets to protect customer and order-level information.

## 📁 Project Structure

```text
Zippto-Night-Owl/
│
├── data/
│   ├── raw/                       # Private raw datasets
│   └── processed/                 # Private processed datasets
│
├── notebooks/
│   ├── 02_Data_Quality_Audit.ipynb
│   └── 03_Business_Questions_Analysis.ipynb
│
├── scripts/
│   ├── clean_data.py
│   ├── m1_final_validation.py
│   ├── m2_hour_band_analysis.py
│   └── create_public_dashboard_data.py
│
├── dashboard/
│   ├── app.py
│   ├── app_backup.py
│   ├── requirements.txt
│   └── public_data/
│       ├── public_orders_aggregate.csv
│       ├── public_hourly_aggregate.csv
│       ├── public_experiment_summary.csv
│       ├── public_customer_insights.csv
│       └── public_experiment_group_sizes.csv
│
├── docs/
│   ├── DATA_QUALITY_REPORT.md
│   ├── M2_Unit_Economics_Analysis.md
│   ├── M3_Business_Questions_Answers.md
│   ├── M4_Experiment_Analysis.md
│   ├── M6_CFO_Decision_Memo.md
│   └── M7_AI_Judgment_Report.md
│
├── outputs/
│   ├── M2_hour_band_city_analysis.csv
│   └── bonus_night_demand_forecast.csv
│
├── reports/
├── README.md
└── PROJECT_PROGRESS.md
```

**Data Privacy:** Raw and processed order-level datasets are kept private and are not included in the public dashboard deployment. Only aggregated public datasets are used by the deployed Streamlit application.

## 🚀 Run the Dashboard Locally

### 1. Clone the repository

```bash
git clone https://github.com/Divyanattarayan/Zippto-Night-Owl.git
```

### 2. Navigate to the project folder

```bash
cd Zippto-Night-Owl
```

### 3. Install dependencies

```bash
python -m pip install -r dashboard/requirements.txt
```

### 4. Run Streamlit

```bash
python -m streamlit run dashboard/app.py
```

The dashboard will open in your browser.

**Note:** The public dashboard requires the aggregated CSV files inside `dashboard/public_data/` and the forecast CSV inside `outputs/`. The public GitHub repository includes the aggregated dashboard datasets, not the private raw or processed datasets
