"""Cross-links, visual indexes and Gotham location files for Dark Deco."""
import json
from collections import defaultdict

from render_common import ROOT, esc, route, title_cards
from tas_bills import episode_list, image, navigation
from tas_skyline import skyline
import tas_timeline
import tas_equipment

GRAPH = '/tas/relationships/'
CITY = '/tas/gotham/'
GALLERY = '/tas/title-cards/'


def heading(code, title, intro):
    return (f'<section class="section atlas"><p class="label">DARK DECO / {esc(code.upper())}</p>'
            f'<h1>{esc(title)}</h1><p class="lead">{esc(intro)}</p>')


def menu(active):
    return navigation([f'<a href="{url}">{label}</a>' for url, label in (
        (GRAPH, '角色关系图谱'), (CITY, '哥谭地图'), (GALLERY, '标题卡画廊'), (tas_timeline.URL, '放映时间线'),
        (tas_equipment.URL, tas_equipment.TITLE), ('/tas/characters/', '角色档案'), ('/tas/catalog/', '分集目录')
    ) if url != active], '继续浏览')


def constellation(people, edges, frames, episodes):
    adjacent = defaultdict(list)
    for a, b, note, key in edges:
        adjacent[a].append((b, note, episodes[key]))
        adjacent[b].append((a, note, episodes[key]))

    options, panels = [], []
    for slug, role in people.items():
        title = esc(role['title'])
        options.append(f'<option value="{slug}">{title}</option>')
        nodes = []
        for other, note, episode in adjacent[slug]:
            neighbor = people[other]
            nodes.append(
                f'<div class="orbit-node"><a href="#{other}" class="orbit-person">'
                f'{image(frames[neighbor["frame"]])}<span><strong>{esc(neighbor["title"])}　›</strong>'
                f'<small>{esc(note)}</small></span></a>'
                f'<a class="orbit-episode" href="{route(episode)}">{episode["series"]} '
                f'{episode["airNumber"]}　{esc(episode["title"])}　→</a></div>'
            )
        if len(nodes) == 1:
            nodes.append(f'<aside class="orbit-note"><small>{esc(role["original"])}</small>'
                         f'<p>{esc(role["summary"])}</p></aside>')
        portrait = (f'<a class="orbit-center" href="/tas/characters/{slug}/">'
                    f'{image(frames[role["frame"]])}<span><small>{esc(role["category"])}</small>'
                    f'<h2>{title}</h2><small>人物档案　→</small></span></a>')
        panels.append(f'<article tabindex="-1" class="orbit" style="--rows:{(len(nodes)+1)//2}" id="{slug}" aria-label="{title}的人物关系">'
                      + portrait + ''.join(nodes) + '</article>')
    return (f'<div class="atlas-tools" id="orbit-tools" hidden><label for="orbit-role">中心人物</label>'
            f'<select id="orbit-role" data-archive-select="native">{"".join(options)}</select>'
            '<div class="orbit-pager"><button type="button" data-step="-1" aria-label="上一组关系">‹</button>'
            '<span role="status"></span><button type="button" data-step="1" aria-label="下一组关系">›</button></div></div>'
            + ''.join(panels) + '<p class="atlas-credit">人物剧照　DC / Warner Bros. · The World’s Finest</p>')


def city_map(places, frames, people):
    pins, panels, index = [], [], []
    for i, (slug, place) in enumerate(places.items(), 1):
        x, y = place['position']
        title = esc(place['title'])
        pins.append(f'<a class="city-pin" style="--x:{x}%;--y:{y}%" href="#{slug}">'
                    f'<span>{i:02}</span>{title}</a>')
        frame = frames[place["frame"]]
        url = CITY + slug + '/'
        panels.append(
            f'<article class="city-preview" id="{slug}"><a href="{url}">'
            f'{image(frame, frame["alt"])}<div><small>{i:02} / {esc(place["original"])}</small>'
            f'<h2>{title}</h2><p>{esc(place["summary"])}</p><strong>查看地标档案　→</strong></div></a>'
            f'<nav aria-label="{title}相关人物">{people_links(place, people)}</nav></article>'
        )
        index.append(f'<a href="{url}"><small>{i:02}</small><span>{title}'
                     f'<small>{esc(place["original"])}</small></span><b>→</b></a>')
    return ('<div class="city-spread"><nav class="city-chart" aria-label="哥谭夜景示意图">'
            + skyline() + ''.join(pins) + '</nav><div class="city-sidebar" aria-live="polite">'
            + ''.join(panels) + '</div></div>'
            '<p class="atlas-credit">哥谭夜景示意图　·　剧照 DC / Warner Bros. · The World’s Finest</p>'
            '<h2 class="atlas-sub">地标档案</h2><nav class="city-index" aria-label="地标档案">'
            + ''.join(index) + '</nav>')


def people_links(place, people):
    return ''.join(f'<a href="/tas/characters/{key}/">{esc(people[key]["title"])}</a>'
                   for key in place['characters'])


def location_file(slug, place, frames, people, episodes, cards):
    frame = frames[place['frame']]
    episode = episodes[frame['item']]
    return (
        f'<a class="atlas-return" href="{CITY}#{slug}">←　返回哥谭地图</a>'
        f'<div class="city-file"><figure><a href="/assets/media/{esc(frame["file"])}">'
        f'{image(frame, frame["alt"])}</a><figcaption>{esc(frame["title"])} · '
        f'<a href="{route(episode)}">《{esc(episode["title"])}》</a><br>'
        f'<a href="{esc(frame["sourcePage"])}">{esc(frame["credit"])}</a></figcaption></figure>'
        f'<div><h2>镜头里的{esc(place["title"])}</h2><p>{esc(place["note"])}</p>'
        f'<nav aria-label="相关人物">{people_links(place, people)}</nav></div></div>'
        '<h2 class="atlas-sub">相关分集</h2>'
        + episode_list(place['episodes'].items(), episodes, cards)
    )


