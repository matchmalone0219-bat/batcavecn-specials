"""Dark Deco equipment catalogue, screen comparisons and scene indexes."""
from collections import defaultdict

import tas_opening
from artbook_pages import load as load_book
from render_common import esc, route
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


def figure(asset, caption=None):
    return (f'<figure><a href="/assets/media/{esc(asset["file"])}">{image(asset, asset["alt"])}</a>'
            f'<figcaption>{esc(caption or asset["alt"])}<br><a href="{esc(asset["sourcePage"])}">'
            f'{esc(asset["credit"])}</a></figcaption></figure>')


def search_terms(row, people, members):
    terms = [row['group'], *row['aliases']]
    # The combined Robin / Nightwing profile spans three distinct identities.
    profiles = {members[member]['character'] for member in row.get('members', {})}
    for key in row['characters']:
        if key in profiles:
            continue
        person = people[key]
        terms.extend([person['title'], person['original']])
    return terms


def episode_terms(episode):
    return [episode['title'], episode['original'], f'{episode["series"]} {episode["airNumber"]}']


def scene_link(key, slug, row, members):
    roles = [role for role, keys in row.get('members', {}).items() if key in keys]
    names = [name for role in roles for name in members[role]['names']]
    return (f'<a href="{URL}{slug}/" data-gear="{slug}" data-members="{" ".join(roles)}" '
            f'data-names="{esc(" ".join(names))}">{esc(row["title"])}</a>')


def episode_shelf(episodes, by_episode, items, cards, members):
    rows = []
    for key, episode in episodes.items():
        if key not in by_episode:
            continue
        links = ''.join(scene_link(key, slug, items[slug], members) for slug in by_episode[key])
        rows.append(
            f'<li data-scene="{esc(" ".join(episode_terms(episode)))}">'
            f'<a class="gear-scene" href="{route(episode)}">{image(cards[key])}'
            f'<div><span class="label">{episode["series"]} · {episode["airNumber"]}</span>'
            f'<h2>{esc(episode["title"])}</h2><span>{esc(episode["original"])}</span></div></a>'
            f'<div class="gear-in-scene">{links}</div></li>')
    return f'<ol class="gear-reel" hidden>{"".join(rows)}</ol>'


def cave(stations, items, pictures):
    """Use the same credited plates and canonical URLs as the full dossiers."""
    pins, tabs, shelves, files = [], [], [], []
    for index, station in enumerate(stations, 1):
        key, name = station['id'], esc(station['title'])
        x, y = station['point']
        pins.append(
            f'<button type="button" class="cave-pin" data-zone="{key}" style="left:{x}%;top:{y}%">'
            f'<i aria-hidden="true"></i><span>{index:02}　{name}</span></button>')
        tabs.append(
            f'<button type="button" data-zone="{key}" aria-pressed="false">'
            f'<span>{name}</span><small></small></button>')
        labels = []
        for slug in station['items']:
            row = items[slug]
            labels.append(f'<button type="button" data-pick="{slug}">{esc(row["title"])}</button>')
            plates = ''.join(figure(pictures[image_id]) for image_id in row['images'])
            target = slug if 'compare' in row else row.get('related')
            compare = f'<a href="{COMPARE}#{target}">造型对照 →</a>' if target else ''
            files.append(
                f'<article hidden data-file="{slug}" data-station="{key}">'
                f'<div class="cave-plates">{plates}</div><div class="cave-note">'
                f'<small>{esc(row["original"])}</small><h3>{esc(row["title"])}</h3>'
                f'<p>{esc(row["summary"])}</p>'
                f'<a href="{URL}{slug}/">完整档案 · {len(row["episodes"])} 集 →</a>{compare}</div></article>')
        shelves.append(f'<div hidden data-shelf="{key}" role="group" aria-label="{name}">{"".join(labels)}</div>')
    return (
        '<section id="gear-cave" hidden aria-label="探索蝙蝠洞">'
        '<div class="cave-head"><h2>探索蝙蝠洞</h2>'
        '<span class="cave-progress"></span>'
        '<button type="button" class="cave-mode" aria-expanded="true" aria-controls="cave-stage">装备目录 ↓</button></div>'
        '<div id="cave-stage"><div class="cave-map">'
        '<div class="cave-pan"><div class="cave-world">'
        '<img src="/assets/tas-cave.svg" width="1600" height="640" draggable="false" '
        'alt="蝙蝠洞分区示意图，左侧为车库与机库，中央为工作台，右侧为控制台和战衣柜">'
        + ''.join(pins) + '</div></div>'
        '<div class="cave-caption"><span>韦恩庄园地下　/　分区示意图</span>'
        '<span class="cave-hint">点选分区调阅装备</span>'
        '<button type="button" class="cave-zoom" aria-pressed="false">放大 ⊕</button></div></div>'
        '<div class="cave-reader" hidden><div class="cave-top">'
        '<button type="button" class="cave-back">← 蝙蝠洞</button>'
        '<span aria-live="polite"></span>'
        '<button type="button" data-step="-1" aria-label="上一件装备">‹</button>'
        '<button type="button" data-step="1" aria-label="下一件装备">›</button></div>'
        '<div class="cave-desk"><div class="cave-shelves">' + ''.join(shelves) + '</div>'
        + ''.join(files) +
        '<div class="cave-controls"><button type="button" data-frame="-1">← 上一图</button>'
        '<span aria-live="polite"></span><button type="button" data-frame="1">下一图 →</button></div>'
        '</div></div>'
        '<div class="cave-tabs" role="group" aria-label="切换分区">' + ''.join(tabs) + '</div>'
        '</div></section>')


