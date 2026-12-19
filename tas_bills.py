"""Character portraits and curated screening orders for Dark Deco."""
import json
from collections import defaultdict

import tas_films
from artbook_pages import load as load_artbook, picture
from render_common import ROOT, appearance_ids, esc, route, title_cards, watch_actions, watch_meter

SECTIONS = {
    "characters": ("角色档案", "Characters", "从第一次亮相开始，沿着人物之间的交情与旧怨重看哥谭。"),
    "programmes": ("主题放映单", "Screening programmes", "从一枚硬币、一场雪或一句旧日的承诺出发，沿着同一条线索重看哥谭。"),
}


def image(asset, alt=""):
    return (f'<img loading="lazy" src="/assets/media/{esc(asset["file"])}" '
            f'width="{asset["width"]}" height="{asset["height"]}" alt="{esc(alt)}">')


def bill_link(group, slug, title):
    return f'<a href="/tas/{group}/{slug}/">{esc(title)}</a>'


def navigation(links, label):
    return f'<nav class="bill-links" aria-label="{label}">{"".join(links)}</nav>'


def episode_list(entries, episodes, cards, *, numbered=True):
    rows = []
    for number, (slug, note) in enumerate(entries, 1):
        item = episodes[slug]
        position = f'<span class="bill-number">{number:02}</span>' if numbered else ''
        rows.append(
            f'<li><a href="{route(item)}">{position}'
            f'{image(cards[slug])}<div><span class="label">{esc(item["series"])} · '
            f'{esc(item["airNumber"])}</span><h3>{esc(item["title"])}</h3>'
            f'<span class="fine">{esc(item["original"])}</span>'
            f'<p>{esc(note or item["summary"])}</p></div></a>'
            f'{watch_actions(slug, item["title"])}</li>'
        )
    return '<ol class="bill-order">' + ''.join(rows) + '</ol>'


def load_bills():
    return json.loads((ROOT / "tas-bills.json").read_text())


def design_plates(characters):
    """Reuse the artbook's attribution, chapter links and public illustrations."""
    wanted = {row["design"] for row in characters.values() if "design" in row}
    packet = load_artbook("tas")
    book = packet["book"]
    images = {row["id"]: row for row in packet["images"] if not row["spoiler"]}
    sources = {}
    for chapter in packet["chapters"] + packet["episodeAdditions"]:
        url = chapter["target"] + "#" + chapter["id"]
        for block in chapter["blocks"]:
            if not block["containsSpoilers"]:
                for key in block["imageIds"]:
                    sources[key] = (url, "制作图册 · " + block["title"])

    plates = {}
    for key in wanted:
        asset = images[key]
        if asset.get("portraitRole"):
            url = "/tas/archive/voices/#" + asset["portraitRole"]
            label = "查看配音档案"
        else:
            url, label = sources[key]
        credit = f'{book["title"]} ({book["year"]})'
        if asset["creator"]:
            credit += " · " + asset["creator"]
        plates[key] = (
            f'<h2>{esc(asset["kind"])}</h2><div class="bill-design">'
            f'{picture(asset)}<p class="fine">{esc(credit)}</p>'
            f'<a href="{esc(url)}">{esc(label)}</a></div>'
        )
    return plates


COMPARE = "/tas/characters/compare/"


def programme_picks(programmes):
    links = [bill_link("programmes", slug, row["title"])
             for slug, row in programmes.items() if row.get("featured")]
    if not links:
        return ""
    return ('<nav class="bill-links programme-picks" id="routes" aria-label="精选观影路线">'
            '<span class="label">精选观影路线</span>' + ''.join(links) + '</nav>')


def directory_controls(characters, studies):
    groups = ["蝙蝠家族", "哥谭警局", "经典反派", "亦敌亦友"]
    buttons = ['<button type="button" data-group="" aria-pressed="true">全部</button>']
    for group in groups:
        count = sum(row["category"] == group for row in characters.values())
        buttons.append(f'<button type="button" data-group="{group}" aria-pressed="false">'
                       f'{group} <small>{count}</small></button>')
    return (
        '<a class="study-entry" href="/tas/relationships/">角色关系图谱　→</a>'
        '<div class="role-tools"><form id="role-filter" hidden role="search" aria-label="角色档案">'
        '<div class="role-field"><input type="search" id="role-query" aria-label="搜索角色、别名或配音演员" '
        'placeholder="角色、别名或配音演员" autocomplete="off"><button type="reset">重置</button></div>'
        f'<div class="role-groups" role="group" aria-label="角色分类">{"".join(buttons)}</div></form>'
        f'<a class="study-ticket" href="{COMPARE}"><span>BTAS × TNBA</span>'
        f'<strong>角色造型对照</strong><small>{len(studies)} 组图稿与剧照　→</small></a></div>'
        '<p id="role-count" role="status" hidden></p>'
        '<p id="role-empty" hidden>没有匹配的角色。试试其他名字，或重置筛选。</p>'
    )


