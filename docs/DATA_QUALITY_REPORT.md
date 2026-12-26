# Data Quality Report (M1): Zippto Night Owl

**Status: COMPLETED**

## 1. Objective

The purpose of this data quality audit is to identify and correct issues in the Zippto Night Owl dataset before performing business analysis.

The audit covers:
- Duplicate records and repeated order IDs.
- Timestamp inconsistencies (UTC and IST).
- Inconsistent city names.
- Test orders.
- Refund records.
- Missing and invalid values.
- Unmatched customer, store and rider IDs.

The original data is preserved, and cleaning decisions are documented to maintain auditability.

---

## 2. Reference Table Validation

The following reference tables were checked using Python.

| Table | Rows Before | Rows Affected | Cleaning Method | Rows After |
|---|---:|---:|---|---:|
| customers.csv | 42,000 | 0 | No duplicates or blank IDs found | 42,000 |
| stores.csv | 28 | 0 | No issues found | 28 |
| riders.csv | 240 | 0 | No issues found | 240 |
| experiment_assignment.csv | 42,000 | 0 | No issues found | 42,000 |

### Additional Reference Table Checks

- City names in the customers, stores and riders reference tables are consistent.
- The four canonical cities are Bengaluru, Mumbai, Gurugram and Hyderabad.
- Customer IDs and experiment assignment IDs match one-to-one.
- No unmatched customer IDs were found between customers and experiment assignments.
- All experiment assignments were created on 28 September 2026.

### Experiment Group Distribution

| Experiment Group | Assigned Customers |
|---|---:|
| Control | 20,902 |
| Free Delivery | 21,098 |
| **Total** | **42,000** |

---

## 3. Raw Orders Dataset Overview

The original `orders.csv` contains 340,249 rows and 15 columns.

### Original Columns

- order_id
- customer_id
- store_id
- rider_id
- city
- created_at
- source_system
- status
- gmv
- discount
- delivery_fee
- promo_code
- promised_minutes
- delivered_minutes
- is_test

### Original Order Status Distribution

| Status | Rows |
|---|---:|
| DELIVERED | 321,328 |
| REFUNDED | 10,128 |
| CANCELLED | 8,793 |
| **Total** | **340,249** |

### Test Order Distribution

| Test Flag | Rows |
|---|---:|
| False | 339,332 |
| True | 917 |
| **Total** | **340,249** |

---

## 4. Duplicate Record Audit

The raw orders dataset contained repeated order IDs and exact duplicate records.

### Duplicate Analysis

| Check | Result |
|---|---:|
| Raw order rows | 340,249 |
| Unique order IDs | 336,547 |
| Repeated order IDs | 3,702 |
| Exact duplicate rows | 1,133 |
| Extra rows removed by order-ID deduplication | 3,702 |
| Rows after deduplication | 336,547 |

### Cleaning Decision

1. Exact duplicate records were identified.
2. Repeated order IDs were examined after timestamp and city normalization.
3. No conflicting business records were found among repeated order IDs.
4. One record per order ID was retained using `drop_duplicates(subset='order_id', keep='first')`.

**Important:** The 1,133 exact duplicate rows are included within the 3,702 extra rows removed. They must not be added again when calculating total removed rows.

---

## 5. Timestamp Standardization

The raw dataset contains timestamps in two formats:

- UTC timestamps from the `legacy_pos` source.
- Naive timestamps from the app source, treated as IST based on the source-system audit.

### Timestamp Audit

| Check | Result |
|---|---:|
| Raw rows containing UTC timestamps | 102,224 |
| UTC conversion | UTC to Asia/Kolkata |
| Naive app timestamps | Assumed IST |

### Cleaning Decision

- UTC timestamps were converted to Indian Standard Time (IST).
- Naive app timestamps were treated as IST based on the source-system audit.
- The original timestamp values were preserved for audit purposes.
- IST timestamps were used to derive order dates, hours, night/day classifications and launch-period flags.

### Business Rule

All time-based business analysis uses IST.

- Night orders: 00:00 to before 04:00 IST.
- Launch date: 28 September 2026, 00:00 IST.
- Orders before the launch date are excluded from since-launch analysis.

---

## 6. City Name Standardization

The raw orders dataset contained 13 distinct city-name variants.

### Cleaning Decision

City names were standardized using an explicit mapping based on the authoritative `stores.csv` reference table.

The four canonical city names are:

1. Bengaluru
2. Mumbai
3. Gurugram
4. Hyderabad

### Validation

- All city variants were mapped to canonical city names.
- Store IDs were used as the authoritative reference for city mapping.
- No orders remained with missing city mappings after normalization.

---

## 7. Test Order Removal

Test orders must not be included in business performance calculations.

### Test Order Audit

| Check | Rows |
|---|---:|
| Test records in raw dataset | 917 |
| Unique test records after order-ID deduplication | 900 |
| Business records retained after test exclusion | 335,647 |

### Cleaning Decision

- The `is_test` column was used to identify test orders.
- Test orders were excluded from business analysis.
- Excluded test records should be preserved separately for audit purposes.