def directory(items, pictures, people, episodes, by_episode, title_cards, members):
    options = ''.join(f'<option value="{role}">{esc(record["label"])}</option>'
                      for role, record in members.items())
    groups = dict.fromkeys(row['group'] for row in items.values())
    buttons = ''.join(f'<button type="button" data-group="{name}" aria-pressed="false">{name}</button>'
                      for name in groups)
    cards = []
    for slug, row in items.items():
        terms = [row['title'], row['original'], *search_terms(row, people, members)]
        cards.append(
            f'<a class="gear-card" href="{URL}{slug}/" data-gear="{slug}" data-kind="{esc(row["group"])}" '
            f'data-terms="{esc(" ".join(terms))}">{image(pictures[row["images"][0]])}'
            f'<div><span>{esc(row["group"])}　/　{esc(row["original"])}</span>'
            f'<h2>{esc(row["title"])}</h2><p>{esc(row["summary"])}</p></div></a>')
    return (
        '<div id="gear-index"><div class="gear-bar">'
        '<div class="atlas-tools" hidden role="group" aria-label="浏览方式">'
        '<button type="button" data-view="items" aria-pressed="true">按装备</button>'
        '<button type="button" data-view="episodes" aria-pressed="false">按分集</button>'
        '<span role="status"></span></div>'
        f'<a class="gear-compare-link" href="{COMPARE}">BTAS × TNBA　造型对照 →</a></div>'
        '<div class="atlas-tools gear-filters" hidden role="search" aria-label="查找装备">'
        f'<button type="button" data-group="" aria-pressed="true">全部</button>{buttons}'
        f'<select aria-label="按搭档筛选"><option value="">全部搭档</option>{options}</select>'
        '<input type="search" aria-label="装备、角色或集名" placeholder="装备、角色、集名或首播编号"></div>'
        '<p hidden id="gear-empty">没有匹配的装备。<button type="button">重置筛选</button></p>'
        f'<div class="gear-grid">{"".join(cards)}</div>'
        + episode_shelf(episodes, by_episode, items, title_cards, members) + '</div>'
        '<p class="atlas-credit">剧照与分镜　DC / Warner Bros. · The World’s Finest · Batman Animated</p>')


def design_history(row, pictures):
    if 'evolution' not in row:
        return ''
    stages = ''.join(f'<li><h3>{esc(title)}</h3>{figure(pictures[key], note)}</li>'
                     for title, key, note in row['evolution'])
    return ('<section id="evolution"><h2 class="atlas-sub">蝙蝠车造型沿革</h2>'
            f'<ol class="gear-history">{stages}</ol></section>')


def comparisons(items, pictures):
    links, sections = [], []
    for slug, row in items.items():
        if 'compare' not in row:
            continue
        links.append(f'<a href="#{slug}">{esc(row["title"])}</a>')
        panels = []
        for series in ('btas', 'tnba'):
            key, note = row['compare'][series]
            target = row.get('related', slug) if series == 'tnba' else slug
            panels.append(f'<div><h3>{series.upper()}　{bill_link("equipment", target, items[target]["title"])}</h3>'
                          f'{figure(pictures[key])}<p>{esc(note)}</p></div>')
        sections.append(f'<section class="gear-pair" id="{slug}">{"".join(panels)}</section>')
    return (navigation([f'<a href="{URL}">← 装备目录</a>', *links], '对照项目')
            + ''.join(sections) + navigation(['<a href="/tas/characters/compare/">角色造型对照 →</a>'], '延伸阅读'))


