# M3 – Business Questions & Answers
## Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

### 1. Objective

This report answers the 12 business questions using the cleaned Zippto order dataset.

The analysis compares night orders (00:00–03:59 IST) against day orders and evaluates GMV, revenue, contribution margin, customer behaviour, refunds and experiment performance.

### 2. Analysis Definitions

| Metric | Definition |
|---|---|
| Night Orders | Orders created between 00:00 and 03:59 IST |
| Day Orders | Orders created between 04:00 and 23:59 IST |
| Launch Date | 28 September 2026 |
| Since Launch | Orders created on or after 28 September 2026 |
| AOV | Gross GMV ÷ Delivered Orders |
| Net GMV | Gross GMV − Refunded GMV |
| On-Time Delivery | Delivered minutes ≤ Promised minutes |
| GMV Refund Rate | Refunded GMV ÷ Gross GMV × 100 |
| Repeat Night Customer | Customer with at least two night orders |

### Q1. How many delivered orders are there after cleaning across all 16 weeks?

**Answer: 316,981 delivered orders.**

After removing duplicate order IDs, excluding test orders and separating delivered, refunded and cancelled records, the final delivered dataset contains 316,981 orders.

**Finding:** The cleaned dataset provides the foundation for the remaining business analysis.

### Q2. What is the Net GMV by City Since Launch?

**Definition:**

Net GMV = Gross GMV − Refunded GMV

City names were standardized using the authoritative `stores.csv` mapping through `store_id`. This consolidates inconsistent spellings into four official cities.

| Rank | City | Gross GMV (₹) | Refunded GMV (₹) | Net GMV (₹) |
|---:|---|---:|---:|---:|
| 1 | Bengaluru | 3,27,68,928.70 | 6,45,156.96 | 3,21,23,771.74 |
| 2 | Mumbai | 2,97,50,190.00 | 5,86,162.51 | 2,91,64,027.49 |
| 3 | Gurugram | 1,73,51,666.92 | 3,34,294.26 | 1,70,17,372.66 |
| 4 | Hyderabad | 1,71,33,019.82 | 3,17,167.30 | 1,68,15,852.52 |

**Finding:** Bengaluru generated the highest net GMV at approximately ₹3.21 crore, followed by Mumbai.

Validation: 173,726 delivered orders were included, with zero unmatched store-to-city mappings.

### Q3. What percentage of orders are placed during night hours since launch?

| Metric | Value |
|---|---:|
| Total Delivered Orders | 173,726 |
| Night Orders | 29,343 |
| Day Orders | 144,383 |
| Night Order Share | 16.89% |

**Formula:**

Night Order Share = (Night Orders ÷ Total Orders) × 100

**Finding:** Approximately 16.89% of delivered orders since launch were placed during night hours.

### Q4. What is the Average Order Value (AOV) for night and day orders since launch?

**Definition:**

AOV = Total Gross GMV ÷ Number of Delivered Orders

| Period | AOV |
|---|---:|
| Day | ₹575.30 |
| Night | ₹475.08 |

**Finding:** Night orders have a lower average order value than day orders.

Note: AOV uses gross GMV, not GMV after discounts.

### Q5. What is the on-time delivery percentage for night vs day orders?

**Definition:**

On-Time Delivery Percentage = (On-Time Delivered Orders ÷ Total Delivered Orders) × 100

| Period | On-Time Orders | Total Orders | On-Time Percentage |
|---|---:|---:|---:|
| Day | 96,136 | 144,383 | 66.58% |
| Night | 23,566 | 29,343 | 80.31% |

**Finding:** Night orders have an on-time delivery rate of 80.31%, which is 13.73 percentage points higher than day orders.

### Q6. What is the contribution margin per order for night vs day?

**Financial Definitions:**

Platform Revenue = 22% × (GMV − Discount) + Delivery Fee

Variable Contribution Margin = Platform Revenue − Rider Cost − Packaging Cost

Fully Loaded Contribution Margin = Variable Contribution Margin − Fixed Night Store Cost

Packaging cost per order = ₹7.

Night rider cost = ₹58 per order.

Fixed night store cost = ₹2,300 per night-enabled store per night.

There are 16 night-enabled stores and 56 nights in the analysis period.

Total Fixed Night Store Cost = 16 × 56 × ₹2,300 = ₹20,60,800.

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Net Revenue (₹) | 2,00,67,264.76 | 33,36,581.57 |
| Rider Cost (₹) | 50,26,270.00 | 17,01,894.00 |
| Packaging Cost (₹) | 10,10,681.00 | 2,05,401.00 |
| Fixed Night Store Cost (₹) | 0.00 | 20,60,800.00 |
| Total Contribution Margin (₹) | 1,40,30,313.76 | -6,31,513.43 |
| **Contribution Margin per Order (₹)** | **97.17** | **-21.52** |

**Finding:**

Day orders generate a positive fully loaded contribution margin of ₹97.17 per order.

Night orders generate a negative fully loaded contribution margin of ₹21.52 per order.

However, night variable contribution margin before fixed store costs is positive at approximately ₹48.70 per order.

This indicates that the main profitability challenge is the fixed cost of operating night-enabled stores.

Fixed costs include all applicable store-nights, including nights with zero orders.

### Q7. Which city has the most negative night contribution margin per order?

The following analysis includes variable contribution margin and the fixed night store cost allocated to each city's four night-enabled stores over 56 nights.