def role_context(characters, relationships):
    links = defaultdict(list)
    for a, b, note, _ in relationships:
        for here, there in [(a, b), (b, a)]:
            person = characters[there]
            links[here].append(
                f'<a href="/tas/characters/{there}/"><strong>{esc(person["title"])}</strong>'
                f'<span>{esc(note)}</span></a>'
            )
    return links


def appearances(item, episodes, cards):
    first = episode_list([(item["debut"], item.get("debutNote"))], episodes, cards)
    core = episode_list([(key, '') for key in item["episodes"]], episodes, cards)
    other = item.get("other", [])
    extra = ''
    if other:
        links = ''.join(
            f'<a href="{route(ep)}"><span>{esc(ep["series"])} · {esc(ep["airNumber"])}</span>'
            f'{esc(ep["title"])}</a>' for ep in (episodes[key] for key in other)
        )
        extra = (f'<details class="role-more"><summary>其他出场选集 · {len(other)} 集</summary>'
                 f'<div>{links}</div></details>')
    return (f'<h2 id="debut">首次登场</h2><p class="role-note">按首播日期</p>{first}'
            f'<h2 id="core">核心分集</h2>{core}{extra}')


def comparison_gallery(studies, characters, frames):
    packet = load_artbook("tas")
    images = {row["id"]: row for row in packet["images"] if not row["spoiler"]}
    book = packet["book"]

    def illustration(key):
        if key in frames:
            asset = frames[key]
            credit = f'<a href="{esc(asset["sourcePage"])}">{esc(asset["credit"])}</a>'
        else:
            asset = images[key]
            credit = esc(f'{book["title"]} ({book["year"]})')
            if asset['creator']:
                credit += ' · ' + esc(asset['creator'])
        return (f'<figure><a href="/assets/media/{esc(asset["file"])}">{image(asset, asset["alt"])}</a>'
                f'<figcaption>{esc(asset["alt"])}<br>{credit}</figcaption></figure>')

    nav, sheets = [], []
    keys = list(studies)
    for index, (slug, row) in enumerate(studies.items()):
        role = characters[slug]
        title = esc(role["title"])
        nav.append(f'<a href="#{slug}">{title}</a>')
        art = ''.join(illustration(key) for key in row["images"])
        notes = ''.join(f'<div><h3>{edition.upper()}</h3><p>{esc(row[edition])}</p></div>'
                        for edition in ("btas", "tnba"))
        extra = (f'<details class="nightwing-sheet"><summary>夜翼 · 转身模型</summary>'
                 f'{illustration(row["extra"])}</details>') if "extra" in row else ""
        previous, following = keys[index - 1], keys[(index + 1) % len(keys)]
        sheets.append(
            f'<article class="study" id="{slug}" tabindex="-1">'
            f'<div class="study-head"><span>{index+1:02} / {len(keys):02}</span>'
            f'<h2>{title}</h2><p>{esc(row["heading"])}</p></div>'
            f'<div class="study-art">{art}</div><div class="study-notes">{notes}</div>{extra}'
            f'<div class="study-cast">配音　{esc(role["voice"])}'
            f'<p>{esc(row["voiceNote"])}</p></div>'
            f'<nav class="study-turn" aria-label="{title}图页导航">'
            f'<a href="#{previous}">‹ {esc(characters[previous]["title"])}</a>'
            f'<a href="/tas/characters/{slug}/">{title}档案</a>'
            f'<a href="#{following}">{esc(characters[following]["title"])} ›</a></nav></article>'
        )
    return (f'<nav class="study-index" aria-label="按角色查看造型">{"".join(nav)}</nav>'
            + ''.join(sheets))


