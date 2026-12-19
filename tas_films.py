"""Feature programmes, film credits and linked Dark Deco character dossiers."""
import json

from artbook_pages import chapters as artbook_chapters, navigation as artbook_navigation
from render_common import ROOT, esc, paragraphs, external_link_icon, watch_actions

BASE = '/tas/archive/films/'


def load_films():
    return [json.loads((ROOT / name).read_text()) for name in
            ('phantasm.json', 'subzero.json', 'batwoman.json')]


def cover_files(films):
    covers = {a["id"]: a["file"] for a in json.loads((ROOT / "media.json").read_text())["assets"]}
    for film in films:
        covers.update({a['id']: a['file'] for a in film.get('images', [])})
    return covers


def composer(film):
    return next(row['value'] for row in film['facts'] if row['label'] == '配乐')


def film_tags(film):
    tags = ['动画电影', '电影配乐', film['release'], str(film['year']), composer(film), *film['tags']]
    for key, name, actor, _ in film['cast']:
        tags.extend([name, actor])
    return tags


def listing(films, images):
    cards = []
    for film in films:
        cover = images[film['cover']]
        cards.append(
            f'<article class="film-entry"><a class="film-card" href="{BASE}{film["id"]}/">'
            f'<img src="/assets/media/{esc(cover["file"])}" alt="" loading="lazy" '
            f'width="{cover["width"]}" height="{cover["height"]}">'
            f'<div><span class="label">{film["year"]} / {esc(film["release"])}</span>'
            f'<h2>{esc(film["title"])}</h2><span class="fine">{esc(film["original"])}</span>'
            f'<p>{esc(film["summary"])}</p><span class="film-credit">配乐　{esc(composer(film))}</span>'
            f'</div></a>{watch_actions(film["id"], film["title"])}</article>'
        )
    return '<div class="film-list">' + ''.join(cards) + '</div>'


def frame_notes(frames, images):
    panels = []
    for key, text in frames:
        asset = images[key]
        image = (f'<a href="/assets/media/{esc(asset["file"])}">'
                 f'<img src="/assets/media/{esc(asset["file"])}" loading="lazy" alt="{esc(asset["title"])}" '
                 f'width="{asset["width"]}" height="{asset["height"]}"></a>')
        credit = ''
        if asset.get('sourcePage'):
            credit = f'<a class="film-credit" href="{esc(asset["sourcePage"])}">{esc(asset["caption"])}</a>'
        panels.append(f'<figure>{image}<figcaption>{esc(text)}{credit}</figcaption></figure>')
    return '<div class="film-frames">' + ''.join(panels) + '</div>'


def cast_cards(film):
    cards = ''.join(
        f'<a href="/tas/characters/{slug}/"><strong>{esc(name)}</strong>'
        f'<span>{esc(actor)}</span><p>{esc(note)}</p></a>'
        for slug, name, actor, note in film['cast']
    )
    return ('<section id="cast"><h2>角色与原声演员</h2>'
            f'<nav class="film-cast" aria-label="角色档案">{cards}</nav></section>')


def detail(film, images, sources, notes, picture, record):
    url = BASE + film['id'] + '/'
    facts = ''.join(f'<div><dt>{esc(f["label"])}</dt><dd>{esc(f["value"])}</dd></div>'
                    for f in film['facts'])
    sections = film['sections']
    jumps = ''.join(f'<a href="#{s["id"]}">{esc(s["title"])}</a>' for s in sections)
    nav = (f'<nav class="chapter-nav" aria-label="电影章节"><a href="#facts">电影基础档案</a>{jumps}'
           f'{artbook_navigation(url)}<a href="#cast">角色与原声演员</a>'
           '<a href="#reading">关联阅读</a><a href="#references">资料来源</a>'
           f'<a href="/tas/timeline/#event-{film["id"]}">发行时间线</a></nav>')
    head = (f'<section class="film-facts" id="facts"><div>{picture(film["hero"])}'
            f'<p class="film-credit">{esc(film["heroCaption"])}</p></div>'
            f'<div><p class="label">{esc(film["original"])}</p><h2>电影基础档案</h2>'
            f'<dl class="archive-facts">{facts}</dl></div></section>')
    body = []
    for section in sections:
        text = paragraphs(section['body'])
        if section.get('frames'):
            text += frame_notes(section['frames'], images)
        for ref in section.get('notes', []):
            text += record(notes[ref], url)
        if section.get('containsSpoilers'):
            text = ('<details class="spoiler section-spoiler">'
                    '<summary>剧情与结局分析 · 含剧透，展开阅读</summary>' + text + '</details>')
        body.append(f'<section id="{section["id"]}"><h2>{esc(section["title"])}</h2>{text}</section>')

    reading = ''.join(f'<a class="route-card" href="{esc(link["url"])}"><h3>{esc(link["title"])}</h3></a>'
                      for link in film['readingLinks'])
    refs = list(film['sourceRefs'])
    for section in sections:
        refs.extend(section.get('sourceRefs', []))
    links = ''.join(f'<li><a href="{esc(s["url"])}">{esc(s["title"])}{external_link_icon()}</a></li>'
                    for s in (sources[k] for k in dict.fromkeys(refs)))
    return (watch_actions(film["id"], film["title"], detail=True) + nav + head + '<div class="archive-reading film-reading">' + ''.join(body) + '</div>'
            + artbook_chapters(url) + '<div class="archive-reading film-reading">' + cast_cards(film)
            + f'<section id="reading"><h2>关联阅读</h2>{reading}</section>'
            + f'<section id="references"><h2>资料来源</h2><ul>{links}</ul></section>'
            + f'<a class="film-return" href="{BASE}">返回动画电影</a></div>')
