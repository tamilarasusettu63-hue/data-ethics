# Data Ethics: Privacy and Fairness Review

## What I did
I reviewed a sample loan applicant dataset for two ethical risks: privacy and
fairness. The data is synthetic, with fake names and contact details, so no
real person is involved. For privacy, I sorted the columns into direct
identifiers, quasi-identifiers and sensitive information. I measured how easy
it was to single out a person, then removed or generalised details until
everyone sat in a group of at least five people. For fairness, I compared loan
approval rates for women and men and checked whether income or credit score
could explain the gap. I wrote small tested functions for each step, a
reusable ethics checklist, and a short report with findings, recommendations
and limits.

## Files
- `ETHICS_CHECKLIST.md`   - a 14-point checklist, with what I did for each point
- `reports/ethics_report.md` - findings, recommendations and limits
- `ethics_toolkit.py`     - the functions (pseudonymise, age bands, k-anonymity, fairness check)
- `run_review.py`         - runs the whole review and draws the charts
- `tests.py`              - 28 tests, including unusual inputs
- `make_data.py`          - creates the synthetic dataset
- `data/`                 - `customers_raw.csv` (synthetic) and `anonymised_customers.csv`
- `charts/`, `screenshots/` - outputs

## How to run
    pip install pandas numpy matplotlib
    python make_data.py
    export ANON_SALT="choose-a-long-secret"   # optional, a demo value is used otherwise
    python run_review.py
    python tests.py

## What I found (synthetic data)
- Removing names was not enough: 996 of 1,000 people were unique on gender, exact age and full pincode.
- After generalising and suppressing, every group has at least 5 people. I had to remove 24 records, and 20 of them were aged 55-64.
- Women were approved 20.5% of the time and men 31.6% (ratio 0.65, below the 0.80 screening level). Women were approved less often in every income band and every credit-score band.

## What I learned
- Anonymising is more than deleting the name. A few ordinary details together,
  like age, gender and area, can point to one person.
- A hashed ID is pseudonymous, not anonymous. Anyone with the salt can link it
  back, so the salt must be kept secret and never pushed to GitHub.
- Privacy protection has a cost. Hiding the rarest people also removes them
  from the analysis, so there is a trade-off between privacy and being
  representative.
- A gap between groups is a signal, not proof. I checked whether income and
  credit score explained it before saying anything, and I still would not
  conclude anything about a real process without a deeper review.
- Testing the unusual cases mattered: missing ages, short pincodes, empty
  tables and missing IDs all needed handling so the code did not crash or
  quietly guess.
- Ethics is not one step at the end. The checklist works best at the start,
  before I collect or open any data.
