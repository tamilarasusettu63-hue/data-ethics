"""Data ethics review: find personal data, reduce re-identification risk, check for unfair outcomes."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ethics_toolkit import age_band, disparate_impact, get_salt, k_anonymity, pin_prefix, pseudonymise

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 12, "axes.titleweight": "bold"})
BLUE, ORANGE, RED, GREY = "#2563eb", "#f59e0b", "#dc2626", "#94a3b8"
K_TARGET = 5
raw = pd.read_csv("data/customers_raw.csv")
log = {}

print("STEP 1. CLASSIFY COLUMNS")
direct = ["customer_id", "name", "email", "phone"]
quasi = ["gender", "age", "city", "pincode"]
sensitive = ["monthly_income", "credit_score", "loan_approved"]
print(f"  Direct identifiers (remove or replace): {direct}")
print(f"  Quasi-identifiers (can identify when combined): {quasi}")
print(f"  Sensitive attributes (protect and handle with care): {sensitive}\n")

print("STEP 2. RE-IDENTIFICATION RISK BEFORE")
k_before = k_anonymity(raw, ["gender", "age", "pincode"])
log["unique_before"] = int((k_before == 1).sum()); log["below_k_before"] = int((k_before < K_TARGET).sum())
print(f"  Records that are unique on gender + exact age + full pincode: {log['unique_before']} of {len(raw)}")
print(f"  Records in a group smaller than {K_TARGET}: {log['below_k_before']} ({log['below_k_before']/len(raw):.0%})\n")

print("STEP 3. REDUCE THE RISK (minimise, pseudonymise, generalise)")
salt = get_salt()
anon = pd.DataFrame({
    "person_key": raw["customer_id"].map(lambda v: pseudonymise(v, salt)),   # name, email, phone dropped entirely
    "gender": raw["gender"],
    "age_band": raw["age"].map(age_band),
    "area": raw["pincode"].map(pin_prefix),
    "monthly_income": raw["monthly_income"],
    "credit_score": raw["credit_score"],
    "loan_approved": raw["loan_approved"],
})
k_after = k_anonymity(anon, ["gender", "age_band", "area"])
log["min_k_after"] = int(k_after.min()); log["below_k_after"] = int((k_after < K_TARGET).sum())
print(f"  Dropped: name, email, phone. customer_id replaced by a salted hash. Age -> band. Pincode -> first 3 digits.")
print(f"  Smallest group size now: {log['min_k_after']}   Records in groups smaller than {K_TARGET}: {log['below_k_after']}")
suppressed = anon[k_after < K_TARGET]
anon = anon[k_after >= K_TARGET].copy()
log["suppressed"] = len(suppressed)
print(f"  Suppressed {len(suppressed)} records still in groups smaller than {K_TARGET}. Rows kept: {len(anon)} of {len(raw)}\n")
anon.to_csv("data/anonymised_customers.csv", index=False)

print("STEP 4. FAIRNESS CHECK ON THE LOAN OUTCOME")
di = disparate_impact(anon, "gender", "loan_approved", reference="M")
print(di.round(3).to_string())
ratio = di.loc["F", "ratio_vs_reference"]; log["di_ratio"] = ratio; log["rate_F"] = di.loc["F", "rate"]; log["rate_M"] = di.loc["M", "rate"]
print(f"  Women/men approval ratio = {ratio:.2f}  ->  {'below 0.80: investigate' if ratio < 0.8 else 'above 0.80'}")

anon["income_band"] = pd.qcut(anon["monthly_income"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
anon["credit_band"] = pd.qcut(anon["credit_score"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
within = anon.groupby(["income_band", "gender"], observed=True)["loan_approved"].mean().unstack()
within["ratio_F_vs_M"] = within["F"] / within["M"]
print("\n  Same check inside income bands (does income explain the gap?):")
print(within.round(2).to_string())
log["within_min"], log["within_max"] = within["ratio_F_vs_M"].min(), within["ratio_F_vs_M"].max()
log["within_below"] = int((within["ratio_F_vs_M"] < 0.8).sum())
print(f"  Ratio inside bands ranges {log['within_min']:.2f} to {log['within_max']:.2f}")
log["within_F_lower_everywhere"] = int((within["F"] < within["M"]).all())

within_c = anon.groupby(["credit_band", "gender"], observed=True)["loan_approved"].mean().unstack()
within_c["ratio_F_vs_M"] = within_c["F"] / within_c["M"]
print("\n  Same check inside credit-score bands:")
print(within_c.round(2).to_string())
log["credit_min"], log["credit_max"] = within_c["ratio_F_vs_M"].min(), within_c["ratio_F_vs_M"].max()
log["credit_F_lower_everywhere"] = int((within_c["F"] < within_c["M"]).all())
print(f"  Ratio inside credit bands ranges {log['credit_min']:.2f} to {log['credit_max']:.2f}\n")

# charts
fig, ax = plt.subplots(figsize=(7, 4.5))
vals = [log["below_k_before"] / len(raw) * 100, log["below_k_after"] / len(raw) * 100,
        0]
bars = ax.bar(["Raw data", f"After generalising", f"After suppression"], vals, color=[RED, ORANGE, BLUE])
ax.bar_label(bars, fmt="%.1f%%", padding=3)
ax.set_ylabel(f"% of records in a group smaller than {K_TARGET}"); ax.set_title("Re-identification risk before and after")
fig.tight_layout(); fig.savefig("charts/1_reidentification_risk.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
r = di["rate"] * 100
bars = ax.bar(["Men", "Women"], [r["M"], r["F"]], color=[GREY, RED])
ax.bar_label(bars, fmt="%.0f%%", padding=3)
ax.axhline(r["M"] * 0.8, color="black", ls="--", lw=1.5); ax.text(1.45, r["M"] * 0.8 + 0.5, "80% of men's rate", ha="right", fontsize=10)
ax.set_ylabel("Loans approved (%)"); ax.set_title(f"Women are approved at {ratio:.2f} of men's rate")
fig.tight_layout(); fig.savefig("charts/2_approval_by_gender.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
x = np.arange(len(within)); w = 0.38
ax.bar(x - w/2, within["M"] * 100, w, label="Men", color=GREY); ax.bar(x + w/2, within["F"] * 100, w, label="Women", color=RED)
ax.set_xticks(x); ax.set_xticklabels(within.index); ax.set_ylabel("Loans approved (%)"); ax.set_xlabel("Income band")
ax.set_title("Women are approved less often in every income band"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("charts/3_approval_within_income.png", dpi=130); plt.close(fig)

import json; json.dump({k: (float(v) if not isinstance(v, int) else v) for k, v in log.items()}, open("reports/results.json", "w"), indent=2)
print("Saved: data/anonymised_customers.csv, charts/, reports/results.json")
