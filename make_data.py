"""Creates a synthetic loan-applicant dataset with FAKE personal details.
Fixed seed = repeatable. Nobody in this file is real."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N = 1000
first = ["Asha", "Ravi", "Meena", "John", "Priya", "Kumar", "Sana", "Arjun", "Divya", "Imran", "Neha", "Vikram"]
last = ["Rao", "Nair", "Iyer", "Khan", "Das", "Mehta", "Reddy", "Singh", "Pillai", "Shah"]
cities = {"Chennai": "600", "Bengaluru": "560", "Mumbai": "400", "Delhi": "110", "Pune": "411"}

gender = rng.choice(["F", "M"], N, p=[0.45, 0.55])
age = np.clip(rng.normal(36, 10, N).round(), 18, 70).astype(int)
city = rng.choice(list(cities), N, p=[.25, .25, .2, .2, .1])
income = np.clip(rng.lognormal(10.6, 0.45, N) * np.where(gender == "F", 0.92, 1.0), 12000, None).round(-2)
credit = np.clip(rng.normal(690, 70, N), 300, 900).round().astype(int)

# Approval depends on credit score and income (legitimate), plus a planted gender penalty (the bias to detect)
z = -1.0 + 0.018 * (credit - 690) + 0.9 * (np.log(income) - 10.6) - 0.7 * (gender == "F")
approved = rng.random(N) < 1 / (1 + np.exp(-z))

df = pd.DataFrame({
    "customer_id": [f"CUST{i+1:05d}" for i in range(N)],
    "name": [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(N)],
})
df["email"] = [f"{n.lower().replace(' ', '.')}{i}@example.com" for i, n in enumerate(df["name"])]
df["phone"] = [f"+91 00000 {rng.integers(10000, 99999)}" for _ in range(N)]   # invalid on purpose
df["gender"], df["age"], df["city"] = gender, age, city
df["pincode"] = [cities[c] + f"{rng.integers(0, 1000):03d}" for c in city]
df["monthly_income"], df["credit_score"], df["loan_approved"] = income.astype(int), credit, approved.astype(int)
df.to_csv("data/customers_raw.csv", index=False)
print(f"{N} synthetic rows written to data/customers_raw.csv")
