"""Daily market charts for the SH Notes Telegram channel.
Usage: python make_charts.py us|kr
Outputs charts/{mkt}_index.png, charts/{mkt}_heatmap.png, charts/{mkt}_meta.json
"""
import sys, os, json, datetime as dt, requests
import numpy as np, pandas as pd, yfinance as yf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
from matplotlib.collections import LineCollection
import squarify

for f in fm.findSystemFonts():
    if "NotoSansCJK" in f or "NotoSansKR" in f:
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
UP, DOWN, GRAY = "#e5484d", "#3b82f6", "#9ca3af"

MKT = sys.argv[1] if len(sys.argv) > 1 else "us"
if MKT == "us":
    TZ = "America/New_York"
    INDICES = [("^GSPC", "S&P500"), ("^IXIC", "나스닥"), ("^SOX", "필라델피아 반도체")]
    STOCKS = {t: t for t in ["AAPL","MSFT","NVDA","GOOGL","AMZN","META","AVGO","TSLA","BRK-B","JPM","LLY","V",
              "UNH","XOM","MA","COST","HD","PG","JNJ","WMT","NFLX","ORCL","BAC","ABBV","KO","CRM","AMD","CVX",
              "MRK","PEP","ADBE","TMO","CSCO","MCD","LIN","WFC","IBM","GE","INTC","MU","QCOM","CAT","TXN",
              "AMAT","GS","PLTR","UBER","DIS"]}
    HEAT_TITLE = "미국 시총 상위 종목 히트맵"
else:
    TZ = "Asia/Seoul"
    INDICES = [("^KS11", "코스피"), ("^KQ11", "코스닥")]
    STOCKS = {"005930.KS":"삼성전자","000660.KS":"SK하이닉스","373220.KS":"LG에너지솔루션","207940.KS":"삼성바이오",
      "005380.KS":"현대차","000270.KS":"기아","068270.KS":"셀트리온","105560.KS":"KB금융","055550.KS":"신한지주",
      "035420.KS":"NAVER","012450.KS":"한화에어로","329180.KS":"HD현대중공업","009540.KS":"HD한국조선",
      "267260.KS":"HD현대일렉","034020.KS":"두산에너빌","402340.KS":"SK스퀘어","028260.KS":"삼성물산",
      "006400.KS":"삼성SDI","051910.KS":"LG화학","005490.KS":"POSCO홀딩스","012330.KS":"현대모비스",
      "032830.KS":"삼성생명","035720.KS":"카카오","015760.KS":"한국전력","086790.KS":"하나금융",
      "138040.KS":"메리츠금융","009150.KS":"삼성전기","042700.KS":"한미반도체","010130.KS":"고려아연",
      "003550.KS":"LG","017670.KS":"SK텔레콤","033780.KS":"KT&G","096770.KS":"SK이노베이션",
      "000810.KS":"삼성화재","316140.KS":"우리금융","011200.KS":"HMM","352820.KS":"하이브","028050.KS":"삼성E&A",
      "196170.KQ":"알테오젠","247540.KQ":"에코프로비엠","086520.KQ":"에코프로","028300.KQ":"HLB",
      "058470.KQ":"리노공업","403870.KQ":"HPSP"}
    HEAT_TITLE = "국내 시총 상위 종목 히트맵"

def session(tk):
    intra = yf.Ticker(tk).history(period="5d", interval="5m")
    daily = yf.Ticker(tk).history(period="10d", interval="1d")
    intra.index = intra.index.tz_convert(TZ)
    last_day = intra.index[-1].date()
    today = intra[intra.index.date == last_day]["Close"].dropna()
    daily.index = daily.index.tz_convert(TZ)
    prev = daily[daily.index.date < last_day]["Close"].dropna().iloc[-1]
    last = daily[daily.index.date == last_day]["Close"].dropna()
    close = float(last.iloc[-1]) if len(last) else float(today.iloc[-1])
    return today, float(prev), close, last_day

def index_chart():
    fig, axes = plt.subplots(1, len(INDICES), figsize=(5.2 * len(INDICES), 4.6))
    fig.subplots_adjust(wspace=0.35, left=0.03, right=0.95, top=0.78, bottom=0.12)
    meta = {}
    for ax, (tk, name) in zip(np.atleast_1d(axes), INDICES):
        s, prev, close, day = session(tk)
        meta[tk] = {"close": close, "prev": prev, "chg": (close / prev - 1) * 100, "date": str(day)}
        x = np.arange(len(s)); y = s.values
        ax.fill_between(x, y, prev, where=y >= prev, color=UP, alpha=0.12, interpolate=True, lw=0)
        ax.fill_between(x, y, prev, where=y < prev, color=DOWN, alpha=0.12, interpolate=True, lw=0)
        pts = np.array([x, y]).T.reshape(-1, 1, 2); segs = np.concatenate([pts[:-1], pts[1:]], axis=1)
        cols = [UP if (a + b) / 2 >= prev else DOWN for a, b in zip(y[:-1], y[1:])]
        ax.add_collection(LineCollection(segs, colors=cols, linewidths=1.8))
        ax.axhline(prev, color=GRAY, ls=":", lw=1)
        ax.set_xlim(0, max(len(s) - 1, 1))
        lo, hi = min(y.min(), prev), max(y.max(), prev); pad = (hi - lo) * 0.12 or 1
        ax.set_ylim(lo - pad, hi + pad)
        ax.yaxis.tick_right(); ax.tick_params(axis="y", labelsize=9, colors="#6b7280")
        for sp in ax.spines.values(): sp.set_visible(False)
        idx = s.index; ticks = [i for i in range(len(idx)) if idx[i].minute == 0 and idx[i].hour % 2 == 0]
        ax.set_xticks(ticks); ax.set_xticklabels([idx[i].strftime("%H:%M") for i in ticks], fontsize=9, color="#6b7280")
        chg = close - prev; pct = chg / prev * 100; col = UP if chg >= 0 else DOWN; arr = "▲" if chg >= 0 else "▼"
        ax.text(0, 1.25, name, transform=ax.transAxes, fontsize=13, fontweight="bold", color="#111827")
        ax.text(0, 1.08, f"{close:,.2f}", transform=ax.transAxes, fontsize=19, fontweight="bold", color="#111827")
        ax.text(0.98, 1.10, f"{arr} {abs(chg):,.2f} ({pct:+.2f}%)", transform=ax.transAxes, fontsize=12, color=col, ha="right")
        ax.text(0.01, prev, f"전일 {prev:,.2f}", transform=ax.get_yaxis_transform(), fontsize=8.5, color="#6b7280",
                va="bottom", ha="left")
    tzlabel = "뉴욕 시간" if MKT == "us" else "한국 시간"
    fig.text(0.03, 0.02, f"{day} 장중 5분봉 · 점선 = 전일 종가 · {tzlabel}", fontsize=9, color="#6b7280")
    fig.savefig(f"charts/{MKT}_index.png", dpi=150, facecolor="white"); plt.close(fig)
    return meta

