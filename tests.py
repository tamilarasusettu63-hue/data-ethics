"""Tests with normal and unusual inputs. Run:  python tests.py"""
import numpy as np
import pandas as pd
from ethics_toolkit import age_band, disparate_impact, k_anonymity, pin_prefix, pseudonymise

results = []
def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS  " if condition else "FAIL  ") + name)

# age_band: edges and bad values
check("age 17 is Under 18", age_band(17) == "Under 18")
check("age 18 is 18-24", age_band(18) == "18-24")
check("age 24 is 18-24", age_band(24) == "18-24")
check("age 25 is 25-34", age_band(25) == "25-34")
check("age 64 is 55-64", age_band(64) == "55-64")
check("age 65 is 65+", age_band(65) == "65+")
check("age 99 is 65+", age_band(99) == "65+")
check("missing age is Unknown (not guessed)", age_band(None) == "Unknown" and age_band(np.nan) == "Unknown")
check("age given as text '40' still works", age_band("40") == "35-44")

# pin_prefix: short, missing, non-numeric
check("pincode 600123 -> 600", pin_prefix("600123") == "600")
check("pincode as number -> 600", pin_prefix(600123) == "600")
check("too short pincode -> Unknown", pin_prefix("12") == "Unknown")
check("missing pincode -> Unknown", pin_prefix(None) == "Unknown" and pin_prefix(np.nan) == "Unknown")
check("non-numeric pincode -> Unknown", pin_prefix("abc123") == "Unknown")

# pseudonymise
a, b = pseudonymise("CUST00001", "s1"), pseudonymise("CUST00001", "s1")
check("same ID + same salt gives the same key", a == b)
check("different salt gives a different key", a != pseudonymise("CUST00001", "s2"))
check("different ID gives a different key", a != pseudonymise("CUST00002", "s1"))
check("key does not contain the original ID", "CUST00001" not in a and len(a) == 12)
check("missing ID gives empty string, no crash", pseudonymise(None, "s1") == "" and pseudonymise(np.nan, "s1") == "")

# k_anonymity
t = pd.DataFrame({"g": ["F", "F", "F", "M", "M", "F"], "b": ["a", "a", "a", "a", "a", "b"]})
k = k_anonymity(t, ["g", "b"]).tolist()
check("group sizes counted correctly", k == [3, 3, 3, 2, 2, 1])
check("empty table does not crash", len(k_anonymity(pd.DataFrame({"g": [], "b": []}), ["g", "b"])) == 0)
tn = pd.DataFrame({"g": ["F", None, None], "b": ["a", "a", "a"]})
check("missing values are grouped, not dropped", k_anonymity(tn, ["g", "b"]).tolist() == [1, 2, 2])

# disparate_impact with known numbers
d = pd.DataFrame({"g": ["M"] * 10 + ["F"] * 10, "y": [1] * 5 + [0] * 5 + [1] * 2 + [0] * 8})
di = disparate_impact(d, "g", "y", "M")
check("approval rates 0.5 and 0.2 -> ratio 0.4", abs(di.loc["F", "ratio_vs_reference"] - 0.4) < 1e-9)

# end-to-end: the anonymised file
raw = pd.read_csv("data/customers_raw.csv"); out = pd.read_csv("data/anonymised_customers.csv")
check("name, email, phone are not in the output", not {"name", "email", "phone", "customer_id", "pincode", "age"} & set(out.columns))
check("no original customer ID appears in the output", not set(raw["customer_id"]) & set(out["person_key"]))
check("every group in the output has at least 5 records", k_anonymity(out, ["gender", "age_band", "area"]).min() >= 5)
check("output has no more rows than input", len(out) <= len(raw))
check("person_key values are unique", out["person_key"].is_unique)

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)} of {len(results)} tests passed")
raise SystemExit(1 if failed else 0)
