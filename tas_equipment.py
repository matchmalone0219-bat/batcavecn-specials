"""Dark Deco equipment catalogue, screen comparisons and scene indexes."""
from collections import defaultdict

import tas_opening
from artbook_pages import load as load_book
from render_common import esc
from tas_bills import bill_link, episode_list, image, navigation

URL = '/tas/equipment/'
COMPARE = URL + 'compare/'
TITLE = '蝙蝠装备档案'


def related_links(items):
    links = defaultdict(list)
    for slug, item in items.items():
        for key in item['characters'] + item['places']:
            links[key].append(bill_link('equipment', slug, item['title']))
    return {key: navigation(group, TITLE) for key, group in links.items()}


def illustrations(assets, frames):
    """Reuse existing episode stills and the public, credited plates in Batman Animated."""
    pictures = {**frames, **assets}
    packet = load_book('tas')
    book = packet['book']
    credit = f'{book["title"]} ({book["year"]})'
    sources = {}
    for unit in packet['chapters'] + packet['episodeAdditions']:
        for block in unit['blocks']:
            if not block['containsSpoilers']:
                for key in block['imageIds']:
                    sources[key] = unit['target'] + '#' + unit['id']
    for plate in packet['images']:
        key = plate['id']
        if not plate['spoiler'] and key in sources:
            creator = ' · ' + plate['creator'] if plate['creator'] else ''
            pictures[key] = dict(plate, credit=credit + creator, sourcePage=sources[key])
    panel = next(p for p in tas_opening.load()['panels'] if p['id'] == 'batarang')
    pictures['opening-batarang'] = dict(panel, alt=panel['note'], credit=credit + ' · 片头分镜',
                                        sourcePage=tas_opening.TARGET)
    return pictures


def figure(asset):
    return (f'<figure><a href="/assets/media/{esc(asset["file"])}">{image(asset, asset["alt"])}</a>'
            f'<figcaption>{esc(asset["alt"])}<br><a href="{esc(asset["sourcePage"])}">'
            f'{esc(asset["credit"])}</a></figcaption></figure>')


def search_terms(row, people, episodes):
    terms = [row['group'], *row['aliases']]
    for key in row['characters']:
        person = people[key]
        terms.extend([person['title'], person['original']])
    for key in row['episodes']:
        episode = episodes[key]
        terms.extend([episode['title'], episode['original']])
    return terms


def directory(items, pictures, people, episodes):
    groups = dict.fromkeys(row['group'] for row in items.values())
    buttons = ''.join(f'<button type="button" data-group="{name}" aria-pressed="false">{name}</button>'
                      for name in groups)
    cards = []
    for slug, row in items.items():
        terms = [row['title'], row['original'], *search_terms(row, people, episodes)]
        terms.extend(f'{episodes[k]["series"]} {episodes[k]["airNumber"]}' for k in row['episodes'])
        cards.append(
            f'<a class="gear-card" href="{URL}{slug}/" data-kind="{esc(row["group"])}" '
            f'data-terms="{esc(" ".join(terms))}">{image(pictures[row["images"][0]])}'
            f'<div><span>{esc(row["group"])}　/　{esc(row["original"])}</span>'
            f'<h2>{esc(row["title"])}</h2><p>{esc(row["summary"])}</p></div></a>')
    return (
        '<div id="gear-index"><div class="gear-bar">'
        '<div class="atlas-tools" hidden role="search" aria-label="查找装备">'
        f'<button type="button" data-group="" aria-pressed="true">全部</button>{buttons}'
        '<input type="search" aria-label="装备、角色或集名" placeholder="装备、角色或集名">'
        '<span role="status"></span></div>'
        f'<a class="gear-compare-link" href="{COMPARE}">BTAS × TNBA　造型对照 →</a></div>'
        '<p hidden id="gear-empty">没有匹配的装备。<button type="button">重置筛选</button></p>'
        f'<div class="gear-grid">{"".join(cards)}</div></div>'
        '<p class="atlas-credit">剧照与分镜　DC / Warner Bros. · The World’s Finest · Batman Animated</p>')


