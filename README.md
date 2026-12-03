# P2P Payment Risk & Chargeback Analytics (Crypto P2P: INR UPI ↔ USDT)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Web3 Risk Analytics](https://img.shields.io/badge/Domain-Web3_P2P_Risk_&_AML-0A66C2?style=for-the-badge)

An end-to-end Web3 Payment Risk, Dispute Resolution, and Chargeback Analytics pipeline engineered with **Python, PostgreSQL, and Power BI Desktop** to simulate INR UPI/IMPS ↔ USDT P2P order flow, detect organized payment fraud typologies, and streamline compliance triage.

---

## Business Problem
Crypto P2P marketplaces and fiat on/off-ramps face severe financial exposure from third-party UPI chargeback rings, velocity structuring (smurfing), and duplicate UTR payment spoofing. High false-positive alert volumes slow down compliance teams and delay legitimate settlements. This project automates multi-typology fraud detection using PostgreSQL Window Functions and delivers an executive Power BI triage command center.

---

## Project Architecture & Tech Stack
* **Synthetic Data Engineering (`Python`):** Generated **5,000 P2P transactions** across **200 users** and **20 P2P merchants** over a 90-day window (Sep–Nov 2026) using `pandas` and `numpy`, structured into a normalized fact table and two dimension tables.
* **SQL Fraud Detection Engine (`PostgreSQL`):** Engineered anomaly detection rules (`p2p_fraud_rules.sql`) leveraging **CTEs, Window Functions (`ROW_NUMBER()`, `LAG()`), and multi-table `JOIN`s** to isolate high-velocity structuring, duplicate UTRs, and high-risk merchant clusters.
* **Executive BI & Triage Dashboard (`Power BI Desktop`):** Built a **Star Schema** data model with a dedicated `Dim_Date` table and custom **DAX measures** to track chargeback rates, false-positive ratios, SAR turnaround times, and prevented fraud losses.

---

## Verified KPI Results (90-Day Simulation)

| Risk & Compliance Metric | Verified Output |
| :--- | :--- |
| **Total P2P Volume** | ₹272.73M INR |
| **Prevented Fraud Loss** | ₹16.92M INR (₹1,69,19,431.52) |
| **Chargeback Rate** | 5.00% (250 Confirmed Chargebacks) |
| **False Positive Rate (FPR)** | 45.45% (500 False Positives / 1,100 Triggered Alerts) |
| **Avg SAR Turnaround Time (TAT)** | 21.80 Hours |

---

## Fraud Typologies Flagged & Key Findings

### Fraud Breakdown (600 Confirmed Fraud & Chargeback Cases)
* **Third-Party UPI & Chargeback Ring (`kyc_name_match = 'No'`):** **250 cases (41.67%)** — Accounts funding orders via unverified third-party bank accounts leading to downstream bank liens and chargebacks.
* **Velocity Smurfing / Structuring:** **200 cases (33.33%)** — Rapid-fire deposits of ₹45,000–₹49,500 executed within 15-minute windows to evade ₹50,000 reporting thresholds (flagged via PostgreSQL `LAG()`).
* **UTR Spoofing / Duplicate 12-Digit UTR Abuse:** **150 cases (25.00%)** — Fraudsters submitting identical 12-digit bank reference numbers across multiple P2P orders (flagged via `ROW_NUMBER()`).

### High-Risk Merchant Finding
* Unverified P2P merchants (**`CryptoDesk_IN_17`**, **`CryptoDesk_IN_20`**, **`CryptoDesk_IN_19`**, **`CryptoDesk_IN_18`**) accounted for the majority of Third-Party UPI chargeback exposure.
* **`CryptoDesk_IN_17`** emerged as the top risk outlier with **58 confirmed chargebacks** and **₹41.76L+ in losses** (Average Buyer Risk Score: **86.9**).

---

## Power BI Dashboard Previews

### Page 1 — Executive Command Center
Tracks core risk KPIs, 90-day Prevented Fraud Loss vs. Chargeback Loss trends, Fraud Breakdown by Typology, and Top High-Risk Merchants.
![Executive Command Center](images/page1_executive_command_center.png)

### Page 2 — Suspect & Merchant Triage
Interactive compliance investigation table (`Order ID`, `User ID`, `Merchant Name`, `UTR Number`, `KYC Match`, `Fraud Typology`, `Amount (INR)`, `Alert Status`) with conditional formatting and dynamic slicers for Payment Method, KYC Tier, Alert Status, and Date.
![Suspect & Merchant Triage](images/page2_suspect_merchant_triage.png)

---

## Repository Structure
* `generate_p2p_data.py` — Python script generating 5,000 synthetic P2P orders and dimension tables.
* `p2p_fraud_rules.sql` — PostgreSQL fraud detection queries (CTEs, `ROW_NUMBER()`, `LAG()`, multi-table `JOIN`s).
* `p2p_transactions.csv` — Fact table (5,000 P2P orders).
* `user_kyc_profiles.csv` — User KYC dimension table (200 profiles).
* `dim_merchants.csv` — P2P Merchant dimension table (20 merchants).
* `P2P_Risk_Dashboard.pbix` — 2-Page Power BI Desktop dashboard with Star Schema & DAX measures.
* `P2P_Risk_Dashboard.pdf` — Exported 2-page PDF report of the Power BI dashboard.
* `images/` — High-resolution PNG screenshots of the Power BI dashboard pages.