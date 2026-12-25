"""Build an auditable snapshot from logged-out GitHub calendars."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
import re

user='lzy1960'
joined='2018-06-25'
endpoint='https://github.com/users/'+user+'/contributions'
def calendar(raw):
    tags=re.findall('<td [^>]*data-date="[^"]+"[^>]*>',raw)
    tips=dict(re.findall(r'<tool-tip [^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on',raw))
    days={}
    for tag in tags:
        key=re.search(r' id="([^"]+)"',tag)[1]
        d=re.search(r'data-date="([^"]+)"',tag)[1]
        days[d]=int(tips[key].replace('No','0').replace(',',''))
    total=int(re.search(r'id="js-contribution-activity-description"[^>]*>\s*([\d,]+)',raw)[1].replace(',',''))
    if not 365<=len(days)<=371 or sum(days.values())!=total or (date.fromisoformat(max(days))-date.fromisoformat(min(days))).days+1!=len(days):
        raise ValueError('Calendar coverage or total mismatch')
    return dict(sorted(days.items()))
def refresh(saved=None):
    def fetch(key,url):
        if saved:return (Path(saved)/(key+'.html')).read_text()
        headers={'Accept':'text/html','Accept-Language':'en-US','User-Agent':'StormLee-calendar','X-Requested-With':'XMLHttpRequest'}
        return urlopen(Request(url,headers=headers),timeout=20).read().decode()
    current=calendar(fetch('rolling',endpoint))
    last=max(current)
    if not saved and abs((date.fromisoformat(last)-datetime.now(timezone.utc).date()).days)>1:
        raise ValueError('Stale rolling calendar')
    years=range(int(joined[:4]),int(last[:4])+1)
    def year(y):
        url=f'{endpoint}?from={y}-01-01&to={y}-12-31'
        ds=calendar(fetch(str(y),url))
        if min(ds)!=f'{y}-01-01' or max(ds)!=f'{y}-12-31': raise ValueError('Invalid year')
        return ds
    with ThreadPoolExecutor(3) as pool:
        years_data=list(pool.map(year,years))
    history={d:v for ds in years_data for d,v in ds.items() if joined<=d<=last}
    if not all(history[d]==v for d,v in current.items()):raise ValueError('Annual and rolling calendar snapshots disagree')
    # Retain active dates only. Coverage of every date was validated above.
    record=dict(user=user,joined=joined,through=last,read_at=datetime.now(timezone.utc).isoformat(),
                annual={str(y):sum(ds.values()) for y,ds in zip(years,years_data)},active={d:v for d,v in history.items() if v},
                rolling_start=min(current))
    return record

def metrics(record):
    active=record['active']
    last=None;length=best=0
    for day in sorted(active):
        d=date.fromisoformat(day)
        length=length+1 if last and d-last==timedelta(days=1) else 1
        last=d
        if length>best:
            best=length;end=d
    if not active or sum(active.values())!=sum(record['annual'].values()):
        raise ValueError('History totals disagree')
    return dict(total=sum(active.values()),days=len(active),longest=best,
                start=str(end-timedelta(days=best-1)),end=str(end))