---

## 8. Refund Record Handling

Refund records were identified as negative GMV rows.

### Refund Audit

| Check | Result |
|---|---:|
| Raw refund rows | 10,128 |
| Unique refund IDs | 10,005 |
| Exact duplicate refund rows | 42 |
| Refund record format | Negative GMV |
| Refund ID convention | Original order ID followed by `-R` |

### Cleaning Decision

- Refund records were separated from the delivered-order analysis.
- Negative GMV values represent refunded amounts.
- Absolute values were used when calculating refunded GMV.
- Refund IDs were linked to original orders by removing the `-R` suffix.
- Duplicate refund records were handled during deduplication.

Refunds were associated with their original orders for date, city and night/day classification.

**Important:** Refund records must not be counted as additional delivered orders.

---

## 9. Final Order Classification

After order-ID deduplication and test-order exclusion, the business dataset contained 335,647 records.

| Category | Rows |
|---|---:|
| Delivered orders | 316,981 |
| Refund records | 10,005 |
| Cancelled orders | 8,661 |
| **Total Business Records** | **335,647** |

The delivered-order dataset was used for unit economics and operational performance analysis. Refund records were handled separately for refund-related calculations.

---

## 10. Derived Fields for Analysis

The following fields were prepared from the cleaned data:

| Derived Field | Purpose |
|---|---|
| created_at_raw | Preserve original timestamp |
| created_at_ist | Standardized IST timestamp |
| order_date | Extracted order date |
| order_hour | Extracted order hour |
| time_period | Classify orders as Night or Day |
| since_launch | Identify orders on or after launch |
| hour_band | Group orders into hour bands |
| week_start | Identify Monday-based week start |

### Hour Band Definitions

| Hour Band | Time |
|---|---|
| Night | 00:00–03:59 |
| Early Morning | 04:00–05:59 |
| Day | 06:00–21:59 |
| Late Evening | 22:00–23:59 |

---

## 11. Final Data Quality Validation

The final validation was performed using Python against the raw orders dataset and reference tables.

### 11.1 Missing Values

| Column | Missing Rows | Explanation / Decision |
|---|---:|---|
| promo_code | 280,899 | Optional promotional field; retained as missing |
| delivered_minutes | 18,921 | Missing only in refunded and cancelled records |

The 18,921 missing delivery-time values consist of:
- Refunded orders: 10,128
- Cancelled orders: 8,793

Delivered orders have no missing delivery-time values. Missing values were not replaced with zero.

### 11.2 Unmatched Customer, Store and Rider IDs

| Validation | Unmatched Rows | Result |
|---|---:|---|
| Customer IDs | 917 | All belong to test orders |
| Store IDs | 0 | No unmatched IDs |
| Rider IDs | 0 | No unmatched IDs |
| Delivered orders with missing rider IDs | 0 | No missing rider IDs |

Further investigation confirmed that all 917 unmatched customer records have `is_test = True`:
- 886 delivered test records.
- 31 cancelled test records.

These records were excluded from business analysis as test orders.

### 11.3 Reference Table Duplicate Validation

| Reference Table | Duplicate IDs |
|---|---:|
| Customers | 0 |
| Stores | 0 |
| Riders | 0 |

No duplicate IDs were found in the three reference tables.

### 11.4 Numeric and Status Validation

| Validation | Result |
|---|---:|
| Invalid GMV values | 0 |
| Invalid discount values | 0 |
| Invalid delivery fee values | 0 |
| Invalid promised minutes | 0 |
| Invalid order statuses | 0 |

Missing delivery-time values were investigated separately and were found only in refunded and cancelled records.

### 11.5 Validation Conclusion

The validation confirmed that:
- Missing promotional codes are retained as optional values.
- Missing delivery times are associated with non-delivered orders.
- All unmatched customer IDs belong to test orders.
- All store and rider IDs match their reference tables.
- No duplicate IDs exist in the reference tables.
- No invalid order statuses or invalid values were found in the checked numeric columns.

No additional removal or imputation was required for these findings.

---

## 12. Important Business Analysis Rules

The following rules were maintained to protect the accuracy of the business analysis:

1. Q11 UTC timestamp counts are calculated from the original raw dataset before cleaning.
2. Duplicate checks consider repeated order IDs and exact duplicate records separately.
3. All night/day and launch-period classifications use IST timestamps.
4. Refunds are linked to their original orders.
5. Test orders are excluded from business analysis.
6. Delivered orders are used for operational and unit economics analysis.
7. Refund records are handled separately and are not treated as additional delivered orders.
8. Removed records should be retained with their cleaning reason wherever applicable.
9. Original raw files are preserved and not overwritten.

---

## 13. Conclusion

The initial audit identified several important data quality issues in the Zippto Night Owl dataset, including repeated order IDs, exact duplicate rows, mixed timestamp formats, inconsistent city-name variants, test orders and refund records.

The confirmed cleaning process establishes a consistent dataset for subsequent business analysis.

M1 is COMPLETED. The identified data quality issues have been investigated, cleaning decisions documented, and validation checks performed.