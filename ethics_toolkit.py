"""Small, tested helpers for privacy and fairness checks."""
import hashlib
import os
import pandas as pd

AGE_BANDS = [(18, 24), (25, 34), (35, 44), (45, 54), (55, 64)]


def pseudonymise(value, salt: str) -> str:
    """Replace an ID with a salted hash. Pseudonymised is NOT anonymous: whoever has the salt can re-link it."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return hashlib.sha256((salt + str(value)).encode()).hexdigest()[:12]


def age_band(age) -> str:
    """Generalise exact age into a band. Unknown or out-of-range ages are kept visible, not guessed."""
    if age is None or pd.isna(age):
        return "Unknown"
    age = int(age)
    if age < 18:
        return "Under 18"
    for lo, hi in AGE_BANDS:
        if lo <= age <= hi:
            return f"{lo}-{hi}"
    return "65+"


def pin_prefix(pin, n: int = 3) -> str:
    """Keep only the first n digits of a pincode (a wider area)."""
    s = "" if pin is None or (isinstance(pin, float) and pd.isna(pin)) else str(pin).strip()
    return s[:n] if len(s) >= n and s.isdigit() else "Unknown"


def k_anonymity(df: pd.DataFrame, quasi_identifiers: list) -> pd.Series:
    """Size of each record's group: how many rows share the same quasi-identifier values.
    A record with group size 1 is unique and easy to re-identify."""
    if df.empty:
        return pd.Series(dtype=int)
    return df.groupby(quasi_identifiers, dropna=False)[quasi_identifiers[0]].transform("size")


def disparate_impact(df: pd.DataFrame, group_col: str, outcome_col: str, reference: str) -> pd.DataFrame:
    """Approval rate per group and its ratio to the reference group.
    The 'four-fifths rule' treats a ratio below 0.80 as a signal to investigate. It is a screen, not proof."""
    rates = df.groupby(group_col)[outcome_col].agg(rate="mean", n="size")
    rates["ratio_vs_reference"] = rates["rate"] / rates.loc[reference, "rate"]
    return rates


def get_salt() -> str:
    """Read the salt from an environment variable. Never commit a real salt to GitHub."""
    return os.environ.get("ANON_SALT", "demo-salt-change-me")
