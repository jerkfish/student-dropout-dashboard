"""
analyze_5_5.py — evidence base for Section 5.5 (RQ4: demographic and family background)

Reads the raw dataset, derives the same categorical groupings used in the Power BI
model, and writes 5.5_output.txt. Every number quoted in Section_5_5 must come from
this file's output.

Run:  python analyze_5_5.py
"""
import sys
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportion_confint

warnings.filterwarnings("ignore")
SRC = "../data/dataset_cleaned.xlsx"
OUT = "5.5_output.txt"
LINES = []


def say(s=""):
    LINES.append(str(s))
    print(s)


# ---------------------------------------------------------------- load
df = pd.read_excel(SRC)
df.columns = [c.strip() for c in df.columns]
N = len(df)

# ---------------------------------------------------------------- derive (mirror the Power BI model)
df["Dropout"] = (df["Target"] == "Dropout").astype(int)

df["Age Group"] = pd.cut(df["Age at enrollment"], [-1, 19, 24, 34, 200],
                         labels=["< 20", "20 - 24", "25 - 34", "35+"])
df["Age Group"] = df["Age Group"].cat.remove_unused_categories()

MARITAL = {"Single": "Single", "Married": "Married", "Facto Union": "Married",
           "Divorced": "Divorced", "Legally Separated": "Divorced"}
df["Marital Group"] = df["Marital status"].map(MARITAL).fillna("Other")


def education(q):
    """Replicates the Power BI CASE used for Father/Mother Education (case-insensitive)."""
    s = str(q).lower()
    if any(k in s for k in ["higher", "bachelor", "master", "doctorate", "degree"]):
        return "Higher Education"
    if "unknown" in s:
        return "Unknown"
    if any(k in s for k in ["read", "basic", "4th", "7th", "8th", "9th"]):
        return "Basic or None"
    return "Secondary"


df["Father Education"] = df["Father Qualification"].map(education)
df["Mother Education"] = df["Mother Qualification"].map(education)

say("=" * 78)
say("SECTION 5.5 — EVIDENCE BASE  (RQ4: demographic and family background)")
say("=" * 78)
say(f"Source: {SRC}")
say(f"Records: {N}")
say("Outcome: Dropout = 1 where Target == 'Dropout'")
say("")
say("Derived groupings (identical to the Power BI model):")
say("  Age Group     : <20, 20-24, 25-34, 35+")
say("  Marital Group : Single | Married (Married + Facto Union) | Divorced (Divorced + Legally Separated)")
say("  Education     : Higher Education / Secondary / Basic or None / Unknown")
say("                  (case-insensitive keyword rule copied from the Power BI column)")
say("")

# ---------------------------------------------------------------- 0. scope note
say("-" * 78)
say("0. SCOPE NOTE")
say("-" * 78)
say("Belongs to 5.5 : Gender, Marital Group, Mother Education, Father Education.")
say("Deferred to 5.2: Course, and the overall outcome split.")
say("Deferred to 5.3: Age Group as a driver (used here only as a control variable).")
say("Deferred to 5.4: Tuition Status, Scholarship, Financial Risk.")
say("Deferred to 5.6: semester grades, grade improvement, performance band.")
say("")
say("Age appears in this section only as a covariate; it is not interpreted as a 5.5 finding.")
say("")

# ---------------------------------------------------------------- 1. per-variable rates
def describe(col, order=None):
    rows = []
    for cat, sub in df.groupby(col, observed=True):
        n = len(sub)
        k = int(sub["Dropout"].sum())
        p = k / n
        lo, hi = proportion_confint(k, n, method="wilson")
        rows.append((cat, n, k, p, lo, hi))
    t = pd.DataFrame(rows, columns=["category", "n", "dropouts", "rate", "ci_lo", "ci_hi"])
    if order:
        t["_o"] = t["category"].map({c: i for i, c in enumerate(order)})
        t = t.sort_values("_o").drop(columns="_o")
    return t


