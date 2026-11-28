"""
Maharashtra district health & gender analysis (NFHS-5 vs NFHS-4)
Run:  pip install pandas matplotlib   then   python nfhs_maharashtra.py
Data: district factsheets from IIPS (rchiips.org/nfhs), compiled into CSV by pratapvardhan/NFHS-5 on GitHub.
Always spot-check a few numbers against the official IIPS Maharashtra factsheet before you quote them.
"""
import re
import pandas as pd
import matplotlib.pyplot as plt

URL = "https://raw.githubusercontent.com/pratapvardhan/NFHS-5/master/district-level/NFHS-5-MH-Maharashtra.csv"
raw = pd.read_csv(URL)

# 1) Keep the indicators we need (matched by their number at the start of the name).
#    Indicator numbers: 9 sanitation, 15 women 10+ yrs schooling, 33 4+ ANC visits, 42 institutional births,
#    73 stunting, 74 wasting, 84 anaemia in women 15-49
KEEP = {
    9:  "Improved sanitation (%)",
    15: "Women with 10+ yrs schooling (%)",
    33: "Mothers with 4+ antenatal visits (%)",
    42: "Institutional births (%)",
    73: "Child stunting (%)",
    74: "Child wasting (%)",
    84: "Anaemia in women 15-49 (%)",
}
raw["num"] = raw["Indicator"].str.extract(r"^(\d+)\.").astype(int)
df = raw[raw["num"].isin(KEEP)].copy()
df = df.drop_duplicates(subset=["District", "num"])  # some indicator numbers repeat in the source

def to_num(x):
    # values like '(12.3)' or '*' appear when the sample is small; keep numbers, blank the rest
    x = re.sub(r"[()]", "", str(x))
    try:
        return float(x)
    except ValueError:
        return float("nan")

for c in ["NFHS-5", "NFHS-4"]:
    df[c] = df[c].map(to_num)
df["Indicator"] = df["num"].map(KEEP)

n5 = df.pivot(index="District", columns="Indicator", values="NFHS-5")
n4 = df.pivot(index="District", columns="Indicator", values="NFHS-4")
n5.to_csv("out/maharashtra_nfhs5_selected.csv")
print("Districts:", len(n5))
print(n5.describe().round(1))

# 2) Priority score = average rank across the 'bad' outcomes (higher rank = worse)
worse_if_high = ["Child stunting (%)", "Child wasting (%)", "Anaemia in women 15-49 (%)"]
worse_if_low = ["Women with 10+ yrs schooling (%)", "Institutional births (%)", "Improved sanitation (%)"]
ranks = pd.concat(
    [n5[c].rank(ascending=True) for c in worse_if_high] +
    [n5[c].rank(ascending=False) for c in worse_if_low], axis=1)
n5["Priority score"] = ranks.mean(axis=1)
top = n5.sort_values("Priority score", ascending=False).head(10)
print("\nTop 10 priority districts:\n", top[["Priority score"] + worse_if_high + worse_if_low].round(1))

# 3) Chart 1: women's schooling vs child stunting
plt.figure(figsize=(7, 5))
plt.scatter(n5["Women with 10+ yrs schooling (%)"], n5["Child stunting (%)"])
for d in top.index[:5]:
    plt.annotate(d, (n5.loc[d, "Women with 10+ yrs schooling (%)"], n5.loc[d, "Child stunting (%)"]), fontsize=8)
corr = n5["Women with 10+ yrs schooling (%)"].corr(n5["Child stunting (%)"])
plt.title(f"Maharashtra districts, NFHS-5 (correlation = {corr:.2f})")
plt.xlabel("Women with 10+ years of schooling (%)")
plt.ylabel("Children under 5 who are stunted (%)")
plt.tight_layout(); plt.savefig("out/chart1_schooling_vs_stunting.png", dpi=150)

# 4) Chart 2: top 10 priority districts
plt.figure(figsize=(7, 5))
top["Priority score"][::-1].plot(kind="barh")
plt.title("Top 10 priority districts (average rank across 6 indicators)")
plt.xlabel("Priority score (higher = greater need)")
plt.tight_layout(); plt.savefig("out/chart2_priority_districts.png", dpi=150)

# 5) Chart 3: change in stunting since NFHS-4 (negative = improved)
chg = (n5["Child stunting (%)"] - n4["Child stunting (%)"]).dropna().sort_values()
print("\nStunting change NFHS-4 -> NFHS-5 (pp), worst 5:\n", chg.tail(5).round(1))
plt.figure(figsize=(7, 7))
chg.plot(kind="barh")
plt.title("Change in child stunting, NFHS-4 to NFHS-5 (percentage points)")
plt.tight_layout(); plt.savefig("out/chart3_stunting_change.png", dpi=150)
print("\nSaved charts and table in the 'out' folder.")
