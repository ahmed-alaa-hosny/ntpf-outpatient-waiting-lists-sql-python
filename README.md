# NTPF outpatient waiting lists, 2026: SQL and Python exercise

Independent portfolio exercise using public data. Not employer work.

**Data:** National Treatment Purchase Fund (NTPF) Open Data, "OP Waiting List by Hospital 2026" and "by Speciality 2026", 10 month-end snapshots (29 Jan to 29 Oct 2026). https://www.ntpf.ie/waiting-list-data/open-data/
The data counts people on outpatient lists at each month-end. NTPF does not publish numbers treated or removed, so it cannot explain why a share changes. Lists under 20 people are grouped by NTPF as "Small Volume" and are kept as published.

## Files
- `load_data.py`: loads the two CSVs into SQLite (`ntpf.db`). `--download` refetches them.
- `queries.sql`: commented SQL. Q1 month-over-month change (LAG window function), Q2 hospital vs specialty reconciliation, Q3 duplicate, band-sum and Small Volume checks, Q4 top hospitals by 12+ month share (RANK).
- `analyze.py`: two charts with matplotlib.
- `OP_by_*.csv`: the source CSVs as downloaded from NTPF.
- `chart1_national_share.svg`, `chart2_top_hospitals.svg`: the charts below.

## Run
`python load_data.py && sqlite3 ntpf.db < queries.sql && python analyze.py` (Python 3, matplotlib).

## What the data shows (adults, public hospitals)
- Share waiting 12+ months: 16.7% (29 Jan) to 18.4% (29 Oct). Total waiting: 560,219 to 627,285.
- Hospital and specialty files agree within 4 people per month.
- Highest 12+ month share among hospitals with 1,000+ adults waiting (29 Oct): St. Columcille's 67.3%, Nenagh 39.8%, Ennis 39.2%. St. Columcille's has been 65 to 68% in every snapshot, so it is a persistent pattern in this file, not a one-month change. The data does not say why.

## Data-quality notes
- The January 2026 specialty snapshot has 28 adult/child specialty names repeated (two rows each, e.g. two Breast Surgery rows). Not used for any statement above except the January total, which still reconciles to the hospital file (0 difference); the cause is not stated in the file.
- One child row (Tipperary University Hospital, 28 May) has bands that differ from its total by 2. No adult row differs by more than 1.
- Shares on small lists swing widely, so Q4 and chart 2 only include hospitals with 1,000+ adults waiting.

## Charts
![National share waiting 12+ months](chart1_national_share.svg)

![Top hospitals by 12+ month share](chart2_top_hospitals.svg)

Charts are drawn by `make_dark_chart.py` with the shared dark theme in `theme.py`.