def publish(add, packet, episodes, people, places, cards, frames, backlinks):
    items = packet['items']
    members = packet['members']
    pictures = illustrations(packet['assets'], frames)
    by_episode = defaultdict(list)
    for slug, row in items.items():
        for key in row['episodes']:
            by_episode[key].append(slug)
    components = defaultdict(list)
    for slug, row in items.items():
        for vehicle in row.get('vehicles', []):
            components[vehicle].append(slug)
        if 'successor' in row:
            components[row['successor']].append(slug)

    add(URL, TITLE, 'Vehicles & equipment', '沿蝙蝠洞的栈桥走进车库、机库与工作台，翻看战衣、载具和随身工具的设计图与出场镜头。',
        cave(packet['stations'], items, pictures)
        + directory(items, pictures, people, episodes, by_episode, cards, members),
        ['探索蝙蝠洞', '装备库', '武器', '载具', *[r['title'] for r in items.values()]], 'equipment')
    add(COMPARE, '装备造型对照', 'BTAS × TNBA / Design studies',
        '车头的弧线变成尖角，胸徽褪去一圈明黄。并排细看两部动画里的载具与战衣。',
        comparisons(items, pictures), [TITLE, '载具对照', 'BTAS', 'TNBA'], 'equipment')

    for slug, row in items.items():
        path = URL + slug + '/'
        entries = [(key, row['episodes'][key]) for key in episodes if key in row['episodes']]
        for key, _ in entries:
            backlinks[key].append(bill_link('equipment', slug, row['title']))
        links = []
        roles = [members[role] for role in row.get('members', {})]
        for key in row['characters']:
            labels = [role['label'] for role in roles if role['character'] == key]
            links.append(bill_link('characters', key, '、'.join(labels) or people[key]['title']))
        links += [bill_link('gotham', k, places[k]['title']) for k in row['places']]
        for vehicle in row.get('vehicles', []):
            links.append(bill_link('equipment', vehicle, items[vehicle]['title']))
        if 'successor' in row:
            links.append(f'<a href="{URL}{row["successor"]}/#evolution">蝙蝠车造型沿革</a>')
        if 'related' in row:
            other = row['related']
            links.append(bill_link('equipment', other, items[other]['title']))
        jumps = [f'<a href="{URL}">← 装备目录</a>']
        jumps.append(f'<a href="{URL}?inspect={slug}">在蝙蝠洞查看</a>')
        for role in row.get('members', {}):
            jumps.append(f'<a href="{URL}?member={role}">{esc(members[role]["label"])}相关装备</a>')
        if 'evolution' in row:
            jumps.append('<a href="#evolution">造型沿革</a>')
        comparison = slug if 'compare' in row else row.get('related')
        if comparison:
            jumps.append(f'<a href="{COMPARE}#{comparison}">BTAS × TNBA 造型对照</a>')
        plates = [figure(pictures[k]) for k in row['images']]
        parts = ''
        if slug in components:
            parts = ('<nav class="gear-parts" aria-label="相关装备">' + ''.join(
                f'<a href="{URL}{child}/">{image(pictures[items[child]["images"][0]])}'
                f'<span>{esc(items[child]["title"])} →</span></a>'
                for child in components[slug]) + '</nav>')
        companion_rows = []
        for key, _ in entries:
            others = [bill_link('equipment', other, items[other]['title'])
                      for other in by_episode[key] if other != slug]
            if others:
                companion_rows.append(f'<li><span>《{esc(episodes[key]["title"])}》</span>{"".join(others)}</li>')
        content = (f'<div class="gear-file" data-dossier="{slug}">{plates[0]}<div>{navigation(jumps, "装备导航")}'
                   f'<h2>{esc(row["group"])}　/　{esc(row["title"])}</h2><p>{esc(row["note"])}</p>'
                   f'{navigation(links, "关联档案")}</div></div>'
                   f'<div class="gear-plates">{"".join(plates[1:])}</div>'
                   + parts + design_history(row, pictures)
                   + '<h2 class="atlas-sub">相关分集</h2>' + episode_list(entries, episodes, cards, numbered=False))
        if companion_rows:
            content += ('<h2 class="atlas-sub">同集装备</h2><ul class="gear-companions">'
                        + ''.join(companion_rows) + '</ul>')
        tags = [TITLE, *search_terms(row, people, members)]
        for role in roles:
            tags.extend(role['names'])
        for key, _ in entries:
            tags.extend([episodes[key]['title'], episodes[key]['original']])
        add(path, row['title'], row['original'], row['summary'], content, tags, 'equipment')