def comparisons(items, pictures):
    links, sections = [], []
    for slug, row in items.items():
        if 'compare' not in row:
            continue
        links.append(f'<a href="#{slug}">{esc(row["title"])}</a>')
        panels = []
        for series in ('btas', 'tnba'):
            key, note = row['compare'][series]
            target = row['related'] if slug == 'batcycle' and series == 'tnba' else slug
            panels.append(f'<div><h3>{series.upper()}　{bill_link("equipment", target, items[target]["title"])}</h3>'
                          f'{figure(pictures[key])}<p>{esc(note)}</p></div>')
        sections.append(f'<section class="gear-pair" id="{slug}">{"".join(panels)}</section>')
    return (navigation([f'<a href="{URL}">← 装备目录</a>', *links], '对照项目')
            + ''.join(sections) + navigation(['<a href="/tas/characters/compare/">角色造型对照 →</a>'], '延伸阅读'))


def publish(add, packet, episodes, people, places, cards, frames, backlinks):
    items = packet['items']
    pictures = illustrations(packet['assets'], frames)
    add(URL, TITLE, 'Vehicles & equipment', '从驶出蝙蝠洞的第一束车灯，到警局楼顶的蝙蝠信号，沿着装备重看哥谭的夜巡。',
        directory(items, pictures, people, episodes), ['装备库', '武器', '载具', *[r['title'] for r in items.values()]], 'equipment')
    add(COMPARE, '装备造型对照', 'BTAS × TNBA / Design studies',
        '车头的弧线变成尖角，胸徽褪去一圈明黄。并排细看两部动画里的载具与战衣。',
        comparisons(items, pictures), [TITLE, '载具对照', 'BTAS', 'TNBA'], 'equipment')
    by_episode = defaultdict(list)
    for slug, row in items.items():
        for key in row['episodes']:
            by_episode[key].append(slug)

    for slug, row in items.items():
        path = URL + slug + '/'
        entries = [(key, row['episodes'][key]) for key in episodes if key in row['episodes']]
        for key, _ in entries:
            backlinks[key].append(bill_link('equipment', slug, row['title']))
        links = [bill_link('characters', k, people[k]['title']) for k in row['characters']]
        links += [bill_link('gotham', k, places[k]['title']) for k in row['places']]
        if 'related' in row:
            other = row['related']
            links.append(bill_link('equipment', other, items[other]['title']))
        jumps = [f'<a href="{URL}">← 装备目录</a>']
        comparison = slug if 'compare' in row else row.get('related')
        if comparison:
            jumps.append(f'<a href="{COMPARE}#{comparison}">BTAS × TNBA 造型对照</a>')
        plates = [figure(pictures[k]) for k in row['images']]
        companion_rows = []
        for key, _ in entries:
            others = [bill_link('equipment', other, items[other]['title'])
                      for other in by_episode[key] if other != slug]
            if others:
                companion_rows.append(f'<li><span>《{esc(episodes[key]["title"])}》</span>{"".join(others)}</li>')
        content = (f'<div class="gear-file">{plates[0]}<div>{navigation(jumps, "装备导航")}'
                   f'<h2>{esc(row["group"])}　/　{esc(row["title"])}</h2><p>{esc(row["note"])}</p>'
                   f'{navigation(links, "关联档案")}</div></div>'
                   f'<div class="gear-plates">{"".join(plates[1:])}</div>'
                   '<h2 class="atlas-sub">相关分集</h2>' + episode_list(entries, episodes, cards))
        if companion_rows:
            content += ('<h2 class="atlas-sub">同集装备</h2><ul class="gear-companions">'
                        + ''.join(companion_rows) + '</ul>')
        tags = [TITLE, *search_terms(row, people, episodes)]
        add(path, row['title'], row['original'], row['summary'], content, tags, 'equipment')
