"""Read only the published standard rank labels and scores from github-trophies."""
from urllib.request import Request,urlopen
from xml.etree import ElementTree as ET
import re
URL='https://github-trophies.vercel.app/?username=lzy1960&theme=dracula&no-frame=false&no-bg=false&margin-w=4'
RULES='https://github.com/lucthienphong1120/github-trophies#rank-systems'
ORDER=['Commits','Repositories','PullRequest','Stars','Issues','Followers']
RANKS=['?','C','B','A','AA','AAA','S','SS','SSS']
def extract(raw):
    cards={}
    for item in ET.fromstring(raw):
        words=[''.join(t.itertext()).strip() for t in item.iter() if t.tag.split('}')[-1]=='text']
        if len(words)<4 or words[-3] not in ORDER:continue
        name=words[-3]
        rank=''.join(words[:-3])
        score=words[-1].removesuffix('pt')
        if rank not in RANKS or not re.fullmatch(r'[\d,.]+[kKmM]?',score):
            raise ValueError(f'Unexpected result for {name}')
        cards[name]=dict(metric=name,rank=rank,score=score)
    if set(cards)!=set(ORDER):raise ValueError('Incomplete trophy response. Retaining previous scores.')
    return sorted((cards[x] for x in ORDER),key=lambda r:-RANKS.index(r['rank']))
