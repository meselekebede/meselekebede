"""Build the profile dashboard from GitHub's public GraphQL data."""
from collections import Counter
from datetime import date, timedelta
from math import pi
import json
import os
from urllib.request import Request, urlopen

from art import blue, dim, dot, line, teal, text, white, write

QUERY = """
query Profile($after: String) {
  user(login: "meselekebede") {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, after: $after, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        isFork stargazerCount forkCount
        languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
          totalSize edges { size node { name } }
        }
      }
    }
  }
}
"""

def fetch():
    cursor = None
    repos = []
    while True:
        req = Request("https://api.github.com/graphql",
                      data=json.dumps({"query": QUERY, "variables": {"after": cursor}}).encode(),
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Content-Type": "application/json"})
        with urlopen(req, timeout=35) as response:
            payload = json.load(response)
        if payload.get("errors"):
            raise RuntimeError(payload["errors"][0]["message"])
        user = payload["data"]["user"]
        page = user["repositories"]
        repos.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = {d["date"]: d["contributionCount"] for w in calendar["weeks"]
            for d in w["contributionDays"]}
    if sum(days.values()) != calendar["totalContributions"] or len(repos) != page["totalCount"]:
        raise ValueError("Incomplete profile response")
    return days, repos

def streak(days):
    latest = date.fromisoformat(max(days))
    series = [days[(latest-timedelta(days=i)).isoformat()] for i in reversed(range(365))]
    current = longest = run = 0
    for count in series:
        run = run+1 if count else 0
        longest = max(longest, run)
    # Allow the current calendar day to finish before breaking a streak.
    for count in reversed(series if series[-1] else series[:-1]):
        if not count:
            break
        current += 1
    return latest, series, current, longest

def languages(owned):
    counts = Counter()
    for repo in owned:
        if repo["isFork"]:
            continue
        data = repo["languages"]
        for edge in data["edges"]:
            counts[edge["node"]["name"]] += edge["size"]
        counts["Other"] += data["totalSize"] - sum(e["size"] for e in data["edges"])
    rest = counts.pop("Other", 0)
    items = counts.most_common()
    rest += sum(size for _,size in items[4:])
    return items[:4] + ([("Other", rest)] if rest else [])

def render(days, repos):
    latest, series, current, best = streak(days)
    lang = languages(repos)
    total = sum(size for _,size in lang)
    if not total:
        raise ValueError("No language data")
    stats = [(len(repos), "Public repos"), (sum(series), "Contributions"),
             (sum(x>0 for x in series), "Active days"),
             (sum(r["stargazerCount"] for r in repos if not r["isFork"]), "Stars earned")]
    b = [text(39,51,"GITHUB OVERVIEW",21,teal,700,2),
         text(1061,51,latest.strftime("%d %b %Y"),21,dim,500,0,"end")]
    for i,(value,label) in enumerate(stats):
        x = 40 + i*268
        b += [text(x,126,f"{value:,}",53,white,700,-1), text(x,164,label,23,dim)]
        if i:
            b.append(line([(x-34,89),(x-34,163)],"#294363",2))
    b += [line([(38,200),(1062,200)],"#294363",2),
          line([(476,236),(476,487)],"#294363",2),
          text(39,251,"CONTRIBUTION STREAK",19,teal,700,1.8),
          text(514,251,"LANGUAGE MIX",19,teal,700,1.8)]
    for i,(number,label) in enumerate([(current,"Current"),(best,"Best in 365 days")]):
        x = 39 + 192*i
        b += [text(x,334,str(number),56,teal if not i else white,700),
              text(x+len(str(number))*32+9,332,"day" if number==1 else "days",23,dim),
              text(x,369,label,21,white,500)]
    for i,count in enumerate(series[-28:]):
        x = 45+i*14.1
        if count:
            b.append(dot(x,420,9,teal,.16))
        b.append(dot(x,420,5.1,teal if count else "#355372"))
    b += [text(39,467,"Last 28 days",19,dim),dot(302,460,5,teal),text(316,467,"Active day",19,dim)]
    colors = [teal,blue,"#bba3ff","#ffbb79","#f585a3"]
    offset = 0
    labels = []
    for i,(name,size) in enumerate(lang):
        pct = 100*size/total
        circumference = 2*pi*85
        b.append(f'<circle cx="610" cy="382" r="85" fill="none" stroke="{colors[i]}" stroke-width="25" stroke-dasharray="{pct*circumference/100} {circumference}" stroke-dashoffset="{-offset}" transform="rotate(-90 610 382)"/>')
        offset += pct*circumference/100
        y = 318+i*37
        share = f"{pct:.1f}%" if pct>=.1 else "<0.1%"
        labels.append(f"{name} {share}")
        b += [dot(746,y-7,6,colors[i]),text(762,y,name,21,white),text(1061,y,share,21,dim,600,0,"end")]
    b += [text(610,383,f"{lang[0][1]/total:.1%}",33,white,700,0,"middle"),
          text(610,412,lang[0][0] if len(lang[0][0])<=10 else "Top share",18,dim,500,0,"middle")]
    summary = ", ".join(f"{v} {k}" for v,k in stats)+f". Current streak {current}, best {best}. "+", ".join(labels)
    write("overview",summary,1100,520,b)
    print(latest,summary)

if __name__ == "__main__":
    render(*fetch())
