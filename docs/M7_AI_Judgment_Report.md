# M7 – AI Judgment Report

## 1. How AI Helped in This Project

AI tools were used as assistants throughout the Zippto Night Owl analysis.

The main areas where AI helped were:

- **Data cleaning:** Helped develop Python and Pandas logic for identifying duplicate orders, handling timestamps and preparing clean datasets.
- **Data analysis:** Assisted with calculating business metrics such as order volume, AOV, repeat rate and contribution margin.
- **Experiment analysis:** Helped compare the control and free-delivery groups and interpret changes in order frequency and contribution margin.
- **Dashboard development:** Assisted in building an interactive Streamlit dashboard with filters, KPIs, charts and experiment results.
- **Documentation:** Helped organize the findings into data-quality reports, business-question answers and the CFO decision memo.
- **Debugging:** Helped identify and resolve Python errors, missing files and dashboard implementation issues.

## 2. How AI Outputs Were Verified

AI-generated outputs were not accepted without verification.

The following checks were performed:

1. Compared raw and cleaned dataset row counts.
2. Checked duplicate order IDs and verified the number of removed records.
3. Checked city mappings against the authoritative stores dataset.
4. Verified UTC-to-IST timestamp conversion and night-hour classification.
5. Recalculated financial metrics using the cost-sheet assumptions.
6. Checked experiment group sizes against the original assignment file.
7. Verified that experiment denominators included all assigned users, including users with zero orders.
8. Compared dashboard figures with the previously calculated analysis results.

These checks helped reduce the risk of incorrect conclusions.

## 3. One Incorrect AI Suggestion Identified

### Incorrect AOV Calculation

During the analysis, an AI-generated calculation used GMV after discounts (`GMV - discount`) to calculate Average Order Value.

However, Question 4 explicitly asked for average order value using GMV.

The correct formula is:

**AOV = Total Gross GMV / Number of Delivered Orders**

The corrected results were:

- Day AOV: ₹575.30
- Night AOV: ₹475.08

The earlier discounted-GMV calculation was not used in the final answer.

This demonstrated why business definitions in the assignment must be checked before accepting AI-generated calculations.

## 4. Where Human Judgment Was Necessary

Human judgment was especially important in:

- Understanding the difference between gross GMV, discounted GMV and net GMV after refunds.
- Deciding how fixed night-store costs should be included, including nights when stores had zero orders.
- Avoiding incorrect attribution of fixed store costs to individual experiment groups.
- Interpreting increased order frequency alongside reduced contribution margin.
- Distinguishing a possible novelty effect from a proven long-term trend.
- Making the final business recommendation based on profitability rather than order growth alone.

## 5. Key Learning

This project demonstrated that AI can significantly speed up data analysis, coding, debugging and documentation.

However, AI-generated results can contain incorrect assumptions or calculations. Business definitions, source data, formulas and final conclusions must be independently verified.

**My key takeaway:** AI is a useful analytical assistant, but the analyst remains responsible for data accuracy, business interpretation and final decisions.