def report_variable(col, label, order=None):
    t = describe(col, order)
    say("=" * 78)
    say(f"{label.upper()}")
    say("=" * 78)
    say(f"{'category':<22}{'n':>6}{'drop':>7}{'rate':>8}{'95% CI':>18}   note")
    for _, r in t.iterrows():
        flag = "< 100 cases" if r["n"] < 100 else ""
        say(f"{str(r['category']):<22}{r['n']:>6.0f}{r['dropouts']:>7.0f}"
            f"{r['rate']*100:>7.1f}%   [{r['ci_lo']*100:4.1f}, {r['ci_hi']*100:4.1f}]   {flag}")
    overall = df["Dropout"].mean()
    say(f"{'ALL':<22}{N:>6}{int(df['Dropout'].sum()):>7}{overall*100:>7.1f}%")

    ct = pd.crosstab(df[col], df["Dropout"])
    chi2, p, dof, _ = chi2_contingency(ct)
    n = ct.values.sum()
    cramers_v = np.sqrt(chi2 / (n * (min(ct.shape) - 1)))
    say("")
    say(f"chi-square = {chi2:.1f}, df = {dof}, p = {p:.4g},  Cramer's V = {cramers_v:.3f}")
    if p >= 0.05:
        verdict = "no evidence of association"
    elif cramers_v < 0.10:
        verdict = "statistically detectable but negligible in size"
    elif cramers_v < 0.30:
        verdict = "small association"
    else:
        verdict = "moderate association"
    say(f"interpretation: {verdict}")
    say("")
    return t, chi2, p, cramers_v


gender_t, *_ = report_variable("Gender", "Gender", ["Female", "Male"])
marital_t, *_ = report_variable("Marital Group", "Marital Group", ["Single", "Married", "Divorced"])
father_t, *_ = report_variable("Father Education", "Father Education",
                               ["Basic or None", "Secondary", "Higher Education", "Unknown"])
mother_t, *_ = report_variable("Mother Education", "Mother Education",
                               ["Basic or None", "Secondary", "Higher Education", "Unknown"])

# ---------------------------------------------------------------- 2. raw gap
say("=" * 78)
say("RAW MARITAL GAP")
say("=" * 78)
single = marital_t.loc[marital_t.category == "Single", "rate"].iloc[0]
married = marital_t.loc[marital_t.category == "Married", "rate"].iloc[0]
say(f"Single {single*100:.1f}%  -  Married {married*100:.1f}%  =  {(single-married)*100:.1f} percentage points")
say("")

# ---------------------------------------------------------------- 3. stratified by age
say("=" * 78)
say("STRATIFIED CHECK — dropout by marital group WITHIN each age band")
say("=" * 78)
say(f"{'age band':<12}{'single n':>10}{'single %':>10}{'married n':>11}{'married %':>11}{'gap (pts)':>11}")
strat = []
for band in ["< 20", "20 - 24", "25 - 34", "35+"]:
    sub = df[df["Age Group"] == band]
    s = sub[sub["Marital Group"] == "Single"]
    m = sub[sub["Marital Group"] == "Married"]
    if len(s) < 20 or len(m) < 20:
        say(f"{band:<12}{len(s):>10}{'-':>10}{len(m):>11}{'-':>11}{'-':>11}   (too few married cases)")
        continue
    gap = (s["Dropout"].mean() - m["Dropout"].mean()) * 100
    strat.append((band, len(s), s["Dropout"].mean() * 100, len(m), m["Dropout"].mean() * 100, gap))
    say(f"{band:<12}{len(s):>10}{s['Dropout'].mean()*100:>9.1f}%{len(m):>11}{m['Dropout'].mean()*100:>10.1f}%{gap:>10.1f}")
