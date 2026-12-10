# Data Ethics Checklist

A checklist to run before, during and after an analysis. Data protection laws
(for example India's Digital Personal Data Protection Act, 2023, and the EU
GDPR) set rules on consent, purpose and minimisation. This checklist is
practice and good habit, not legal advice.

| # | Question | Why it matters | What I did in this project |
|---|---|---|---|
| 1 | **Purpose:** why do I need this data, and is that purpose clear and fair? | Data collected for one reason should not quietly be used for another. | Stated the purpose: review a loan approval process for privacy and fairness. |
| 2 | **Consent and rights:** did people agree to this use, and can they ask to see or delete their data? | People own their personal data. | Used synthetic data with fake people. For real data I would confirm consent first. |
| 3 | **Minimisation:** do I need every column? | Data I do not hold cannot leak. | Dropped name, email and phone. They add nothing to the analysis. |
| 4 | **Identifiers:** which columns identify a person directly, and which can do it in combination? | Age + gender + pincode can single out one person even with no name. | Classified columns as direct, quasi-identifier or sensitive (Step 1). |
| 5 | **Anonymise properly:** is removing names enough? | Usually not. Exact age and full pincode made 996 of 1000 people unique. | Replaced the ID with a salted hash, turned age into a band, shortened pincode to 3 digits. |
| 6 | **Measure the risk:** how many people share each combination of details? | You cannot fix what you did not measure (k-anonymity). | Required every group to have at least 5 people. Suppressed 24 records that did not. |
| 7 | **Know the limits:** is this really anonymous? | A hashed ID is pseudonymous: whoever holds the salt can re-link it. | Salt read from an environment variable, never saved in the repo. |
| 8 | **Fairness:** do outcomes differ between groups? | A model or process can harm a group even if nobody intends it. | Compared approval rates by gender and checked the four-fifths (0.80) rule. |
| 9 | **Look for explanations, not excuses:** can legitimate factors explain a gap? | A gap may come from income or credit score, or it may not. | Repeated the check inside income and credit-score bands. |
| 10 | **Small groups:** is the sample big enough to say anything? | Small groups give noisy percentages. | Reported group sizes next to every rate and called the result a signal, not proof. |
| 11 | **Security and access:** who can open the raw file? | Most leaks come from careless handling, not hackers. | Raw file is synthetic. For real data: restricted access, never on GitHub. |
| 12 | **Transparency:** can I explain what I did and what I removed? | Others should be able to check my work. | README and report list every step, the tests and the limits. |
| 13 | **Retention:** when will the data be deleted? | Keeping data forever raises the risk every year. | Noted: delete the raw file once the review is finished. |
| 14 | **Publishing:** could a chart or table expose a person? | Tiny groups in a chart can point at one person. | Charts show only groups of 5 or more people. |