| City | Night Orders | Variable CM (₹) | Fixed Cost (₹) | Fully Loaded CM (₹) | CM per Order (₹) |
|---|---:|---:|---:|---:|---:|
| Hyderabad | 5,061 | 2,51,303.83 | 5,15,200 | -2,63,896.17 | -52.14 |
| Gurugram | 5,239 | 2,49,820.05 | 5,15,200 | -2,65,379.95 | -50.65 |
| Mumbai | 8,973 | 4,30,778.42 | 5,15,200 | -84,421.58 | -9.41 |
| Bengaluru | 10,070 | 4,97,384.28 | 5,15,200 | -17,815.72 | -1.77 |

**Finding:** Hyderabad has the most negative fully loaded night contribution margin per order at -₹52.14, closely followed by Gurugram at -₹50.65.

Bengaluru performs best among the four cities, with a relatively small negative margin of ₹1.77 per order.

### Q8. What is the night customer repeat rate?

**Definition:**

Night Repeat Rate = (Repeat Night Customers ÷ Unique Night Customers) × 100

| Metric | Value |
|---|---:|
| Unique Night Customers | 8,968 |
| Repeat Night Customers | 7,687 |
| Night Repeat Rate | 85.72% |

**Finding:** 85.72% of night customers placed at least two night orders.

This indicates strong repeat engagement among night customers.

### Q9. What is the GMV refund rate for night vs day orders?

**Definition:**

GMV Refund Rate = (Refunded GMV ÷ Gross GMV) × 100

Refund transactions were matched with their original delivered orders using the original order ID. Negative refund GMV values were converted to positive refund amounts for calculation.

| Metric | Day | Night |
|---|---:|---:|
| Gross GMV (₹) | 8,30,63,651.18 | 1,39,40,154.26 |
| Refunded GMV (₹) | 15,03,782.75 | 3,78,998.28 |
| Delivered Orders | 1,44,383 | 29,343 |
| **GMV Refund Rate** | **1.81%** | **2.72%** |

**Finding:** Night orders have a higher GMV refund rate of 2.72%, compared with 1.81% during the day.

The difference is 0.91 percentage points.

Additional metric: The order refund rates are 2.99% for day orders and 4.62% for night orders. These measure refunded orders as a percentage of delivered orders and are different from GMV refund rates.

### Q10. How many duplicate order rows were removed?

| Metric | Count |
|---|---:|
| Raw Order Rows | 340,249 |
| Unique Order IDs | 336,547 |
| Duplicate Rows Removed | 3,702 |

**Finding:** A total of 3,702 extra records were removed using order ID-based deduplication.

### Q11. How many raw order rows have timestamps in UTC?

| Metric | Count |
|---|---:|
| Total Raw Order Rows | 340,249 |
| Raw Rows with UTC Timestamps | 102,224 |

**Finding:** 102,224 raw rows contained UTC timestamps.

Legacy POS timestamps were converted to Asia/Kolkata time, while app timestamps were interpreted as IST based on the source-system audit.

This standardization ensures consistent night and day classification.

### Q12. Does the free-delivery experiment increase night orders per assigned user?

**Experiment Groups:**

- Control: Customers assigned to the control group.
- Free Delivery: Customers assigned to the free-delivery experiment group.

The analysis uses assigned customers as the denominator, including customers who placed zero night orders.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Customers | 20,902 | 21,098 |
| Customers with Night Orders | 4,426 | 4,542 |
| Total Night Orders | 13,589 | 15,754 |
| Night Orders per Assigned User | 0.6501 | 0.7467 |
| Night Conversion Rate | 21.175% | 21.528% |
| Contribution Margin per Assigned User (₹) | 40.30 | 27.82 |

**Order Lift Calculation:**

Percentage Lift = ((Treatment Orders per User − Control Orders per User) ÷ Control Orders per User) × 100

Result: **14.85% increase in night orders per assigned user.**

**Statistical Significance:**

| Metric | Result |
|---|---:|
| Difference in Orders per User | 0.0966 |
| 95% Confidence Interval | 0.0670 to 0.1262 |
| Welch t-test p-value | 1.66 × 10⁻¹⁰ |

The increase in night orders per assigned user is statistically significant.

**Contribution Margin Impact:**

| Metric | Control | Free Delivery |
|---|---:|---:|
| Contribution Margin per Assigned User | ₹40.30 | ₹27.82 |

The free-delivery group generated ₹12.48 less contribution margin per assigned customer.

**Finding:**

Free delivery increased night orders per assigned user by 14.85%. However, contribution margin per assigned customer decreased from ₹40.30 to ₹27.82.

The additional order volume does not automatically translate into improved profitability.

Weekly results also show that the treatment advantage declined over the experiment period and was nearly absent in the final week. This suggests a possible novelty effect, although it does not prove one.

### 3. Overall Business Conclusions

The analysis highlights five important findings:

1. Night orders represent 16.89% of delivered orders since launch.
2. Night orders have a higher on-time delivery rate than day orders.
3. Night variable contribution margin is positive, but fixed night store costs make fully loaded night contribution margin negative.
4. Night orders have higher GMV refund rates than day orders.
5. Free delivery increases night order volume but reduces contribution margin per assigned customer.

### 4. Business Implication

Zippto should avoid expanding night operations based only on order growth.

The business should evaluate city-level profitability, optimize fixed night operating costs, investigate the higher night refund rate and carefully assess the economics of free delivery.

Bengaluru is closest to night profitability, while Hyderabad and Gurugram require greater attention.

The free-delivery experiment demonstrates that increased order volume must be evaluated alongside contribution margin before making a wider rollout decision.

---

**Report Status:** M3 Analysis Completed

**Dataset:** Zippto Night Owl v1.1

**Analysis Period:** 28 September 2026 – 22 November 2026 for since-launch metrics.