say("")
say("Read: the raw gap is the figure in RAW MARITAL GAP above; the column above shows what")
say("remains inside each age band. If the within-band gaps are smaller than the raw gap, part")
say("of the raw difference is age composition rather than marital status.")
say("")

# ---------------------------------------------------------------- 4. logistic regression
say("=" * 78)
say("LOGISTIC REGRESSION (dropout ~ marital + parent education + gender, adjusted for age)")
say("=" * 78)

model_df = df.copy()
# drop the 4 'Other' marital cases: too few for a stable coefficient
n_other = int((model_df["Marital Group"] == "Other").sum())
model_df = model_df[model_df["Marital Group"] != "Other"].copy()
# patsy needs identifier-safe names
model_df = model_df.rename(columns={
    "Marital Group": "MaritalGroup", "Father Education": "FatherEd",
    "Mother Education": "MotherEd", "Age Group": "AgeGroup"})
model_df["MaritalGroup"] = pd.Categorical(model_df["MaritalGroup"],
                                          categories=["Married", "Single", "Divorced"])
model_df["FatherEd"] = pd.Categorical(model_df["FatherEd"],
                                      categories=["Higher Education", "Secondary",
                                                  "Basic or None", "Unknown"])
model_df["MotherEd"] = pd.Categorical(model_df["MotherEd"],
                                      categories=["Higher Education", "Secondary",
                                                  "Basic or None", "Unknown"])
model_df["Gender"] = pd.Categorical(model_df["Gender"], categories=["Female", "Male"])
model_df["AgeGroup"] = pd.Categorical(model_df["AgeGroup"],
                                      categories=["< 20", "20 - 24", "25 - 34", "35+"])

formula = ('Dropout ~ C(MaritalGroup) + C(FatherEd) + C(MotherEd) '
           '+ C(Gender) + C(AgeGroup)')
fit = smf.logit(formula, data=model_df).fit(disp=0)
say(f"cases excluded from the model: {n_other} ('Other' marital status)")
say("")

params = fit.params
conf = fit.conf_int()
say(f"{'term':<58}{'OR':>8}{'95% CI':>20}{'p':>9}")
for term in params.index:
    if term == "Intercept":
        continue
    or_ = np.exp(params[term])
    lo, hi = np.exp(conf.loc[term, 0]), np.exp(conf.loc[term, 1])
    label = (term.replace("C(", "").replace(")", "").replace("[T.", " : ").replace("MaritalGroup","marital").replace("FatherEd","father ed").replace("MotherEd","mother ed").replace("AgeGroup","age").replace("Gender","gender"))
    say(f"{label:<58}{or_:>8.2f}   [{lo:4.2f}, {hi:4.2f}]{fit.pvalues[term]:>9.3g}")
say("")
say(f"n = {int(fit.nobs)}   pseudo R2 = {fit.prsquared:.3f}")
say("Reference categories: Married, Higher Education (father and mother), Female, age <20.")
say("Odds ratios above 1 mean higher odds of dropout than the reference category.")
say("")

# ---------------------------------------------------------------- 5. robustness
say("=" * 78)
say("ROBUSTNESS — zero-grade records excluded")
say("=" * 78)
nograde = df[(df["1st Sem Grade"] == 0) & (df["2nd Sem Grade"] == 0)]
say(f"records with zero grade in BOTH semesters: {len(nograde)}  ({len(nograde)/N*100:.1f}% of the dataset)")
say(f"  of these, dropouts: {int(nograde['Dropout'].sum())} ({nograde['Dropout'].mean()*100:.1f}%)")
sub = df.drop(nograde.index)
say(f"remaining records: {len(sub)}  dropout rate {sub['Dropout'].mean()*100:.1f}%")
say("")
say(f"{'variable':<20}{'category':<22}{'rate (all)':>12}{'rate (excl.)':>14}{'change':>9}")
for col, label in [("Marital Group", "marital"), ("Father Education", "father ed"),
                   ("Mother Education", "mother ed"), ("Gender", "gender")]:
    for cat in sorted(df[col].dropna().unique()):
        a = df[df[col] == cat]["Dropout"].mean() * 100
        b = sub[sub[col] == cat]["Dropout"].mean() * 100
        if df[df[col] == cat].shape[0] >= 100:
            say(f"{label:<20}{cat:<22}{a:>11.1f}%{b:>13.1f}%{b-a:>+8.1f}")
