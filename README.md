Which Maharashtra districts need support most?
District analysis of child nutrition, women's health and women's schooling in Maharashtra using NFHS-5 (2019–21), with NFHS-4 for comparison.
Data: IIPS district factsheets (rchiips.org/nfhs), compiled as CSV by pratapvardhan/NFHS-5. I spot-checked [districts you checked] against the official factsheets.
Method: Ranked 36 districts on six indicators (child stunting, child wasting, anaemia in women, women with 10+ years of schooling, institutional births, improved sanitation). The priority score is the average rank with equal weights.
Findings: Nandurbar, Dhule and Jalgaon scored highest on need. Across districts, women's schooling and child stunting have a moderate negative correlation (−0.53).
Limits: Equal weights are a simple choice; correlation is not causation; district estimates carry sampling error.
Run it: pip install pandas matplotlib, then python nfhs_maharashtra.py
