# Student Dropout & Academic Success: Power BI Dashboard

An interactive Power BI dashboard and a 49-page analytical report built for
**DSC651 Data Representation and Reporting Techniques** at Universiti Teknologi MARA
(UiTM Shah Alam), CDCS2306B Group 4.

The project turns 4,424 historical student records into a dashboard that helps a
reader move from the whole population down to a single course, age band or financial
group, and see which factors sit behind dropout and graduation.

![Home page](dashboard/screenshots/01-home.jpg)
![Analysis page](dashboard/screenshots/03-analysis.jpg)

## Dataset

- **Source:** [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success),
  UCI Machine Learning Repository
- **Coverage:** 4,424 students, 36 attributes, 3 outcome classes (Dropout, Enrolled,
  Graduate), from a Portuguese higher education institution, academic years 2008/09
  to 2018/19
- **License:** CC BY 4.0
- **Citation:** Realinho, V., Machado, J., Baptista, L., & Martins, M. V. (2022).
  Predicting student dropout and academic success. *Data*, 7(11), 146.
  https://doi.org/10.3390/data7110146

Two derived fields were added in the Power BI model: **Grade Improvement** (second
semester grade minus first semester grade) and **Financial Risk** (high risk when
tuition fees are not up to date and the student has no scholarship).

## Dashboard

Built in Power BI Desktop. Navigation pages: **Home, Overview, Analysis, EDA and
About Us**. Global slicers for Course, Gender, Scholarship, Attendance and Age
Group appear on the Analysis page.

| Page | What it holds |
|---|---|
| Home | Landing page and navigation to the four sections |
| Overview | Dataset background, four KPI cards (4,424 students, 32.1% dropout, 49.9% graduation, 17.9% enrolled), field guide |
| Analysis | Decomposition tree, key influencers, Sankey diagram, combo chart, ribbon chart, scatter plots, line chart and a combined views section |
| EDA | Distributions of age, gender, scholarship, financial risk, semester grades and grade improvement |
| About Us | Data provenance, project purpose, team |

Visual types include KPI cards, decomposition tree, key influencers, Sankey,
combo chart (bars and lines on one visual), ribbon chart, scatter plot,
line chart, histogram and a box-and-whisker plot. The dashboard leans on
**combined visuals** (two or more chart forms in one visual) so a reader gets the
count and the rate together instead of looking at two separate charts.

## Findings in brief

From 4,424 records:

- 1,421 students dropped out (32.1%), 2,209 graduated (49.9%), 794 remained
  enrolled (17.9%).
- **Gender:** male students drop out at 45.1% against 25.1% for female students, a
  20.0 point gap that holds in every age band and survives adjustment (odds ratio
  2.09, 95% CI 1.82 to 2.41).
- **Family background:** the raw marriage gap (47.0% married vs 30.2% single) does
  not survive age adjustment; 92.6% of married students are 25 or older. With age
  held constant, single students carry the higher risk (odds ratio 1.45).
- **Parental education:** no gradient across the three ordered bands (dropout 30.2%
  to 34.0%). The apparent effect comes from the "Unknown" category (72.3% to 73.8%
  dropout), which is a record of withdrawal rather than a family characteristic.
- **Financial risk:** the strongest Key Influencer in Power BI, with high financial
  risk making dropout about 3.03 times more likely than otherwise.

All figures are associations in an observational dataset; the report makes no
causal claims.

## Repository layout

```
dashboard/
  student.pbix              Power BI file (open with Power BI Desktop)
  student.pdf               static export of the dashboard, 5 pages
  screenshots/              page images used in this README
analysis/
  analyze_5_5.py            evidence script for Section 5.5 (pandas, statsmodels, SciPy)
  5.5_output.txt            output of the script, every number quoted in Section 5.5
data/
  dataset_cleaned.xlsx      cleaned and labelled dataset used by the Power BI model
  raw_data.csv              raw UCI dataset
report/
  DSC651_Group4_Report.pdf  full written report, 49 pages
```

Run the analysis from the `analysis` folder:

```bash
cd analysis
python analyze_5_5.py
```

Requires pandas, openpyxl, statsmodels and scipy.

## Team and contribution

This is academic coursework produced by **CDCS2306B Group 4** (ten members) for
DSC651. The dashboard, the written report and the analysis were a group effort.

This copy is maintained by one of the group members (GitHub:
[@jerkfish](https://github.com/jerkfish)), who contributed the analytical design
direction, including the use of combined visuals so patterns read faster, and the
Section 5.5 evidence analysis on demographic and family background (gender,
marital status and parental education, with chi-square tests, confidence intervals
and adjusted odds ratios).

The report uses photographs from Unsplash, credited on its final page. The dataset
is the property of its authors under CC BY 4.0; this repository is shared for
portfolio and learning purposes.