def card_gallery(items, cards):
    years = sorted({item['airDate'][:4] for item in items})
    filters = ''.join(f'<option>{year}</option>' for year in years)
    rows = []
    for item in items:
        slug = item['id']
        frame = cards[slug]
        number, title, original = item['airNumber'], esc(item['title']), esc(item['original'])
        rows.append(
            f'<li id="card-{slug}" data-year="{item["airDate"][:4]}">'
            f'<a class="plate" data-caption="BTAS {number} · {title}" href="/assets/media/{esc(frame["file"])}">{image(frame, frame["alt"])}</a>'
            f'<div><a class="plate-info" href="{route(item)}"><small>BTAS　{number}</small>'
            f'<strong>{title}</strong><span>{original}</span></a>'
            f'<div hidden class="watch-actions" data-watch="{slug}" data-star-only role="group" '
            f'aria-label="《{title}》收藏"></div></div></li>'
        )
    source = cards[items[0]['id']]
    return (f'<form class="atlas-tools" id="plate-tools" hidden role="search">'
            '<input type="search" id="plate-query" placeholder="集名或编号" aria-label="集名或编号">'
            f'<select id="plate-year" data-archive-select="native" aria-label="首播年份">'
            f'<option value="">全部年份</option>{filters}</select>'
            '<button type="button" id="plate-liked" aria-pressed="false">我的收藏</button>'
            '<button type="button" id="plate-shuffle">随机放映</button>'
            '<button type="reset">重置</button><span id="plate-count" role="status"></span></form>'
            '<p id="plate-empty" hidden>没有符合条件的标题卡。试试其他集名，或重置筛选。</p>'
            '<ol class="plate-wall">' + ''.join(rows) + '</ol>'
            f'<p class="atlas-credit"><a href="{esc(source["sourcePage"])}">{esc(source["credit"])}</a></p>')


def build_atlas(data, shell, people, places, gear, gear_links):
    episodes = {e['id']: e for e in data['episodes'] + data['tnbaEpisodes']}
    cards = title_cards()
    frames = {a['id']: a for a in json.loads((ROOT / 'episode-media.json').read_text())['assets']}
    edges = json.loads((ROOT / 'tas-characters.json').read_text())['relationships']
    pages, records = {}, []
    backlinks = defaultdict(list)

    def add(path, title, original, summary, content, tags, active):
        body = heading(original, title, summary) + content + menu(path) + '</section>'
        pages[path.strip('/') + '/index.html'] = shell(data, 'tas', title, body, active)
        status = '地标档案' if path.startswith(CITY) else title
        records.append(dict(title=title, original=original, summary=summary, tags=tags,
                            site='tas', status='蝙蝠装备' if active == 'equipment' else status, url=path))

    add(GRAPH, '角色关系图谱', 'Character connections',
        f'{len(people)} 位人物，{len(edges)} 段交集。选择头像切换中心人物，点开集名重温他们的故事。',
        constellation(people, edges, frames, episodes),
        ['人物关系', '关系网', *[p['title'] for p in people.values()]], 'relationships')
    add(CITY, '哥谭地图', 'Gotham City',
        '夜幕降临，警局楼顶亮起信号。点亮图中的地标，看看今晚谁在这里出没。',
        city_map(places, frames, people), ['哥谭地标', '互动地图', '地标档案'], 'gotham')
    for slug, place in places.items():
        url = CITY + slug + '/'
        tags = ['哥谭地图', *[people[key]['title'] for key in place['characters']]]
        if place.get('alias'):
            tags.append(place['alias'])
        add(url, place['title'], place['original'], place['summary'],
            location_file(slug, place, frames, people, episodes, cards) + gear_links.get(slug, ''), tags, 'gotham')
        for key in place['episodes']:
            backlinks[key].append(f'<a href="{url}">{esc(place["title"])}</a>')
    add(GALLERY, '经典标题卡画廊', 'BTAS · Title cards',
        '85 集，85 张片头画。点开画面逐张放映，选中集名阅读导读。星标同步至「我的观影」。',
        card_gallery(data['episodes'], cards), ['BTAS', '片头', '标题画', '标题卡', '美术'], 'title-cards')
    for item in data['episodes']:
        backlinks[item['id']].append(f'<a href="{GALLERY}#card-{item["id"]}">标题卡画廊</a>')
    add(tas_timeline.URL, tas_timeline.TITLE, '1992 — 2003 / Broadcast timeline', tas_timeline.INTRO,
        tas_timeline.timeline(data, cards, people),
        ['放映时间线', '首播顺序', '播放顺序', '首播日期', '大事记', '角色初登场', '年表', '观看顺序'], 'timeline')
    for item in episodes.values():
        backlinks[item['id']].append(f'<a href="{tas_timeline.URL}#event-{item["id"]}">首播时间线</a>')
    tas_equipment.publish(add, gear, episodes, people, places, cards, frames, backlinks)
    return pages, records, {key: navigation(links, '地标、标题卡、时间线与装备') for key, links in backlinks.items()}
