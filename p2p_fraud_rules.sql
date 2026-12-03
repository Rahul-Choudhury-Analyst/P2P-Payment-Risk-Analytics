-- =====================================================================
-- RULE 1: UTR SPOOFING / DUPLICATE UTR DETECTION (Using ROW_NUMBER)
-- Business Logic: Flags any 12-digit UTR reused across multiple P2P orders.
-- =====================================================================
WITH utr_ranked AS (
    SELECT 
        order_id,
        user_id,
        merchant_id,
        timestamp,
        utr_number,
        amount_inr,
        ROW_NUMBER() OVER(PARTITION BY utr_number ORDER BY timestamp ASC) AS utr_usage_count
    FROM p2p_transactions
)
SELECT 
    order_id,
    user_id,
    merchant_id,
    timestamp,
    utr_number,
    amount_inr,
    utr_usage_count
FROM utr_ranked
WHERE utr_usage_count > 1
ORDER BY utr_number, timestamp;


-- =====================================================================
-- RULE 2: HIGH-VELOCITY SMURFING / STRUCTURING (Using LAG Window Function)
-- Business Logic: Detects users making rapid INR 45,000 - 49,500 UPI deposits
-- within 15 minutes of their previous transaction to evade INR 50k thresholds.
-- =====================================================================
WITH velocity_check AS (
    SELECT 
        order_id,
        user_id,
        device_id,
        timestamp,
        amount_inr,
        LAG(timestamp) OVER(PARTITION BY user_id ORDER BY timestamp ASC) AS prev_tx_time,
        EXTRACT(EPOCH FROM (timestamp - LAG(timestamp) OVER(PARTITION BY user_id ORDER BY timestamp ASC))) / 60.0 AS mins_since_last_tx
    FROM p2p_transactions
    WHERE payment_method = 'UPI'
      AND amount_inr BETWEEN 45000 AND 49500
)
SELECT 
    user_id,
    device_id,
    COUNT(order_id) AS rapid_smurf_tx_count,
    ROUND(SUM(amount_inr), 2) AS total_structured_inr,
    ROUND(AVG(mins_since_last_tx), 1) AS avg_gap_mins
FROM velocity_check
WHERE mins_since_last_tx <= 15
GROUP BY user_id, device_id
ORDER BY total_structured_inr DESC;


-- =====================================================================
-- RULE 3: THIRD-PARTY UPI & HIGH-RISK MERCHANT RING (Multi-Table JOIN)
-- Business Logic: Identifies merchants with the highest chargeback exposure
-- from unverified third-party UPI accounts (kyc_name_match = 'No').
-- =====================================================================
SELECT 
    m.merchant_id,
    m.merchant_name,
    m.verified_badge,
    COUNT(t.order_id) AS third_party_chargebacks,
    ROUND(SUM(t.amount_inr), 2) AS total_chargeback_loss_inr,
    ROUND(AVG(u.risk_score), 1) AS avg_buyer_risk_score
FROM p2p_transactions t
JOIN dim_merchants m ON t.merchant_id = m.merchant_id
JOIN user_kyc_profiles u ON t.user_id = u.user_id
WHERE t.kyc_name_match = 'No'
  AND t.alert_status = 'Chargeback_Filed'
GROUP BY m.merchant_id, m.merchant_name, m.verified_badge
ORDER BY total_chargeback_loss_inr DESC;