# M4 – Experiment Analysis

## 1. Randomization Balance Check

Before evaluating the experiment results, a descriptive randomization balance check was conducted to compare the control and free-delivery groups.

### 1.1 City Distribution

| City | Control (%) | Free Delivery (%) |
|---|---:|---:|
| Bengaluru | 34.06 | 34.39 |
| Gurugram | 18.17 | 17.67 |
| Hyderabad | 17.85 | 17.67 |
| Mumbai | 29.92 | 30.27 |

The city distribution is very similar across both groups, with only small percentage differences.

### 1.2 Customer Signup Date

Both groups had the same signup date range:

- Earliest signup date: 30 June 2025
- Latest signup date: 3 August 2026
- Control customers: 20,902
- Free-delivery customers: 21,098

### 1.3 Experiment Group Sizes

| Experiment Group | Assigned Customers |
|---|---:|
| Control | 20,902 |
| Free Delivery | 21,098 |
| Total | 42,000 |

### 1.4 Conclusion

The descriptive checks indicate that the control and free-delivery groups have reasonably similar city distributions and signup date ranges.

No obvious imbalance was identified in these characteristics. These findings support the comparability of the experiment groups, although they do not establish balance across every possible customer characteristic.

## 2. Experiment Novelty Effect

The free-delivery treatment initially increased night orders per assigned customer compared with the control group. However, the treatment advantage gradually declined over the eight-week experiment.

| Week Starting | Control | Free Delivery |
|---|---:|---:|
| 28 Sep 2026 | 0.0794 | 0.1084 |
| 05 Oct 2026 | 0.0789 | 0.1003 |
| 12 Oct 2026 | 0.0851 | 0.0954 |
| 19 Oct 2026 | 0.0790 | 0.0904 |
| 26 Oct 2026 | 0.0801 | 0.0883 |
| 02 Nov 2026 | 0.0815 | 0.0917 |
| 09 Nov 2026 | 0.0819 | 0.0880 |
| 16 Nov 2026 | 0.0843 | 0.0842 |

### Key Findings

- Free delivery generated a higher night-order frequency during the initial weeks.
- The difference between treatment and control gradually decreased.
- During the final week, both groups performed almost identically.
- This indicates a possible promotional novelty effect, where the initial customer response weakened over time.

### Business Interpretation

The initial increase in night orders does not necessarily indicate a sustainable long-term improvement. Zippto should evaluate the promotion's contribution margin and customer behaviour before expanding free delivery.

The final week's result is a warning signal, but it does not independently prove that the promotion has permanently stopped working.

## 3. Financial Impact of Free Delivery

The financial analysis shows that the free-delivery treatment increased night-order volume but generated lower contribution margin than the control group.

### Financial Comparison

| Metric | Control | Free Delivery |
|---|---:|---:|
| Total Orders | 13,589 | 15,754 |
| Net Revenue | ₹17,25,602.99 | ₹16,10,978.58 |
| Rider Cost | ₹7,88,162 | ₹9,13,732 |
| Packaging Cost | ₹95,123 | ₹1,10,278 |
| Variable Contribution Margin | ₹8,42,317.99 | ₹5,86,968.58 |
| Average Order Value | ₹463.57 | ₹464.81 |
| Contribution Margin per Order | ₹61.99 | ₹37.26 |
| Contribution Margin per Assigned Customer | ₹40.30 | ₹27.82 |

### Key Findings

1. Free delivery generated approximately 15.9% more night orders than the control group.
2. Contribution margin per order decreased from ₹61.99 to ₹37.26.
3. Contribution margin per assigned customer decreased from ₹40.30 to ₹27.82.
4. Higher order volume did not translate into higher contribution margin.

### Business Interpretation

The experiment indicates that free delivery successfully encouraged additional night orders. However, the treatment group generated lower variable contribution margin per assigned customer.

Therefore, increasing order volume alone is not sufficient justification for continuing the promotion. Zippto should evaluate the promotion's cost and profitability before expanding it.

**Preliminary recommendation:** Avoid a blanket free-delivery rollout. Consider targeted promotions and evaluate their incremental contribution margin.

## 4. Delivery Fee Validation

The delivery-fee comparison confirms that the free-delivery treatment was implemented successfully.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Total Orders | 13,589 | 15,754 |
| Total Delivery Fee | ₹3,39,725 | ₹0 |
| Average Delivery Fee | ₹25 | ₹0 |
| Zero Delivery-Fee Orders | 25 | 15,754 |

### Findings

- All 15,754 free-delivery treatment orders had zero delivery-fee revenue.
- The control group generated ₹3,39,725 in delivery-fee revenue.
- The delivery-fee waiver is already reflected in the platform revenue calculation.
- No additional delivery-fee deduction should be applied when calculating contribution margin.

### Conclusion

The financial impact of free delivery is already captured in the calculated variable contribution margin. The promotion increased order volume but reduced contribution margin per order and per assigned customer.

## 5. Statistical Significance of Contribution Margin

A Welch's independent two-sample t-test was conducted to compare customer-level contribution margin between the control and free-delivery groups.

### Results

| Metric | Result |
|---|---:|
| Control CM per Customer | ₹40.30 |
| Free Delivery CM per Customer | ₹27.82 |
| Difference (Treatment − Control) | −₹12.48 |
| P-value | 5.50 × 10⁻⁴⁸ |

### Interpretation

The free-delivery group generated ₹12.48 less variable contribution margin per assigned customer than the control group.

The p-value is substantially below the conventional 0.05 significance threshold. This provides strong statistical evidence of a negative contribution-margin difference between the groups.

### Business Conclusion

Although free delivery increased night-order frequency, it reduced contribution margin per assigned customer.

Therefore, increased order volume should not be treated as evidence of improved profitability.

Zippto should avoid a blanket free-delivery rollout and consider more targeted promotions that protect contribution margin.

## 6. Confidence Interval Analysis

A 95% confidence interval was calculated for the difference in customer-level variable contribution margin between the free-delivery treatment and control groups.

| Metric | Result |
|---|---:|
| Difference (Treatment − Control) | −₹12.48 |
| 95% Confidence Interval | −₹14.16 to −₹10.80 |
| P-value | 5.50 × 10⁻⁴⁸ |

### Interpretation

The estimated contribution-margin reduction is ₹12.48 per assigned customer.

The 95% confidence interval indicates that the reduction is likely to lie between ₹10.80 and ₹14.16 per assigned customer.

Since the entire confidence interval is below zero, the negative contribution-margin impact is statistically significant.

### Final Experiment Conclusion

Free delivery increased night-order frequency by approximately 14.85%, but reduced variable contribution margin per assigned customer by approximately 30.97%.

The promotion also showed a declining order-frequency advantage over the eight-week experiment.

Therefore, a blanket free-delivery strategy is not recommended based on the observed experiment economics. Targeted promotions should be tested with contribution margin as a primary success metric.

---

**Report Status:** M4 Experiment Analysis Completed

**Experiment Groups:** 20,902 Control Customers and 21,098 Free-Delivery Customers

**Analysis Period:** 28 September 2026 – 22 November 2026