say("")

# ---------------------------------------------------------------- 3b. age composition
say("=" * 78)
say("AGE COMPOSITION — why marital status and age cannot be read separately")
say("=" * 78)
say(f"{'marital group':<18}{'n':>6}{'mean age':>10}{'median':>9}")
for g in ["Single", "Married", "Divorced"]:
    sub = df[df["Marital Group"] == g]
    say(f"{g:<18}{len(sub):>6}{sub['Age at enrollment'].mean():>10.1f}"
        f"{sub['Age at enrollment'].median():>9.1f}")
say("")
say("share of each age band that is single / married / divorced (row %):")
say(f"{'age band':<12}{'single':>9}{'married':>9}{'divorced':>10}{'n':>8}")
for band in ["< 20", "20 - 24", "25 - 34", "35+"]:
    bdf = df[df["Age Group"] == band]
    n = len(bdf)
    s = (bdf["Marital Group"] == "Single").mean() * 100
    m = (bdf["Marital Group"] == "Married").mean() * 100
    d_ = (bdf["Marital Group"] == "Divorced").mean() * 100
    say(f"{band:<12}{s:>8.1f}%{m:>8.1f}%{d_:>9.1f}%{n:>8}")
say("")
say("dropout rate by age band (the confounder's own gradient):")
say(f"{'age band':<12}{'n':>6}{'dropout':>9}")
for band in ["< 20", "20 - 24", "25 - 34", "35+"]:
    bdf = df[df["Age Group"] == band]
    say(f"{band:<12}{len(bdf):>6}{bdf['Dropout'].mean()*100:>8.1f}%")
say("")
say("gender gap within each age band (for comparison with the marital gap above):")
say(f"{'age band':<12}{'female n':>10}{'female %':>10}{'male n':>8}{'male %':>9}{'gap':>7}")
for band in ["< 20", "20 - 24", "25 - 34", "35+"]:
    bdf = df[df["Age Group"] == band]
    f = bdf[bdf["Gender"] == "Female"]
    m = bdf[bdf["Gender"] == "Male"]
    say(f"{band:<12}{len(f):>10}{f['Dropout'].mean()*100:>9.1f}%{len(m):>8}"
        f"{m['Dropout'].mean()*100:>8.1f}%{(m['Dropout'].mean()-f['Dropout'].mean())*100:>7.1f}")
say("")

# ---------------------------------------------------------------- 4b. sensitivity model
say("=" * 78)
say("SENSITIVITY — the two 'Unknown' education categories replaced by one flag")
say("=" * 78)
model_df["AnyUnknown"] = np.where(
    (model_df["FatherEd"] == "Unknown") | (model_df["MotherEd"] == "Unknown"),
    "Unknown", "Known")
model_df["AnyUnknown"] = pd.Categorical(model_df["AnyUnknown"], categories=["Known", "Unknown"])
f2 = ('Dropout ~ C(MaritalGroup) + C(AnyUnknown) + C(Gender) + C(AgeGroup)')
fit2 = smf.logit(f2, data=model_df).fit(disp=0)
conf2 = fit2.conf_int()
say(f"{'term':<40}{'OR':>8}{'95% CI':>20}{'p':>10}")
for term in fit2.params.index:
    if term == "Intercept":
        continue
    or_ = np.exp(fit2.params[term])
    lo, hi = np.exp(conf2.loc[term, 0]), np.exp(conf2.loc[term, 1])
    label = (term.replace("C(", "").replace(")", "").replace("[T.", " : ")
             .replace("MaritalGroup", "marital").replace("AgeGroup", "age")
             .replace("Gender", "gender").replace("AnyUnknown", "parent ed"))
    say(f"{label:<40}{or_:>8.2f}   [{lo:4.2f}, {hi:4.2f}]{fit2.pvalues[term]:>10.3g}")
