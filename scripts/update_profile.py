#!/usr/bin/env python3
"""Generate self-hosted GitHub profile SVGs using public REST and authenticated GraphQL APIs."""
import os, json, io
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
USER = os.environ.get("GITHUB_USERNAME", "FrancisSilorio")
TOKEN = os.getenv("GH_PROFILE_TOKEN", "")
GREEN, BG = "#39FF14", "#050905"

def get_json(url):
    h = {"Accept":"application/vnd.github+json","User-Agent":"phosphor-profile-readme"}
    if TOKEN: h["Authorization"] = "Bearer " + TOKEN
    with urlopen(Request(url, headers=h), timeout=30) as r: return json.loads(r.read())

def text(x,y,s,size=14,opacity=1):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{GREEN}" opacity="{opacity}">{escape(str(s))}</text>'

def save(name, height, title, desc, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc><rect width="1000" height="{height}" rx="10" fill="{BG}" stroke="{GREEN}" stroke-opacity=".6"/>{body}</svg>'
    (A/name).write_text(svg, encoding="utf-8")

def contribution_calendar():
    if not TOKEN: return None
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=364)
    query = 'query($login:String!){user(login:$login){contributionsCollection(from:"'+start.isoformat()+'T00:00:00Z",to:"'+end.isoformat()+'T23:59:59Z"){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    payload = json.dumps({"query":query,"variables":{"login":USER}}).encode()
    req = Request("https://api.github.com/graphql", data=payload, headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json","User-Agent":"phosphor-profile-readme"})
    with urlopen(req, timeout=30) as r: result=json.loads(r.read())
    cal=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days=[d for w in cal["weeks"] for d in w["contributionDays"]]
    by_date={d["date"]:d["contributionCount"] for d in days}
    cursor=end if by_date.get(end.isoformat(),0)>0 else end-timedelta(days=1)
    streak=0
    while by_date.get(cursor.isoformat(),0)>0:
        streak+=1; cursor-=timedelta(days=1)
    return {"total":cal["totalContributions"],"days":days,"streak":streak}

def main():
    user=get_json(f"https://api.github.com/users/{USER}")
    repos=[]; page=1
    while True:
        batch=get_json(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos += batch
        if len(batch)<100: break
        page+=1
    repos=[r for r in repos if not r.get("fork")]
    stars=sum(r.get("stargazers_count",0) for r in repos)
    langs=Counter()
    for repo in repos:
        try: langs.update(get_json(repo["languages_url"]))
        except Exception as e: print("Language data skipped:",repo["name"],e)
    top=langs.most_common(1)[0][0] if langs else "N/A"
    created=datetime.fromisoformat(user["created_at"].replace("Z","+00:00"))
    days_old=(datetime.now(timezone.utc)-created).days
    age=f"{days_old//365}y {(days_old%365)//30}m"
    cal=None
    try: cal=contribution_calendar()
    except Exception as e: print("Contribution API unavailable:",e)
    contribution_total=cal["total"] if cal else "UNAVAILABLE"
    streak=f'{cal["streak"]} days' if cal else "UNAVAILABLE"
    metrics=[("ACCOUNT AGE",age),("PUBLIC REPOS",len(repos)),("CONTRIBUTIONS / 1Y",contribution_total),("CURRENT STREAK",streak),("STARS RECEIVED",stars),("FOLLOWERS",user.get("followers",0)),("TOP LANGUAGE",top),("API STATUS","ONLINE")]
    coords=[(28,86),(270,86),(510,86),(760,86),(28,163),(270,163),(510,163),(760,163)]
    b=[text(28,34,"root@github:~# system-report --live",16),f'<path d="M28 48H972" stroke="{GREEN}" opacity=".4"/>']
    for (label,val),(x,y) in zip(metrics,coords): b += [text(x,y,label,14),text(x,y+27,val,21)]
    b.append(text(28,229,"DATA SOURCE: api.github.com · UPDATED BY GITHUB ACTIONS",11,.7))
    save("system-report.svg",250,"Live GitHub system report","Public GitHub account age, repositories, contributions, streak, stars, followers and top language.","".join(b))

    total=sum(langs.values()); b=[text(28,35,"$ lang --aggregate public-repositories",16),f'<path d="M28 49H972" stroke="{GREEN}" opacity=".4"/>']
    if total:
        for i,(name,count) in enumerate(langs.most_common(8)):
            y=82+i*17; pct=count*100/total
            b += [text(28,y,name,12),text(220,y,f"{pct:5.1f}%",12),f'<rect x="300" y="{y-11}" width="550" height="9" rx="2" fill="#102010"/><rect x="300" y="{y-11}" width="{550*pct/100:.1f}" height="9" rx="2" fill="{GREEN}"/>']
    else: b += [text(28,94,"NO LANGUAGE DATA RETURNED",15),text(28,127,"Check repository visibility and API access.",12,.7)]
    b.append(text(28,204,"SOURCE: REPOSITORY LANGUAGES API · FORKS EXCLUDED",11,.7))
    save("language-stats.svg",220,"Programming language statistics","Language percentages weighted by byte counts across public non-fork repositories.","".join(b))

    b=[text(28,34,"$ activity --year rolling-12-months",16),f'<path d="M28 49H972" stroke="{GREEN}" opacity=".4"/>']
    if cal:
        cell,gap,x0,y0=10,3,28,65
        maxc=max((d["contributionCount"] for d in cal["days"]),default=1) or 1
        for i,d in enumerate(cal["days"]):
            count=d["contributionCount"]; opacity=.12 if count==0 else .25+.75*min(1,count/maxc)
            x=x0+(i//7)*(cell+gap); y=y0+(i%7)*(cell+gap)
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{GREEN}" opacity="{opacity:.2f}"/>')
        monthly=Counter(d["date"][:7] for d in cal["days"] for _ in range(d["contributionCount"]))
        month_keys=[]
        for d in cal["days"]:
            key=d["date"][:7]
            if key not in month_keys: month_keys.append(key)
        month_keys=month_keys[-12:]
        totals={key:sum(d["contributionCount"] for d in cal["days"] if d["date"].startswith(key)) for key in month_keys}
        b.append(text(28,177,"MONTHLY ACTIVITY",11,.8))
        maxm=max(totals.values(),default=1) or 1
        for j,key in enumerate(month_keys):
            x=180+j*64; h=max(1,22*totals[key]/maxm)
            b += [f'<rect x="{x}" y="{198-h:.1f}" width="30" height="{h:.1f}" rx="2" fill="{GREEN}" opacity=".9"/>',text(x,213,key[5:],9,.7)]
        b.append(text(28,235,f"YEAR TOTAL: {cal['total']}  |  CURRENT STREAK: {cal['streak']} days",12))
    else:
        b += [text(28,94,"CONTRIBUTION CALENDAR: UNAVAILABLE",15),text(28,124,"Add GH_PROFILE_TOKEN with read:user access to enable this panel.",12,.7)]
    save("contribution-activity.svg",245,"GitHub contribution activity","Rolling 12-month contribution heatmap, monthly activity totals and current streak.","".join(b))

    try:
        req=Request(user["avatar_url"],headers={"User-Agent":"phosphor-profile-readme"})
        with urlopen(req,timeout=20) as r: img=Image.open(io.BytesIO(r.read())).convert("L").resize((36,18))
        chars=" .:-=+*#%@"; rows=[]
        for y in range(img.height):
            rows.append("".join(chars[min(9,img.getpixel((x,y))*10//256)] for x in range(img.width)))
        b=['<rect width="420" height="220" rx="10" fill="'+BG+'" stroke="'+GREEN+'" stroke-opacity=".6"/>',text(18,22,"// AVATAR PIXEL-MAP",11,.7)]
        for i,line in enumerate(rows): b.append(f'<text x="18" y="{43+i*9}" font-family="monospace" font-size="8" fill="{GREEN}">{escape(line)}</text>')
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 220" role="img" aria-labelledby="t d"><title id="t">ASCII avatar portrait</title><desc id="d">ASCII pixel rendering of the public GitHub avatar.</desc>{"".join(b)}</svg>'
        (A/"avatar-ascii.svg").write_text(svg,encoding="utf-8")
    except Exception as e: print("Avatar conversion skipped; astronaut fallback retained:",e)
    print(f"Refreshed @{USER}: {len(repos)} public non-fork repositories.")

if __name__=="__main__": main()
