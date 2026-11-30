import matplotlib; matplotlib.rcParams["svg.fonttype"]="none"
"""Make two charts from ntpf.db (run load_data.py first). Needs: matplotlib. Output: chart1_*.png, chart2_*.png"""
import sqlite3
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
con = sqlite3.connect("ntpf.db")
BLUE, GREY = "#1F4E78", "#9AA5B1"

# Chart 1: national adult 12+ month share by month (SQL does the aggregation).
rows = con.execute("""SELECT snapshot_date, 100.0*SUM(m12_18+m18_plus)/SUM(total)
                      FROM op_hospital WHERE adult_child='Adult' GROUP BY 1 ORDER BY 1""").fetchall()
labels = [r[0][5:7] + "/" + r[0][2:4] for r in rows]; vals = [r[1] for r in rows]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(labels, vals, marker="o", color=BLUE, lw=2)
for x, y in zip(labels, vals): ax.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8)
ax.set_ylim(0, max(vals) * 1.3); ax.set_ylabel("% of adult outpatients waiting 12+ months")
ax.set_title("Adult outpatients waiting 12+ months, Ireland, 2026", loc="left", fontweight="bold")
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=.3)
fig.text(0.01, 0.01, "Source: NTPF Open Data, OP Waiting List by Hospital 2026. Month-end snapshots. Axis starts at 0.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("chart1_national_share.png", dpi=150); fig.savefig("chart1_national_share.svg"); plt.close(fig)

# Chart 2: top 10 hospitals by 12+ month share, latest snapshot, lists of 1,000+ adults.
rows = con.execute("""SELECT hospital, 100.0*(m12_18+m18_plus)/total, total FROM op_hospital
   WHERE adult_child='Adult' AND total>=1000 AND snapshot_date=(SELECT MAX(snapshot_date) FROM op_hospital)
   ORDER BY 2 DESC LIMIT 10""").fetchall()
latest = con.execute("SELECT MAX(snapshot_date) FROM op_hospital").fetchone()[0]
fig, ax = plt.subplots(figsize=(8, 5))
names = [r[0] for r in rows][::-1]; shares = [r[1] for r in rows][::-1]
ax.barh(names, shares, color=BLUE)
for i, (s, r) in enumerate(zip(shares, rows[::-1])): ax.text(s + .5, i, f"{s:.0f}%  (n={r[2]:,})", va="center", fontsize=8)
ax.set_xlim(0, max(shares) * 1.25); ax.set_xlabel("% of adult outpatients waiting 12+ months")
fig.suptitle(f"Hospitals with the highest 12+ month share, adults, {latest}", x=0.01, ha="left", fontweight="bold", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Source: NTPF Open Data. Hospitals with 1,000+ adults waiting only. n = adults waiting. Counts are lists, not activity.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig("chart2_top_hospitals.png", dpi=150); fig.savefig("chart2_top_hospitals.svg"); plt.close(fig)
print("charts written")