def build_bills(data, shell, bills, places, gear_links):
    episodes = {e["id"]: e for e in data["episodes"] + data["tnbaEpisodes"]}
    frames = {a["id"]: a for a in json.loads((ROOT / "episode-media.json").read_text())["assets"]}
    cards = title_cards()
    characters = bills["characters"]
    plates = design_plates(characters)
    archive = json.loads((ROOT / "tas-characters.json").read_text())
    studies = archive["comparisons"]
    connections = role_context(characters, archive["relationships"])
    film_links = defaultdict(list)
    for film in tas_films.load_films():
        for key, name, _, _ in film["cast"]:
            film_links[key].append(
                f'<a href="{tas_films.BASE}{film["id"]}/#cast">{film["year"]} · {esc(film["title"])}'
                f' · {esc(name)}</a>'
            )
    pages, records = {}, []
    backlinks = defaultdict(list)

    def publish(group, path, title, original, summary, tags, content):
        pages[path.strip('/') + '/index.html'] = shell(data, "tas", title, content, group)
        records.append(dict(title=title, original=original, summary=summary, tags=tags,
                            site="tas", status=SECTIONS[group][0], url=path))

    heading = "BTAS 与 TNBA 角色造型对照"
    intro = "从蝙蝠侠胸前的徽记到稻草人的帽檐，沿着模型纸、分镜与动画剧照，追踪两代哥谭的线条与色彩。"
    gallery = ('<section class="section bill study-book"><a class="breadcrumb" href="/tas/characters/">角色档案</a>'
               f'<p class="label">BTAS × TNBA / MODEL SHEETS</p><h1>角色造型对照</h1><p class="lead">{intro}</p>'
               + comparison_gallery(studies, characters, frames) + '</section>')
    publish("characters", COMPARE, heading, "BTAS / TNBA Character Designs", intro,
            ["造型对照", "角色设计", *[characters[k]["title"] for k in studies]], gallery)

    for group, (label, english, intro) in SECTIONS.items():
        base = f'/tas/{group}/'
        covers = []
        for number, (slug, item) in enumerate(bills[group].items(), 1):
            frame = frames[item["frame"]]
            title, original, summary = item["title"], item["original"], item["summary"]
            path = base + slug + '/'
            character = group == 'characters'
            entries = [(key, '') for key in appearance_ids(item)] if character else item["episodes"]
            subtitle = original if character else f'{len(entries)} 集 · {original}'
            attrs = ''
            if character:
                category = item["category"]
                terms = ' '.join([title, original, *item["aliases"], item["voice"]])
                attrs = f' data-category="{esc(category)}" data-terms="{esc(terms)}"'
                edition = '<small>BTAS × TNBA</small>' if slug in studies else ''
                badge = f'<span class="role-badge">{esc(category)}{edition}</span>'
            else:
                badge = watch_meter([key for key, _ in entries], '已观看')
            covers.append(
                f'<a class="bill-cover" href="{path}"{attrs}>{image(frame)}<div>{badge}'
                f'<span class="label">{number:02} / {esc(subtitle)}</span>'
                f'<h2>{esc(title)}</h2><p>{esc(summary)}</p></div></a>'
            )
            body = (f'<section class="section bill"><a class="breadcrumb" href="{base}">{label}</a>'
                    f'<p class="label">{esc(original)}</p><h1>{esc(title)}</h1>'
                    f'<p class="lead">{esc(summary)}</p>')
            if character:
                tags = [*item["aliases"], item["voice"], category]
                if slug in studies:
                    body += (f'<a class="study-entry" href="{COMPARE}#{slug}">'
                             f'BTAS × TNBA　造型对照 · {esc(studies[slug]["heading"])}　→</a>')
                related = [bill_link("programmes", key, p["title"])
                           for key, p in bills["programmes"].items() if slug in p["characters"]]
                body += (
                    f'<div class="bill-portrait"><figure>{image(frame, frame["alt"])}'
                    f'<figcaption><a href="{esc(frame["sourcePage"])}">{esc(frame["credit"])}</a>'
                    f'</figcaption></figure><div><h2>银幕形象</h2><p>{esc(item["portrait"])}</p>'
                    f'<h2>声音</h2><p class="bill-voice">{esc(item["voice"])}</p>'
                    f'<p>{esc(item["sound"])}</p></div></div>'
                )
                if "design" in item:
                    body += plates[item["design"]]
            else:
                names = {key: bills["characters"][key]["title"] for key in item["characters"]}
                related = [bill_link("characters", key, name) for key, name in names.items()]
                tags = list(names.values())
            for pos, (episode, _) in enumerate(entries, 1):
                tags.append(episodes[episode]["title"])
                caption = f'{label} · {title}' if character else f'{title} · 第 {pos} / {len(entries)} 场'
                backlinks[episode].append(bill_link(group, slug, caption))
            if character:
                visits = [f'<a href="/tas/gotham/{key}/">{esc(place["title"])}</a>'
                          for key, place in places.items() if slug in place["characters"]]
                debut = f'<a href="/tas/timeline/#event-{item["debut"]}">初登场时间线</a>'
                body += navigation([f'<a href="/tas/relationships/#{slug}">角色关系图谱</a>', debut, *visits],
                                   "人物关系与地标")
                if slug in gear_links:
                    body += '<h2>相关装备</h2>' + gear_links[slug]
                body += appearances(item, episodes, cards)
                if slug in film_links:
                    body += '<h2>动画电影</h2>' + navigation(film_links[slug], "动画电影")
                body += ('<h2>关联人物</h2><nav class="role-links" aria-label="关联人物">'
                         + ''.join(connections[slug]) + '</nav>')
            else:
                body += watch_meter([key for key, _ in entries], '本单进度')
                body += '<h2>放映顺序</h2>' + episode_list(entries, episodes, cards)
            other = "主题放映单" if character else "角色档案"
            body += f'<h2>{other}</h2>' + navigation(related, other) + '</section>'
            publish(group, path, title, original, summary, [label, *tags], body)

        controls = (directory_controls(characters, studies) if group == "characters"
                    else programme_picks(bills["programmes"]))
        index = (f'<section class="section bill"><a class="breadcrumb" href="/tas/catalog/">分集目录</a>'
                 f'<p class="label">DARK DECO / {english.upper()}</p><h1>{label}</h1>'
                 f'<p class="lead">{intro}</p>{controls}<div class="bill-grid">{"".join(covers)}</div></section>')
        publish(group, base, label, english, intro, ["Dark Deco"], index)
    return pages, records, {key: navigation(links, "角色与放映单") for key, links in backlinks.items()}
