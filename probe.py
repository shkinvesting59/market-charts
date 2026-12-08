import requests, json, datetime as dt
H={"User-Agent":"Mozilla/5.0"}
def show(name, f):
    try: print(f"== {name}\n{f()}\n")
    except Exception as e: print(f"== {name} ERROR {e}\n")
today=dt.date.today().strftime("%Y%m%d"); start=(dt.date.today()-dt.timedelta(days=10)).strftime("%Y%m%d")
E="https://ecos.bok.or.kr/api/StatisticSearch/sample/json/kr/1/10/{}/D/%s/%s/{}"%(start,today)
show("ECOS USD/KRW 731Y001", lambda: requests.get(E.format("731Y001","0000001"),timeout=20).text[:800])
show("ECOS KTB3Y 817Y002", lambda: requests.get(E.format("817Y002","010200000"),timeout=20).text[:800])
show("KRX VKOSPI (MDCSTAT01201)", lambda: requests.post("http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd",
    data={"bld":"dbms/MDC/STAT/standard/MDCSTAT01201","indIdx":"1","indIdx2":"300","strtDd":start,"endDd":today},
    headers={**H,"Referer":"http://data.krx.co.kr/"},timeout=20).text[:600])
show("KRX index list", lambda: requests.post("http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd",
    data={"bld":"dbms/MDC/STAT/standard/MDCSTAT00101","idxIndMidclssCd":"04","trdDd":today},
    headers={**H,"Referer":"http://data.krx.co.kr/"},timeout=20).text[:600])
import yfinance as yf
show("yfinance KRW=X", lambda: yf.Ticker("KRW=X").history(period="5d",interval="1d")[["Close"]].tail(3).to_string())
show("yfinance ^VKOSPI", lambda: yf.Ticker("^VKOSPI").history(period="5d")[["Close"]].tail(3).to_string())
show("investing VKOSPI page", lambda: requests.get("https://www.investing.com/indices/kospi-volatility-historical-data",headers=H,timeout=20).status_code)
show("KOFIA bond", lambda: requests.get("https://www.kofiabond.or.kr/",headers=H,timeout=20).status_code)
