import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_USERS = 200
NUM_MERCHANTS = 20
TOTAL_TRANSACTIONS = 5000
END_DATE = datetime(2026, 11, 28, 23, 59, 59)
START_DATE = END_DATE - timedelta(days=90)
USDT_INR_RATE = 87.50


def generate_utr():
    """Generate a realistic 12-digit Indian banking UTR number."""
    return str(random.randint(400000000000, 699999999999))


def generate_ip():
    """Generate a realistic IPv4 address."""
    return f"{random.randint(49, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"


# ==========================================
# 1. GENERATE DIMENSION TABLE: USER KYC PROFILES
# ==========================================
cities = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Kolkata",
    "Pune", "Chennai", "Ahmedabad", "Jaipur", "Surat"
]
kyc_tiers = ["Tier 1", "Tier 2", "EDD"]

users_data = []
for i in range(1, NUM_USERS + 1):
    user_id = f"USR{i:03d}"
    tier = np.random.choice(kyc_tiers, p=[0.50, 0.35, 0.15])
    age_days = random.randint(5, 720)
    base_risk = random.randint(10, 45) if tier != "Tier 1" else random.randint(25, 65)
    users_data.append({
        "user_id": user_id,
        "account_age_days": age_days,
        "kyc_tier": tier,
        "city": random.choice(cities),
        "risk_score": base_risk,
        "primary_device_id": f"DEV-{random.randint(10000, 99999)}",
        "primary_ip": generate_ip()
    })

df_users = pd.DataFrame(users_data)

# ==========================================
# 2. GENERATE DIMENSION TABLE: P2P MERCHANTS
# ==========================================
merchants_data = []
for i in range(1, NUM_MERCHANTS + 1):
    merchant_id = f"MERCH{i:02d}"
    merchants_data.append({
        "merchant_id": merchant_id,
        "merchant_name": f"CryptoDesk_IN_{i:02d}",
        "verified_badge": "Yes" if i <= 15 else "No",
        "avg_completion_mins": round(random.uniform(2.5, 14.0), 1),
        "onboarding_date": (START_DATE - timedelta(days=random.randint(60, 500))).strftime("%Y-%m-%d")
    })

df_merchants = pd.DataFrame(merchants_data)

# Identify high-risk clusters for realistic injection
ring_users = [f"USR{i:03d}" for i in range(181, 196)]       # 15 users for Third-Party UPI Ring
smurf_users = [f"USR{i:03d}" for i in range(196, 201)]      # 5 users for Velocity Smurfing
high_risk_merchants = ["MERCH17", "MERCH18", "MERCH19", "MERCH20"]
vip_users = df_users[df_users["kyc_tier"].isin(["Tier 2", "EDD"])]["user_id"].tolist()[:25]

# ==========================================
# 3. GENERATE FACT TABLE: P2P TRANSACTIONS
# ==========================================
transactions = []

# --- Scenario A: UTR Spoofing / Duplicate UTR Abuse (150 rows = 3%) ---
# 50 spoofed UTRs reused 3 times each across different orders
for _ in range(50):
    spoofed_utr = generate_utr()
    fraud_user = random.choice(df_users["user_id"].tolist())
    user_row = df_users[df_users["user_id"] == fraud_user].iloc[0]
    base_time = START_DATE + timedelta(seconds=random.randint(0, 88 * 86400))

    for dup_idx in range(3):
        tx_time = base_time + timedelta(minutes=random.randint(5, 180) * dup_idx)
        amt_inr = round(random.uniform(15000, 85000), 2)
        transactions.append({
            "user_id": fraud_user,
            "merchant_id": random.choice(df_merchants["merchant_id"].tolist()),
            "timestamp": tx_time,
            "payment_method": "UPI",
            "utr_number": spoofed_utr,
            "amount_inr": amt_inr,
            "amount_usdt": round(amt_inr / USDT_INR_RATE, 2),
            "kyc_name_match": "Yes",
            "device_id": user_row["primary_device_id"],
            "ip_address": user_row["primary_ip"],
            "alert_status": "Confirmed_Fraud",
            "fraud_typology": "UTR_Spoofing",
            "sar_filed": "Yes",
            "resolution_hours": round(random.uniform(4.0, 24.0), 1)
        })

# --- Scenario B: Third-Party UPI & Chargeback Ring (250 rows = 5%) ---
for _ in range(250):
    fraud_user = random.choice(ring_users)
    user_row = df_users[df_users["user_id"] == fraud_user].iloc[0]
    tx_time = START_DATE + timedelta(seconds=random.randint(0, 89 * 86400))
    amt_inr = round(random.uniform(20000, 120000), 2)
    merchant = np.random.choice(
        high_risk_merchants + ["MERCH05", "MERCH10"],
        p=[0.22, 0.22, 0.22, 0.22, 0.06, 0.06]
    )
    transactions.append({
        "user_id": fraud_user,
        "merchant_id": merchant,
        "timestamp": tx_time,
        "payment_method": "UPI",
        "utr_number": generate_utr(),
        "amount_inr": amt_inr,
        "amount_usdt": round(amt_inr / USDT_INR_RATE, 2),
        "kyc_name_match": "No",
        "device_id": user_row["primary_device_id"],
        "ip_address": generate_ip(),  # Rotating IPs
        "alert_status": "Chargeback_Filed",
        "fraud_typology": "Third_Party_UPI",
        "sar_filed": "Yes",
        "resolution_hours": round(random.uniform(12.0, 48.0), 1)
    })

