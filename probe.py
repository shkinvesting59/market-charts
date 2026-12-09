import requests, re
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
r=requests.get("https://trendscreeners.com/kr-changes",headers=H,timeout=30)
t=r.text; print("status",r.status_code,"len",len(t))
for k in ["__NEXT_DATA__","avgVol","avg_vol","volume50","vol50","100000","10만","application/json","<script"]:
    print(k, t.count(k))
for m in re.finditer(r'<script[^>]*src="([^"]+)"',t): print("src",m.group(1))
i=t.find("10만"); print("CTX10만:", t[max(0,i-1500):i+800] if i>=0 else "none")
j=t.find("아스플로"); print("ROW:", t[max(0,j-1200):j+1500] if j>=0 else "none")
