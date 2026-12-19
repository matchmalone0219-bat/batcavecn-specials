"""Character portraits and curated screening orders for Dark Deco."""
import json
from collections import defaultdict

from artbook_pages import load as load_artbook, picture
from render_common import ROOT, esc, route, title_cards

SECTIONS = {
    "characters": ("角色档案", "Characters", "从人物的轮廓、声音和几次关键出场，读懂哥谭的常客。"),
    "programmes": ("主题放映单", "Screening programmes", "从一枚硬币、一场雪或一句旧日的承诺出发，沿着同一条线索重看哥谭。"),
}


def image(asset, alt=""):
    return (f'<img loading="lazy" src="/assets/media/{esc(asset["file"])}" '
            f'width="{asset["width"]}" height="{asset["height"]}" alt="{esc(alt)}">')


def bill_link(group, slug, title):
    return f'<a href="/tas/{group}/{slug}/">{esc(title)}</a>'


def navigation(links, label):
    return f'<nav class="bill-links" aria-label="{label}">{"".join(links)}</nav>'


def episode_list(entries, episodes, cards):
    rows = []
    for number, (slug, note) in enumerate(entries, 1):
        item = episodes[slug]
        rows.append(
            f'<li><a href="{route(item)}"><span class="bill-number">{number:02}</span>'
            f'{image(cards[slug])}<div><span class="label">{esc(item["series"])} · '
            f'{esc(item["guideNumber"])}</span><h3>{esc(item["title"])}</h3>'
            f'<span class="fine">{esc(item["original"])}</span>'
            f'<p>{esc(note or item["summary"])}</p></div></a></li>'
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


def build_bills(data, shell, bills):
    episodes = {e["id"]: e for e in data["episodes"] + data["tnbaEpisodes"]}
    frames = {a["id"]: a for a in json.loads((ROOT / "episode-media.json").read_text())["assets"]}
    cards = title_cards()
    plates = design_plates(bills["characters"])
    pages, records = {}, []
    backlinks = defaultdict(list)

    def publish(group, path, title, original, summary, tags, content):
        pages[path.strip('/') + '/index.html'] = shell(data, "tas", title, content, group)
        records.append(dict(title=title, original=original, summary=summary, tags=tags,
                            site="tas", status=SECTIONS[group][0], url=path))

    for group, (label, english, intro) in SECTIONS.items():
        base = f'/tas/{group}/'
        covers = []
        for number, (slug, item) in enumerate(bills[group].items(), 1):
            frame = frames[item["frame"]]
            title, original, summary = item["title"], item["original"], item["summary"]
            path = base + slug + '/'
            character = group == 'characters'
            entries = [(key, '') for key in item["episodes"]] if character else item["episodes"]
            subtitle = original if character else f'{len(entries)} 集 · {original}'
            covers.append(
                f'<a class="bill-cover" href="{path}">{image(frame)}<div>'
                f'<span class="label">{number:02} / {esc(subtitle)}</span>'
                f'<h2>{esc(title)}</h2><p>{esc(summary)}</p></div></a>'
            )
            body = (f'<section class="section bill"><a class="breadcrumb" href="{base}">{label}</a>'
                    f'<p class="label">{esc(original)}</p><h1>{esc(title)}</h1>'
                    f'<p class="lead">{esc(summary)}</p>')
            if character:
                tags = [*item["aliases"], item["voice"]]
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
            body += '<h2>代表分集</h2>' if character else '<h2>放映顺序</h2>'
            body += episode_list(entries, episodes, cards)
            other = "主题放映单" if character else "角色档案"
            body += f'<h2>{other}</h2>' + navigation(related, other) + '</section>'
            publish(group, path, title, original, summary, [label, *tags], body)

        index = (f'<section class="section bill"><a class="breadcrumb" href="/tas/catalog/">分集目录</a>'
                 f'<p class="label">DARK DECO / {english.upper()}</p><h1>{label}</h1>'
                 f'<p class="lead">{intro}</p><div class="bill-grid">{"".join(covers)}</div></section>')
        publish(group, base, label, english, intro, ["Dark Deco"], index)
    return pages, records, {key: navigation(links, "角色与放映单") for key, links in backlinks.items()}