def heatmap():
    tks = list(STOCKS)
    px = yf.download(tks, period="10d", interval="1d", auto_adjust=False, progress=False, group_by="ticker")
    rows = []
    for t in tks:
        try:
            c = px[t]["Close"].dropna()
            chg = (c.iloc[-1] / c.iloc[-2] - 1) * 100
            cap = yf.Ticker(t).fast_info["market_cap"]
            if cap and np.isfinite(chg): rows.append((STOCKS[t], float(cap), float(chg), str(c.index[-1].date())))
        except Exception as e:
            print("skip", t, e)
    df = pd.DataFrame(rows, columns=["name", "cap", "chg", "date"]).sort_values("cap", ascending=False)
    norm = lambda v: max(-1, min(1, v / 3))
    def color(v):
        n = norm(v); base = np.array([0.42, 0.45, 0.50])
        tgt = np.array([0.90, 0.28, 0.30]) if n > 0 else np.array([0.23, 0.51, 0.96])
        return tuple(base + (tgt - base) * abs(n))
    fig, ax = plt.subplots(figsize=(15, 8.4)); fig.subplots_adjust(0.01, 0.01, 0.99, 0.93)
    sizes = squarify.normalize_sizes(df["cap"].values, 1500, 840)
    rects = squarify.squarify(sizes, 0, 0, 1500, 840)
    for r, (_, row) in zip(rects, df.iterrows()):
        ax.add_patch(plt.Rectangle((r["x"], r["y"]), r["dx"], r["dy"], facecolor=color(row["chg"]), edgecolor="white", lw=2))
        area = r["dx"] * r["dy"]
        fs = min(22, (area ** 0.5) / 7, r["dx"] * 0.62 / max(len(row["name"]), 4), r["dy"] * 0.28)
        if fs >= 6.5:
            ax.text(r["x"] + r["dx"] / 2, r["y"] + r["dy"] / 2, f"{row['name']}\n{row['chg']:+.2f}%",
                    ha="center", va="center", color="white", fontsize=fs, fontweight="bold")
    ax.set_xlim(0, 1500); ax.set_ylim(840, 0); ax.axis("off")
    d = df["date"].mode()[0] if len(df) else ""
    fig.suptitle(f"{HEAT_TITLE} ({d} · 크기 = 시가총액 · 색 = 전일 대비 등락률)", fontsize=14, fontweight="bold")
    fig.savefig(f"charts/{MKT}_heatmap.png", dpi=110, facecolor="white"); plt.close(fig)
    return d, len(df)

def ecos_series(stat, item, n=5):
    key = os.environ.get("ECOS_KEY", "").strip()
    if not key:
        return None
    end = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()
    start = end - dt.timedelta(days=14)
    u = (f"https://ecos.bok.or.kr/api/StatisticSearch/{key}/json/kr/1/30/{stat}/D/"
         f"{start:%Y%m%d}/{end:%Y%m%d}/{item}")
    try:
        rows = requests.get(u, timeout=20).json()["StatisticSearch"]["row"]
        return [(r["TIME"], float(r["DATA_VALUE"])) for r in rows][-n:]
    except Exception as e:
        print("ECOS fail", stat, item, e)
        return None

def ecos_block():
    out = {}
    for name, stat, item, unit in [("usdkrw", "731Y003", "0000003", "원"), ("ktb3y", "817Y002", "010200000", "%")]:
        s = ecos_series(stat, item)
        if s and len(s) >= 2:
            (d0, v0), (d1, v1) = s[-2], s[-1]
            out[name] = {"date": d1, "value": v1, "prev_date": d0, "prev": v0, "chg": round(v1 - v0, 3), "unit": unit}
    return out

meta = index_chart()
if MKT == "kr":
    meta["ecos"] = ecos_block()
hd, hn = heatmap()
meta["heatmap_date"] = hd; meta["heatmap_n"] = hn
meta["generated_utc"] = dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
json.dump(meta, open(f"charts/{MKT}_meta.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(meta, ensure_ascii=False))
