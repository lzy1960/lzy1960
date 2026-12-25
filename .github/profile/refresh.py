"""Refresh public data in the existing profile. Only rendered changes are published."""
import base64
from datetime import date, timedelta
from math import log1p
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import awards
import history
import liquid_profile
import trophy_data

ROOT = Path(__file__).resolve().parents[2]
AVATAR = 'https://avatars.githubusercontent.com/u/40552111?s=460&v=4'
PHOTO = re.compile(r'data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/=]+')
# A new empty day in the same calendar week is not activity. Ignore this
# background layer only for comparison, retaining all dates when rendering.
EMPTY_DAY = re.compile(r'<circle cx="[\d.]+" cy="[\d.]+" r="2\.72" fill="#192e48" stroke="#284563" stroke-width="\.55"/>')


def download(url):
    request = Request(url, headers={'User-Agent': 'StormLee-profile'})
    with urlopen(request, timeout=22) as response:
        data = response.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError('Unexpected response size')
    return data


def avatar():
    data = download(AVATAR)
    if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
        mime = 'jpeg'
    elif data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'IEND\xaeB\x60\x82'):
        mime = 'png'
    elif data[:4] == b'RIFF' and data[8:12] == b'WEBP' and int.from_bytes(data[4:8],'little')+8 == len(data):
        mime = 'webp'
    else:
        raise ValueError('Unrecognized or incomplete avatar')
    return f'data:image/{mime};base64,' + base64.b64encode(data).decode('ascii')


def calendar_art(record, photo):
    stats = history.metrics(record)
    first = date.fromisoformat(record['rolling_start'])
    last = date.fromisoformat(record['through'])
    start = first - timedelta(days=(first.weekday()+1) % 7)
    cols = (last-start).days//7 + 1
    days = [first + timedelta(days=i) for i in range((last-first).days+1)]
    values = [record['active'].get(str(d), 0) for d in days]
    peak = max(1, max(values))
    points, months = [], []
    for day, count in zip(days, values):
        x, y = divmod((day-start).days, 7)
        level = sum(count >= n for n in (1, 2, 4, 8, 16))
        radius = round(3.3 + 4.95*log1p(count)/log1p(peak), 2) if count else 2.25
        points.append(dict(d=str(day), n=count, x=x, y=y, r=radius, l=level))
        if day.day == 1 and x < cols-1:
            months.append([x, day.strftime('%b')])
    period = start.strftime('%b %Y')+' – '+last.strftime('%b %Y')
    banner = liquid_profile.banner(points, months, cols, period, sum(values), photo)
    alt = (f"Storm Lee · {stats['total']:,} contributions since 2018 · "
           f"{stats['days']} active days · {stats['longest']}-day longest streak")
    print(f"Through {last}, rolling {sum(values)}, {alt}")
    return awards.header(banner, stats, record['joined']), alt


def alt_text(readme, name, value):
    # Preserve links, responsive layout, and any manually added README content.
    target = re.escape(f'src="./assets/{name}.svg" alt="')
    result, count = re.subn(f'({target})[^"]*"', lambda m: m[1]+value+'"', readme)
    if count != 1:
        raise ValueError(f'Unexpected README markup for {name}')
    return result


def update(root, record, photo, scores):
    readme = (root/'README.md').read_text()
    old = (root/'assets/storm.svg').read_text()
    current = PHOTO.findall(old)
    if len(current) != 1:
        raise ValueError('Expected exactly one embedded avatar')
    photo = photo or current[0]
    files = {}
    if record:
        art, alt = calendar_art(record, photo)
        if EMPTY_DAY.sub('', art) != EMPTY_DAY.sub('', old):
            files['assets/storm.svg'] = art
        readme = alt_text(readme, 'storm', alt)
    elif photo != current[0]:
        files['assets/storm.svg'] = old.replace(current[0], photo)
    if scores:
        alt = ' · '.join(f"{awards.label(r)} {r['rank']} ({r['score']})" for r in scores)
        print(alt)
        readme = alt_text(readme, 'trophies', alt)
        files['assets/trophies.svg'] = awards.strip(scores, 6)
        files['assets/trophies-mobile.svg'] = awards.strip(scores, 3)
    for svg in files.values():
        if ElementTree.fromstring(svg).tag != '{http://www.w3.org/2000/svg}svg':
            raise ValueError('Invalid SVG')
    files['README.md'] = readme
    changed = []
    for name, content in files.items():
        if (root/name).read_text() != content:
            (root/name).write_text(content)
            changed.append(name)
    print('Updated: '+', '.join(changed) if changed else 'No display changes')
    return changed


def fetch(label, fn):
    for attempt in range(3):
        try:
            return fn()
        except Exception as exc:
            print(f'{label} attempt {attempt+1}: {type(exc).__name__}: {str(exc)[:120]}')
            if attempt < 2:
                time.sleep(4 * (attempt+1))
    print(f'::warning::Retaining previous {label} after three failed attempts')
    return None


if __name__ == '__main__':
    record = fetch('calendar', history.refresh)
    scores = fetch('trophies', lambda: trophy_data.extract(download(trophy_data.URL)))
    photo = fetch('avatar', avatar)
    if not any((record, scores, photo)):
        raise SystemExit('No valid data sources. Leaving the profile unchanged.')
    update(ROOT, record, photo, scores)