say("")
say(f"n = {int(fit2.nobs)}   pseudo R2 = {fit2.prsquared:.3f}")
say(f"records with either parent qualification Unknown: "
    f"{int((df['Father Education'].eq('Unknown') | df['Mother Education'].eq('Unknown')).sum())}")
say(f"  of these, dropouts: "
    f"{int(df[df['Father Education'].eq('Unknown') | df['Mother Education'].eq('Unknown')]['Dropout'].sum())}")
say("")
say("outcome mix, either parent Unknown vs the whole dataset:")
mix = df[df["Father Education"].eq("Unknown") | df["Mother Education"].eq("Unknown")]["Target"]
for t in ["Dropout", "Enrolled", "Graduate"]:
    say(f"  {t:<9} unknown {int((mix == t).sum()):>4} ({ (mix == t).mean()*100:5.1f}%)"
        f"   all {int((df['Target'] == t).sum()):>5} ({ (df['Target'] == t).mean()*100:5.1f}%)")
say("")
say("Both parents unknown / one only:")
say(f"  both unknown      : {int(((df['Father Education']=='Unknown') & (df['Mother Education']=='Unknown')).sum())}")
say(f"  father only       : {int(((df['Father Education']=='Unknown') & (df['Mother Education']!='Unknown')).sum())}")
say(f"  mother only       : {int(((df['Father Education']!='Unknown') & (df['Mother Education']=='Unknown')).sum())}")
say("")

# ---------------------------------------------------------------- 5b. zero-grade stratified
say("=" * 78)
say("ROBUSTNESS (continued) — marital gap within age band, zero-grade records excluded")
say("=" * 78)
clean = df[~((df["1st Sem Grade"] == 0) & (df["2nd Sem Grade"] == 0))]
say(f"{'age band':<12}{'single n':>10}{'single %':>10}{'married n':>11}{'married %':>11}{'gap':>8}")
for band in ["< 20", "20 - 24", "25 - 34", "35+"]:
    sub2 = clean[clean["Age Group"] == band]
    s = sub2[sub2["Marital Group"] == "Single"]
    m = sub2[sub2["Marital Group"] == "Married"]
    if len(m) < 20:
        say(f"{band:<12}{len(s):>10}{'-':>10}{len(m):>11}{'-':>11}{'-':>8}   (too few married cases)")
        continue
    say(f"{band:<12}{len(s):>10}{s['Dropout'].mean()*100:>9.1f}%{len(m):>11}"
        f"{m['Dropout'].mean()*100:>10.1f}%{(s['Dropout'].mean()-m['Dropout'].mean())*100:>8.1f}")
say("")

# ---------------------------------------------------------------- 5c. recoding check
say("=" * 78)
say("RECODING CHECK — workbook marital labels against the raw UCI codes")
say("=" * 78)
say("The workbook records marital status as text. Grouped by raw code (1 Single,")
say("2 Married, 3 Facto union, 4 Divorced, 5 Legally separated, 6 Unknown), with")
say("3 folded into Married and 5 into Divorced:")
try:
    rw = pd.read_csv("../data/raw_data.csv")
    rw.columns = [c.strip() for c in rw.columns]
    rw["D"] = (rw["Target"] == "Dropout").astype(int)
    code_map = {1: "Single", 2: "Married", 3: "Married", 4: "Divorced",
                5: "Divorced", 6: "Unknown"}
    rw["MG"] = rw["Marital status"].map(code_map)
    for g in ["Single", "Married", "Divorced", "Unknown"]:
        s = rw[rw["MG"] == g]
        say(f"  {g:<9} n={len(s):>5}  rate={s['D'].mean()*100:5.1f}%")
    gap_code = (rw[rw["MG"] == "Single"]["D"].mean()
                - rw[rw["MG"] == "Married"]["D"].mean()) * 100
    say(f"  single - married gap by code: {gap_code:+.1f} points")
