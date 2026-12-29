"""Public commits on the four default branches."""
from datetime import datetime, timedelta, timezone
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import json
import os
from art import write, text, teal, white, dim, blue

OWNER='meselekebede'
PROJECTS=[('dr-compress','Dense retrieval'),('delinquency-risk-mlops','Risk modelling'),
          ('waste-classifier-project','Waste sorting'),('imdb_sentiment_classifier','IMDb sentiment')]
today=datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
end=today+timedelta(days=1)
start=end-timedelta(weeks=12)

def counts(pair):
    repo,label=pair
    row=[0]*12
    for page in range(1,13):
        query=urlencode(dict(since=start.isoformat(),until=end.isoformat(),per_page=100,page=page))
        request=Request(f'https://api.github.com/repos/{OWNER}/{repo}/commits?{query}',
                        headers={'User-Agent':'meselekebede-public-profile'})
        if token := os.getenv("GH_TOKEN"):
            request.add_header("Authorization", "Bearer " + token)
        with urlopen(request, timeout=35) as response:
            data=json.load(response)
        for item in data:
            stamp=datetime.fromisoformat(item['commit']['committer']['date'].replace('Z','+00:00'))
            if start<=stamp<end:
                row[(stamp-start).days//7]+=1
        if len(data)<100:
            return label,row
    raise RuntimeError('Too many pages. Keeping previous chart.')

def render(rows):
    last=end-timedelta(days=1)
    period=f"{start:%d %b %Y} \u2013 {last:%d %b %Y}"
    total=sum(sum(row) for _,row in rows)
    b=[text(34,46,'PROJECT COMMITS',21,teal,700,2),text(1060,46,period,21,dim,500,0,'end')]
    for j in range(12):
        stamp=start+timedelta(weeks=j)
        b.append(text(294+58*j,96,stamp.strftime('%d %b'),15,dim,500,0,'middle'))
    b.append(text(1035,96,'TOTAL',16,blue,700,1,'middle'))
    for i,(label,row) in enumerate(rows):
        y=112+i*49
        b.append(text(34,y+27,label,22,white,600))
        for j,num in enumerate(row):
            c=('#1c3552','#285783','#367aba','#66d3cf',teal)[sum(num>=v for v in (1,3,6,10))]
            b.append(f'<rect x="{269+58*j}" y="{y}" width="50" height="39" rx="7" fill="{c}"/>')
            if num:b.append(text(294+58*j,y+26,str(num),19,white if num<6 else '#081a2e',700,0,'middle'))
        b.append(text(1035,y+28,str(sum(row)),24,teal,700,0,'middle'))
    write('activity',f'{total} public commits across four projects \u00b7 {period}',1100,330,b)
    print(period,rows)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        render(list(pool.map(counts,PROJECTS)))
