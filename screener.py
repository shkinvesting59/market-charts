"""Parse trendscreeners.com/kr-changes and keep stocks with 50-day avg volume >= 100k shares."""
import json, re, sys, requests
from bs4 import BeautifulSoup
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
MIN_VOL = 100  # thousand shares (= 10만주), same as the site's checkbox

def txt(el): return el.get_text(" ", strip=True) if el else ""

def rows(sec):
    out = []
    for li in sec.select("li.change-row"):
        vol = int(li.get("data-volume") or 0)
        out.append({
            "code": li.get("data-symbol"),
            "name": txt(li.select_one(".ch-main-name")),
            "industry": txt(li.select_one(".change-ind")),
            "close": txt(li.select_one(".cf-close")),
            "chg": txt(li.select_one(".chg")),
            "avg_vol_k": vol,
            "rs": txt(li.select_one(".rsv")),
            "rs_diff": txt(li.select_one(".rs-diff")),
            "trend": txt(li.select_one(".change-pill")) or txt(li.select_one(".change-transition")),
        })
    return out

def main():
    r = requests.get("https://trendscreeners.com/kr-changes", headers=H, timeout=30)
    soup = BeautifulSoup(r.text, "html.parser")
    date = txt(soup.select_one(".changes-date strong"))
    res = {"source": "https://trendscreeners.com/kr-changes", "date_text": date,
           "date": (re.search(r"\d{4}-\d{2}-\d{2}", date) or [None])[0], "min_avg_vol_k": MIN_VOL}
    for key in ["entered", "exited", "rising"]:
        sec = soup.find(id=key)
        allr = rows(sec) if sec else []
        keep = [x for x in allr if x["avg_vol_k"] >= MIN_VOL]
        if key == "rising":
            def delta(x):
                m = re.search(r"\(([+-]?\d+)\)", x["rs_diff"]); return int(m.group(1)) if m else 0
            keep.sort(key=delta, reverse=True)
        res[key] = {"total": len(allr), "filtered": len(keep), "items": keep}
    ind = soup.find(id="industries") or (soup.find(id="industriesHeading") and soup.find(id="industriesHeading").find_parent("section"))
    items = []
    if ind:
        for el in ind.select("li, tr"):
            t = txt(el)
            if t: items.append(t)
    res["industries"] = items
    return res

if __name__ == "__main__":
    try:
        out = main()
    except Exception as e:
        out = {"error": str(e)}
    json.dump(out, open("charts/kr_screener.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if k in ("date", "industries", "error") else (v.get("filtered") if isinstance(v, dict) else v)) for k, v in out.items()}, ensure_ascii=False))
