"""Dark Deco premiere calendar, in broadcast and film release order."""
from collections import defaultdict
from datetime import date
import json

from render_common import ROOT, esc, route, watch_actions, watch_meter
from tas_films import BASE as FILM_BASE, cover_files, load_films

URL = '/tas/timeline/'
TITLE = 'BTAS 与 TNBA 时间线'
INTRO = '1992 年，猫女在哥谭屋顶亮相。跟着 109 集动画与 3 部电影，重走两代罗宾的巡夜路。'


def releases(data, cards):
    events = []
    for item in data['episodes'] + data['tnbaEpisodes']:
        events.append(dict(key=item['id'], day=date.fromisoformat(item['airDate']),
                           group=item['series'], number=item['airNumber'], medium='首播',
                           title=item['title'], original=item['original'], url=route(item),
                           image=cards[item['id']]['file']))
    films = load_films()
    covers = cover_files(films)
    for film in films:
        # Use the original release, never the restoration or a later disc edition.
        fact = next(f for f in film['facts'] if f['label'] in
                    ('原片院线上映', '美国录像带发行', '美国影像发行'))
        events.append(dict(key=film['id'], day=date.fromisoformat(fact['value'].split(' · ')[0]),
                           group='films', number='', medium=film['release'],
                           title=film['title'], original=film['original'],
                           url=FILM_BASE + film['id'] + '/', image=covers[film['cover']]))
    return sorted(events, key=lambda row: row['day'])


def entry(event, note, debuts):
    key, day, group = event['key'], event['day'], event['group']
    label = event['medium'] if group == 'films' else f'{group} · {event["number"]}'
    names = ''.join(f'<a href="/tas/characters/{slug}/">{esc(name)}</a>' for slug, name in debuts)
    debut = (f'<div class="time-debuts"><span>初登场</span>{names}</div>' if names else '')
    description = f'<p>{esc(note)}</p>' if note else ''
    return (
        f'<li id="event-{key}" class="time-entry" data-series="{group}" data-number="{event["number"]}">'
        f'<a class="time-work" href="{event["url"]}">'
        f'<time datetime="{day}">{day:%Y.%m.%d}</time>'
        f'<img src="/assets/media/{esc(event["image"])}" alt="" loading="lazy" width="164" height="123">'
        f'<div><small>{esc(label)}</small><h3>{esc(event["title"])}</h3>'
        f'<span lang="en">{esc(event["original"])}</span>{description}</div></a>'
        f'{debut}{watch_actions(key, event["title"])}</li>'
    )


def controls(rows, years):
    views = [('all', '全部作品'), ('milestones', '大事记'), ('debuts', '角色初登场'),
             ('films', '动画电影'), ('unfinished', '未看完')]
    options = ''.join(f'<button type="button" data-view="{key}">{label}</button>' for key, label in views)
    buttons = ''.join(f'<button type="button" data-year="{year}">{year}</button>' for year in years)
    return (
        '<div id="time-controls" hidden>'
        '<div class="time-track" role="group" aria-label="首播与发行年份">'
        f'<button type="button" data-year="">全部</button>{buttons}</div>'
        f'<div class="time-views" role="group" aria-label="筛选作品">{options}</div></div>'
        '<noscript><nav class="time-jumps" aria-label="按年份浏览">'
        + ''.join(f'<a href="#year-{year}">{year}</a>' for year in years) + '</nav></noscript>'
        '<div class="time-results"><span id="time-count" role="status"></span>'
        + watch_meter([r['key'] for r in rows], '已看完', '项') + '</div>'
        '<p id="time-empty" hidden>这一组没有符合条件的作品。<button type="button">显示全部作品</button></p>'
    )


def timeline(data, cards, people):
    packet = json.loads((ROOT / 'tas-timeline.json').read_text())
    rows = releases(data, cards)
    debuts = defaultdict(list)
    for slug, person in people.items():
        debuts[person['debut']].append((slug, person['title']))
    groups = defaultdict(list)
    for row in rows:
        key = row['key']
        groups[str(row['day'].year)].append(entry(row, packet['milestones'].get(key), debuts[key]))
    sections = []
    for year, entries in groups.items():
        sections.append(f'<section id="year-{year}" data-period="{year}"><div class="time-year">'
                        f'<h2>{year}</h2><p>{esc(packet["years"][year])}</p></div>'
                        f'<ol>{"".join(entries)}</ol><a class="time-back" href="#timeline">↑　返回时间线</a></section>')
    return ('<div id="timeline">' + controls(rows, groups) + ''.join(sections)
            + '<p class="atlas-credit">分集指南与截图整理　The World’s Finest · 动画画面　DC / Warner Bros.</p></div>')