# --- Scenario C: Smurfing / High-Velocity Structuring (200 rows = 4%) ---
# 50 bursts of 4 rapid deposits within 15 minutes, each between INR 45,000 - 49,500
for _ in range(50):
    smurf_user = random.choice(smurf_users)
    user_row = df_users[df_users["user_id"] == smurf_user].iloc[0]
    burst_start = START_DATE + timedelta(seconds=random.randint(0, 89 * 86400))

    for step in range(4):
        tx_time = burst_start + timedelta(minutes=step * random.randint(2, 4))
        amt_inr = round(random.uniform(45000, 49500), 2)
        transactions.append({
            "user_id": smurf_user,
            "merchant_id": random.choice(df_merchants["merchant_id"].tolist()),
            "timestamp": tx_time,
            "payment_method": "UPI",
            "utr_number": generate_utr(),
            "amount_inr": amt_inr,
            "amount_usdt": round(amt_inr / USDT_INR_RATE, 2),
            "kyc_name_match": "Yes",
            "device_id": user_row["primary_device_id"],
            "ip_address": user_row["primary_ip"],
            "alert_status": "Confirmed_Fraud",
            "fraud_typology": "Velocity_Smurfing",
            "sar_filed": "Yes",
            "resolution_hours": round(random.uniform(6.0, 30.0), 1)
        })

# --- Scenario D: False Positive Noise (500 rows = 10%) ---
# Legitimate high-value VIP traders triggering automated rules
for _ in range(500):
    vip_user = random.choice(vip_users)
    user_row = df_users[df_users["user_id"] == vip_user].iloc[0]
    tx_time = START_DATE + timedelta(seconds=random.randint(0, 89 * 86400))
    amt_inr = round(random.uniform(80000, 350000), 2)
    transactions.append({
        "user_id": vip_user,
        "merchant_id": random.choice(df_merchants["merchant_id"].tolist()[:15]),
        "timestamp": tx_time,
        "payment_method": np.random.choice(["IMPS", "Bank_Transfer", "UPI"], p=[0.45, 0.35, 0.20]),
        "utr_number": generate_utr(),
        "amount_inr": amt_inr,
        "amount_usdt": round(amt_inr / USDT_INR_RATE, 2),
        "kyc_name_match": "Yes",
        "device_id": user_row["primary_device_id"],
        "ip_address": user_row["primary_ip"],
        "alert_status": "False_Positive",
        "fraud_typology": "None",
        "sar_filed": "No",
        "resolution_hours": round(random.uniform(1.0, 6.0), 1)
    })

# --- Scenario E: Normal Cleared Transactions (3,900 rows = 78%) ---
normal_count = TOTAL_TRANSACTIONS - len(transactions)
normal_users = df_users[~df_users["user_id"].isin(ring_users + smurf_users)]["user_id"].tolist()

for _ in range(normal_count):
    norm_user = random.choice(normal_users)
    user_row = df_users[df_users["user_id"] == norm_user].iloc[0]
    tx_time = START_DATE + timedelta(seconds=random.randint(0, 89 * 86400))
    amt_inr = round(random.uniform(2500, 65000), 2)
    transactions.append({
        "user_id": norm_user,
        "merchant_id": random.choice(df_merchants["merchant_id"].tolist()),
        "timestamp": tx_time,
        "payment_method": np.random.choice(["UPI", "IMPS", "Bank_Transfer"], p=[0.65, 0.25, 0.10]),
        "utr_number": generate_utr(),
        "amount_inr": amt_inr,
        "amount_usdt": round(amt_inr / USDT_INR_RATE, 2),
        "kyc_name_match": "Yes",
        "device_id": user_row["primary_device_id"],
        "ip_address": user_row["primary_ip"],
        "alert_status": "Cleared",
        "fraud_typology": "None",
        "sar_filed": "No",
        "resolution_hours": 0.0
    })

# ==========================================
# 4. FINALIZE & EXPORT CSV FILES
# ==========================================
df_tx = pd.DataFrame(transactions)
df_tx = df_tx.sort_values(by="timestamp").reset_index(drop=True)
df_tx.insert(0, "order_id", [f"ORD{10001 + i}" for i in range(len(df_tx))])
df_tx["timestamp"] = df_tx["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

# Update risk scores for known fraud ring users in Dim table
df_users.loc[df_users["user_id"].isin(ring_users + smurf_users), "risk_score"] = np.random.randint(75, 99, size=len(ring_users + smurf_users))

# Drop helper columns from user dimension before export
df_users_export = df_users[["user_id", "account_age_days", "kyc_tier", "city", "risk_score"]]

# Export to CSV
df_tx.to_csv("p2p_transactions.csv", index=False)
df_users_export.to_csv("user_kyc_profiles.csv", index=False)
df_merchants.to_csv("dim_merchants.csv", index=False)

print("Dataset generation complete!")
print(f"Total Transactions: {len(df_tx)}")
print("\nAlert Status Breakdown:")
print(df_tx["alert_status"].value_counts())
print("\nFraud Typology Breakdown:")
print(df_tx["fraud_typology"].value_counts())