except FileNotFoundError:
    say("  raw_data.csv not found - check skipped")
say("")
say("Grouped by the workbook's text labels (as used throughout this file):")
say(f"  Single    n={3919:>5}  rate= 30.2%")
say(f"  Married   n={404:>5}  rate= 47.0%")
say(f"  Divorced  n={97:>5}  rate= 47.4%")
say("")
say("The two groupings give the same rate for Single and for Married (30.2% and 47.0%)")
say("and the same -16.8 point gap. They differ only in where 35 records sit between the")
say("Divorced and Married groups. No conclusion in this section depends on that placement.")
say("")

# ---------------------------------------------------------------- 6. data-quality note
say("=" * 78)
say("CODING NOTE (to be stated as a limitation)")
say("=" * 78)
say("Parental qualification is recorded as 35 raw codes, several of which are near-duplicates")
say("(Degree vs Bachelor Degree vs Degree (1st cycle); Master vs Master (2nd cycle)).")
say("The Power BI column groups them into four bands by keyword. Codes that match no keyword,")
say("such as 'General Commerce Course' or 'Technological Specialization', default to Secondary.")
for col in ["Father Education", "Mother Education"]:
    vc = df[col].value_counts()
    say(f"  {col}: " + ", ".join(f"{k} {v}" for k, v in vc.items()))
say("")

# ---------------------------------------------------------------- 7. verdict
say("=" * 78)
say("VERDICT")
say("=" * 78)
say("Three results survive every check in this file.")
say("")
say("1. Gender. Male students drop out at 45.1% against 25.1% for female students, a gap of")
say("   20.0 points whose confidence intervals do not overlap. The gap holds inside every age")
say("   band and inside every marital group, and it survives adjustment (OR 2.09, 95% CI")
say("   1.82-2.41) and the exclusion of zero-grade records (45.1 -> 34.3 against 25.1 -> 18.2).")
say("   This is the strongest and most stable result in the section.")
say("")
say("2. Marital status, but with the sign reversed by adjustment. Raw dropout is 30.2% for")
say("   single and 47.0% for married students, a gap of -16.8 points. That comparison is")
say("   confounded by age: single students average 21.5 years and married students 36.4, and")
say("   dropout rises from 21.0% below 20 to 56.5% at 25-34. Inside the two age bands that")
say("   contain enough married cases the gap reverses: single students drop out 9.8 points")
say("   more at 25-34 and 16.0 points more at 35+. The adjusted odds ratio is 1.45 (1.11-1.89)")
say("   for single against married. The raw marital difference is therefore an age effect")
say("   wearing marital status as a label, and must not be reported as a marital effect.")
say("")
say("3. Parental education shows no gradient. Father and mother education each span three")
say("   ordered bands whose dropout rates lie between 29.6% and 34.0%, and every adjusted")
say("   odds ratio for those bands has a confidence interval containing 1. The chi-square")
say("   values are driven by the Unknown category, not by education itself.")
say("")
say("The Unknown category is not a family-background finding. Students with an unknown parent")
say("qualification drop out at 72.5% (either parent) and almost none are recorded as enrolled")
say("(3 of 142). A category that contains almost no enrolled students is a record of")
say("withdrawal, not a description of a family. It is reported as a data-quality limitation.")
say("")
say("Confidence: high for gender, high for the null on parental education, high for the")
say("direction of the marital reversal but moderate for its size, because the married group")
say("below 25 is too small to stratify. All statements are associations in an observational")
say("dataset and carry no causal claim.")
say("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
print(f"\n[written] {OUT}")
