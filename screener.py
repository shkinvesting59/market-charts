"""Daily KR screener digest from trendscreeners.com.

- entered / exited: /kr-changes, 50-day avg volume >= 100k shares
- leaders: full screener data (/data/screener_data_kr.*.json):
  trend template 8/8, RS >= 80, ADR <= 8%, 50-day avg volume >= 100k, top 10 by RS
- industries: /kr-industry ranking, score >= 80, by score
"""
import json, re, requests
from bs4 import BeautifulSoup

BASE = "https://trendscreeners.com"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
MIN_VOL = 100      # thousand shares (= 10만주)
MIN_RS = 80
MAX_ADR = 8.0
TOP_N = 10
MIN_IND_SCORE = 80.0


def txt(el):
    return el.get_text(" ", strip=True) if el else ""


def get(path):
    r = requests.get(BASE + path, headers=H, timeout=30)
    r.raise_for_status()
    return r.text


def ymd(s):
    m = re.search(r"\d{4}-\d{2}-\d{2}", s or "")
    return m.group(0) if m else None


def change_rows(sec):
    out = []
    for li in sec.select("li.change-row"):
        out.append({
            "code": li.get("data-symbol"),
            "name": txt(li.select_one(".ch-main-name")),
            "industry": txt(li.select_one(".change-ind")),
            "close": txt(li.select_one(".cf-close")),
            "chg": txt(li.select_one(".chg")),
            "avg_vol_k": int(li.get("data-volume") or 0),
            "rs": txt(li.select_one(".rsv")),
            "rs_diff": txt(li.select_one(".rs-diff")),
            "trend": txt(li.select_one(".change-pill")) or txt(li.select_one(".change-transition")),
        })
    return out


def changes(res):
    soup = BeautifulSoup(get("/kr-changes"), "html.parser")
    d = txt(soup.select_one(".changes-date strong"))
    res["date_text"], res["date"] = d, ymd(d)
    for key in ["entered", "exited"]:
        sec = soup.find(id=key)
        allr = change_rows(sec) if sec else []
        keep = [x for x in allr if x["avg_vol_k"] >= MIN_VOL]
        res[key] = {"total": len(allr), "filtered": len(keep), "items": keep}


def leaders(res):
    html = get("/kr")
    m = re.search(r"/data/screener_data_kr[^\"']*\.json", html)
    data = json.loads(get(m.group(0)))
    res["screen_date"] = data.get("last_screen_date")
    # row: 0 ticker, 1 name, 2 industry, 3 close, 4 chg%, 5 RS, 6 trend passed (0-8),
    #      7 market, 8 spark, 10 liquid, 11 avg volume (k shares, 50d), 13 ADR% (20d)
    picks = []
    for s in data.get("stocks", []):
        try:
            if s[6] == 8 and s[5] >= MIN_RS and s[13] is not None and s[13] <= MAX_ADR and s[11] >= MIN_VOL:
                picks.append({"code": s[0].split(".")[0], "name": s[1], "industry": s[2], "close": s[3],
                              "chg": s[4], "rs": s[5], "adr": s[13], "avg_vol_k": s[11]})
        except (IndexError, TypeError):
            continue
    picks.sort(key=lambda x: (-x["rs"], x["adr"]))
    res["leaders"] = {"matched": len(picks), "items": picks[:TOP_N]}


def industries(res):
    soup = BeautifulSoup(get("/kr-industry"), "html.parser")
    res["industry_date"] = txt(soup.find(id="mDate")) or None
    out = []
    t = soup.find("table")
    for tr in (t.find("tbody").find_all("tr") if t and t.find("tbody") else []):
        td = tr.find_all("td")
        if len(td) < 5:
            continue
        ind = td[1]
        sec = txt(ind.select_one(".sec"))
        name = (ind.get("title") or txt(ind).replace(sec, "")).strip()
        score_el = td[2].find("b")
        try:
            score = float(txt(score_el) or txt(td[2]))
        except ValueError:
            continue
        rk = re.match(r"\s*(\d+)\s*(?:\(([^)]*)\))?", txt(td[4]))
        out.append({"rank": int(txt(td[0]) or 0), "name": name, "sector": sec.split("·")[0].strip(),
                    "score": score, "ret": txt(td[3]),
                    "week_chg": (rk.group(2) or "").replace("−", "-") if rk else ""})
    keep = sorted([x for x in out if x["score"] >= MIN_IND_SCORE], key=lambda x: -x["score"])
    res["industries"] = {"total": len(out), "items": keep}


def main():
    res = {"source": BASE, "min_avg_vol_k": MIN_VOL}
    errors = []
    for f in (changes, leaders, industries):
        try:
            f(res)
        except Exception as e:  # keep the parts that worked
            errors.append(f"{f.__name__}: {e}")
    if errors:
        res["error"] = "; ".join(errors)
    return res


if __name__ == "__main__":
    out = main()
    json.dump(out, open("charts/kr_screener.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out.get(k) for k in ("date", "screen_date", "industry_date", "error")}, ensure_ascii=False),
          "entered", out.get("entered", {}).get("filtered"), "exited", out.get("exited", {}).get("filtered"),
          "leaders", out.get("leaders", {}).get("matched"), "industries", len(out.get("industries", {}).get("items", [])))
