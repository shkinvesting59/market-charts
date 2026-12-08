import requests, datetime as dt
H={"User-Agent":"Mozilla/5.0"}
today=dt.date.today().strftime("%Y%m%d"); start=(dt.date.today()-dt.timedelta(days=10)).strftime("%Y%m%d")
def ecos(stat, item):
    u=f"https://ecos.bok.or.kr/api/StatisticSearch/sample/json/kr/1/10/{stat}/D/{start}/{today}/{item}"
    j=requests.get(u,timeout=20).json()
    if "StatisticSearch" not in j: return j
    r=j["StatisticSearch"]["row"]; return [(x["ITEM_NAME1"],x["TIME"],x["DATA_VALUE"]) for x in r[-3:]]
for s,i in [("731Y001","0000001"),("731Y003","0000003"),("731Y003","0000001"),("817Y002","010200000")]:
    try: print(s,i,ecos(s,i))
    except Exception as e: print(s,i,"ERR",e)
for u in ["https://openapi.krx.co.kr/","https://data-dbg.krx.co.kr/svc/apis/idx/drvprod_dd_trd","https://openapi.koreainvestment.com:9443/"]:
    try: r=requests.get(u,headers=H,timeout=15); print(u,r.status_code,r.text[:150].replace("\n"," "))
    except Exception as e: print(u,"ERR",type(e).__name__)
print("UTC now", dt.datetime.utcnow())
