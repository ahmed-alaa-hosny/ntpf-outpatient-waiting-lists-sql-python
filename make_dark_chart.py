"""Dark-theme charts for this project. Run after load_data.py: python make_dark_chart.py (needs theme.py)."""
import sqlite3, theme as T
con=sqlite3.connect("ntpf.db")
rows=con.execute("""SELECT snapshot_date, 100.0*SUM(m12_18+m18_plus)/SUM(total) FROM op_hospital WHERE adult_child='Adult' GROUP BY 1 ORDER BY 1""").fetchall()
import datetime as dt
lab=[dt.date.fromisoformat(r[0]).strftime("%b") for r in rows]; v=[r[1] for r in rows]
f=T.fig(); T.header(f,"Project 2  |  NTPF outpatient lists 2026","Adults waiting 12+ months, national share")
ax=f.add_axes([.07,.14,.62,.62]); ax.plot(range(len(v)),v,color=T.ACC,lw=4,marker="o",ms=8)
ax.text(0,v[0]-1.1,f"{v[0]:.1f}%",color=T.ACC,fontsize=17,fontweight="bold",ha="center"); ax.text(len(v)-1,v[-1]+.5,f"{v[-1]:.1f}%",color=T.HI,fontsize=17,fontweight="bold",ha="center")
ax.scatter(len(v)-1,v[-1],s=180,color=T.HI,zorder=3)
ax.set_xticks(range(len(v))); ax.set_xticklabels(lab); ax.set_ylim(14,20); ax.set_yticks([14,16,18,20]); ax.set_yticklabels(["14%","16%","18%","20%"]); ax.grid(axis="x",visible=False)
T.big(f,.74,.80,f"{v[-1]:.1f}%",f"in Oct 2026, up from {v[0]:.1f}% in Jan (axis starts at 14%)",T.HI,w=20)
T.footer(f,"Source: NTPF Open Data, OP waiting list by hospital 2026. Month-end snapshots.")
f.savefig("chart1_national_share.png",dpi=150); f.savefig("chart1_national_share.svg")
rows=con.execute("""SELECT hospital, 100.0*(m12_18+m18_plus)/total, total FROM op_hospital WHERE adult_child='Adult' AND total>=1000 AND snapshot_date=(SELECT MAX(snapshot_date) FROM op_hospital) ORDER BY 2 DESC LIMIT 8""").fetchall()[::-1]
latest=con.execute("SELECT MAX(snapshot_date) FROM op_hospital").fetchone()[0]
f=T.fig(); T.header(f,"Project 2  |  NTPF outpatient lists","Hospitals with the highest 12+ month share, adults")
ax=f.add_axes([.34,.14,.40,.62]); sh=[r[1] for r in rows]
ax.barh(range(len(rows)),sh,color=[T.HI if i==len(rows)-1 else T.ACC for i in range(len(rows))],height=.62)
for i,r in enumerate(rows): ax.text(r[1]+1,i,f"{r[1]:.0f}%",va="center",color=T.TXT,fontsize=15,fontweight="bold")
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0].replace(" Hospital","").replace("University","Univ.") for r in rows],fontsize=13); ax.set_xticks([]); ax.grid(False); ax.set_xlim(0,max(sh)*1.2)
top=rows[-1]; T.big(f,.78,.80,f"{top[1]:.0f}%",f"{top[0]}: share of its {top[2]:,} adults waiting 12+ months",T.HI,w=18)
T.footer(f,f"Source: NTPF Open Data, {latest}. Lists of 1,000+ adults only. Counts, not activity.")
f.savefig("chart2_top_hospitals.png",dpi=150); f.savefig("chart2_top_hospitals.svg")
