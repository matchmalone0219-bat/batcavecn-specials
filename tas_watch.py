"""Generate the public catalogue for the browser-local viewing log."""
import json

from render_common import ROOT, esc, route, title_cards, watch_actions, watch_meter
from tas_films import BASE as FILM_BASE, load_films

URL = '/tas/watch/'
TITLE = '我的观影'
INTRO = '把想看的故事放进收藏夹，记下看到哪里。观影记录只保存在当前浏览器，清除站点数据会一并删除。'


def caped_key(season, episode):
    return f'caped-{season}-{episode["number"]:02d}'


def caped_programme(season, episodes):
    rows = []
    for episode in episodes:
        key = caped_key(season, episode)
        title = episode['original']
        rows.append(
            f'<li id="{key}"><span class="label">{episode["number"]:02d}</span>'
            f'<div><strong>{esc(title)}</strong>{watch_actions(key, title)}</div></li>'
        )
    meter = watch_meter([caped_key(season, e) for e in episodes], '本季')
    return (f'{meter}<ol class="episode-register watch-caped" aria-label="披风斗士第{season}季">'
            + ''.join(rows) + '</ol>')


def library_groups(data):
    cards = title_cards()
    for series, name in [('BTAS', 'episodes'), ('TNBA', 'tnbaEpisodes')]:
        entries = sorted(data[name], key=lambda item: int(item['guideNumber']))
        yield series, [
            (e['id'], e['title'], f'{series} · {e["guideNumber"]}', route(e), cards[e['id']]['file'])
            for e in entries
        ]
    covers = {a["id"]: a["file"] for a in json.loads((ROOT / "media.json").read_text())["assets"]}
    films = []
    for film in load_films():
        key = film['id']
        covers.update({a['id']: a['file'] for a in film.get('images', [])})
        image = covers[film['cover']]
        films.append((key, film['title'], f'电影 · {film["year"]}', FILM_BASE + key + '/', image))
    yield '动画电影', films
    modern = data['capedCrusader']
    yield '披风斗士', [
        (caped_key(season, e), e['original'], f'披风斗士 · S{season} E{e["number"]:02d}',
         route(modern) + '#' + caped_key(season, e), '')
        for season, edition in enumerate(('episodes', 'season2Episodes'), 1) for e in modern[edition]
    ]


def library(data, shell):
    groups, rows = [], []
    for label, entries in library_groups(data):
        meter = watch_meter([e[0] for e in entries], label, '部' if label == '动画电影' else '集')
        groups.append(f'<button type="button" data-library-group="{label}" aria-pressed="false">{meter}</button>')
        for key, title, edition, href, image in entries:
            thumb = (f'<img src="/assets/media/{esc(image)}" alt="" loading="lazy" width="100" height="75">'
                     if image else '<i data-deco="spire" class="watch-spire"></i>')
            rows.append(
                f'<li data-library-row="{label}" hidden><a href="{href}">{thumb}'
                f'<span><small>{esc(edition)}</small><strong>{esc(title)}</strong></span></a>'
                + watch_actions(key, title) + '</li>'
            )
    filters = ''.join(
        f'<button type="button" data-library-status="{key}" aria-pressed="false">{name} <span></span></button>'
        for key, name in [('active', '在看'), ('favorites', '收藏夹'), ('done', '已观看'),
                          ('unseen', '未观看'), ('all', '全部')]
    )
    body = (
        '<section class="section watch-library"><a class="breadcrumb" href="/tas/catalog/">分集目录</a>'
        f'<p class="label">DARK DECO / WATCH JOURNAL</p><h1>{TITLE}</h1><p class="lead">{INTRO}</p>'
        '<noscript><p>启用 JavaScript 后即可在浏览器中保存和查看观影记录。</p></noscript>'
        '<div id="watch-library" hidden>'
        '<div class="watch-heading"><h2>观影进度</h2>'
        '<button type="button" data-library-group="" aria-pressed="true">全部作品</button></div>'
        f'<div class="watch-editions" role="group" aria-label="按系列筛选">{"".join(groups)}</div>'
        '<a id="watch-resume" href="/tas/catalog/" hidden></a>'
        f'<div class="watch-tabs" role="group" aria-label="按观影状态筛选">{filters}</div>'
        '<p id="watch-result" role="status"></p>'
        '<ol class="watch-rows">' + ''.join(rows) + '</ol></div>'
        '<nav class="bill-links" aria-label="浏览作品"><a href="/tas/catalog/">分集目录</a>'
        '<a href="/tas/programmes/">主题放映单</a><a href="/tas/archive/films/">动画电影</a>'
        '<a href="/tas/series/caped-crusader/">披风斗士</a></nav></section>'
    )
    return shell(data, 'tas', TITLE, body, 'watch'), dict(
        title=TITLE, original='Watch Journal', summary=INTRO, site='tas', status='观影记录',
        tags=['收藏夹', '我的收藏', '已观看', '未观看', '在看', '观影进度'], url=URL
    )
