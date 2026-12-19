"""Assemble page routes and the search index without writing output."""
import json

from render_common import ROOT, in_air_order, episode_credits, credit_terms, esc, route, cards, sources, tas_catalog, image_gallery
from site_layout import shell, SEARCH_OPTIONS
from content_pages import home, detail, caped_series
from arkham_ui import arkham_screen, arkham_catalog
from tas_pages import build_archive
import tas_watch
import tas_equipment
from tas_atlas import build_atlas
from tas_bills import build_bills, load_bills
from merchandise_pages import build_collectibles
from arkham_pages import build_arkham_archive
from arkham_interactions import build_interactions
from crossover_pages import build_crossover, redirect
from conroy_profile import media_assets as conroy_media_assets, finding_assets
from artbook_pages import finish as finish_artbooks


def gates(intro, compact=False):
    doors = (
        '<a class="gate gate-arkham" href="/arkham/"><img src="/assets/media/arkham-city-02.jpg" alt="" aria-hidden="true" loading="lazy"><div class="gate-copy"><p class="gate-label">PROTOCOL ARKHAM</p><h2>阿卡姆协议</h2><p>闯入孤岛上的疯人院，追查旧城区的阴谋，迎战全城暴动。在近身搏斗与致命谜题中扮演黑暗骑士。</p></div></a>'
        '<a class="gate gate-tas" href="/tas/"><img src="/assets/tas-home-title.jpg" alt="" aria-hidden="true" loading="lazy"><div class="gate-copy"><p class="gate-label">DARK DECO</p><h2>Dark Deco 动画档案</h2><p>黑卡纸上的光影奇迹：重温 1990 年代定义了黑暗骑士灵魂的经典单集与悲剧挽歌。</p></div></a>'
    )
    return f'<section class="gates{" is-compact" if compact else ""}"><div class="gates-intro">{intro}</div><div class="gates-doors">{doors}</div><p class="gates-shared"><a href="/#voices">两站共同档案 · 蝙蝠侠之声</a></p></section>'


def render_pages(data):
    data = {**data, **{key: in_air_order(data[key]) for key in ("episodes", "tnbaEpisodes")}}
    bills = load_bills()
    places = json.loads((ROOT / 'tas-gotham.json').read_text())
    gear = json.loads((ROOT / 'tas-equipment.json').read_text())
    gear_links = tas_equipment.related_links(gear['items'])
    pages, bill_records, bill_links = build_bills(data, shell, bills, places, gear_links)
    atlas_pages, atlas_records, atlas_links = build_atlas(data, shell, bills['characters'], places, gear, gear_links)
    pages.update(atlas_pages)
    credits = episode_credits(data, bills["characters"])
    for site in ("arkham", "tas"):
        info = data["sites"][site]
        pages[f"{site}/index.html"] = home(data, site)
        items = data["games"] if site == "arkham" else data["episodes"] + data["tnbaEpisodes"]
        detail_count = sum(e["status"] == "详情样板" for e in data["episodes"])
        tnba_count = sum(e["status"] == "详情样板" for e in data["tnbaEpisodes"])
        note = "按原作年份排列；移植与合集不计为新故事。" if site == "arkham" else f"BTAS · 85集，其中{detail_count}篇分集导读；TNBA · 24集，其中{tnba_count}篇分集导读。两个系列分别按首播日期编号。BTAS 第 001 集《猫与爪·上》于 1992 年 9 月 5 日首播。"
        pages[f"{site}/catalog/index.html"] = shell(data, site, "作品档案" if site == "arkham" else "分集目录", f'<section class="section"><p class="label">ARCHIVE INDEX</p><h1>{"作品档案" if site == "arkham" else "分集目录"}</h1><p class="lead">{note}</p>{tas_catalog(data, credits) if site == "tas" else chr(60) + 'div class="grid">' + cards(items, True) + '</div>'}</section>', "catalog")
        pages[f"{site}/sources/index.html"] = shell(data, site, "资料来源", f'<section class="section"><p class="label">{'<i data-arkham-icon="sources"></i>' if site == "arkham" else ""}SOURCES / EDITORIAL NOTES</p><h1>参考资料与文献出处</h1><p class="lead">收录官方发行公告、主创访谈实录与考据文献，提供系统化的查证索引。</p>{sources(data, {sid for i in items + [data["person"]] + ([data["capedCrusader"]] if site == "tas" else []) for sid in i["sources"]})}</section>', "sources")
        pages[f"{site}/gallery/index.html"] = shell(data, site, "图片资料", f'<section class="section"><p class="label">{'<i data-arkham-icon="gallery"></i>' if site == "arkham" else ""}IMAGE ARCHIVE</p><h1>图片资料</h1><p class="lead">按作品收录的高清截图、艺术设定原画与官方宣传图。</p>' + image_gallery(site) + '</section>', "gallery")
        search_placeholder, extra_scope = SEARCH_OPTIONS[site]
        pages[f"{site}/search/index.html"] = shell(data, site, "搜索档案", f'<section class="section"><p class="label">{'<i data-arkham-icon="search"></i>' if site == "arkham" else ""}SEARCH / {esc(info["english"])}</p><h1>{"检索机要档案。" if site == "arkham" else "检索动画档案。"}</h1><form id="search-form" class="search-form"><label for="query">集名、作品名、人物或主题</label><div><input id="query" name="q" type="search" placeholder="试试：{search_placeholder}"><button class="button">搜索</button></div><label for="scope">检索范围</label><select id="scope"><option value="{site}">当前专题＋共同人物</option>{extra_scope}</select></form><p id="search-count" role="status"></p><div id="search-results" class="grid routes"></div></section>', "search")
        for item in items:
            if item["status"] == "详情样板":
                links = (bill_links.get(item["id"], ""), atlas_links.get(item["id"], "")) if site == "tas" else ()
                pages[route(item).strip("/") + "/index.html"] = detail(data, item, *links)
    pages["tas/series/caped-crusader/index.html"] = caped_series(data)
    pages["arkham/menu/index.html"] = arkham_screen(data, True)
    pages["arkham/catalog/index.html"] = arkham_catalog(data)
    # The Conroy feature is shared; the old site addresses open it on their own reading route.
    for site in ("arkham", "tas"):
        pages[f"{site}/people/kevin-conroy/index.html"] = redirect("../../../", data["person"]["title"], "#kevin-conroy", f"?route={site}")
    home_lead = gates('<p class="label">BATCAVECN / SPECIAL ARCHIVES</p><h1>两座哥谭，<br>同一种夜色。</h1><p class="lead">一座由手绘胶片与爵士乐构筑，沉淀着 1990 年代黑色电影的人文绝响；另一座由暴雨与铁血代码浇灌，把你直接掷入无路可退的猎杀困局。</p>')
    pages["404.html"] = shell(data, "shared", "页面不在档案里", gates('<p class="label">404</p><h1>这一页不在档案里。</h1><p class="lead">地址可能已经变更，或输入有误。从这里重新进入。</p>', compact=True))
    pages["editor/index.html"] = shell(data, "shared", "编辑文案", '<section class="section editor"><p class="label">BATCAVECN / LOCAL EDITOR</p><h1>编辑文案</h1><p class="lead">选择条目，修改文字，预览后保存。页面样式单独保留；每次保存自动备份。</p><p id="editor-status" role="status">正在读取本地内容…</p><form id="editor-form"><label for="entry">选择页面或条目</label><select id="entry"></select><label for="field">选择文字字段</label><select id="field"></select><label for="text">正文</label><textarea id="text" rows="8" required></textarea><div class="editor-actions"><button class="button" type="submit">保存到本地文件</button><button type="button" id="reset-text">撤销未保存修改</button><a id="preview-link" href="/arkham/" target="_blank" rel="noopener">查看页面</a></div></form><section class="editor-preview"><h2>文字预览</h2><div id="text-preview"></div></section></section>')
    tas_pages, tas_records, tas_sources, tas_gallery, tas_images = build_archive(data, shell)
    pages.update(tas_pages)
    pages["tas/sources/index.html"] = pages["tas/sources/index.html"].replace("</main>", tas_sources + "</main>")
    pages["tas/gallery/index.html"] = pages["tas/gallery/index.html"].replace("</main>", '<div class="section">' + tas_gallery + "</div></main>")
    ark_pages, ark_records, ark_sources, ark_gallery, ark_images = build_arkham_archive(data, shell)
    pages.update(ark_pages)
    interactive_pages, interactive_records = build_interactions(data, shell)
    pages.update(interactive_pages)
    crossover_pages, crossover_records = build_crossover(data, shell, home_lead)
    pages.update(crossover_pages)
    pages["arkham/sources/index.html"] = pages["arkham/sources/index.html"].replace("</main>", ark_sources + "</main>")
    pages["arkham/gallery/index.html"] = pages["arkham/gallery/index.html"].replace("</main>", ark_gallery + "</main>")
    merch_pages, merch_records, merch_sources, merch_galleries, merch_images = build_collectibles(data, shell)
    pages.update(merch_pages)
    for site in ("arkham", "tas"):
        pages[f"{site}/sources/index.html"] = pages[f"{site}/sources/index.html"].replace("</main>", merch_sources[site] + "</main>")
        pages[f"{site}/gallery/index.html"] = pages[f"{site}/gallery/index.html"].replace("</main>", merch_galleries[site] + "</main>")
    index = [{"title": i["title"], "original": i["original"], "summary": i["summary"], "tags": credit_terms(i, credits[i["id"]]) if i["id"] in credits else i["tags"], "site": i["site"], "status": "作品档案" if i["site"] == "arkham" else ("系列档案" if i["id"] == "caped-crusader" else "分集导读" if i["status"] == "详情样板" else "分集条目"), "url": route(i)} for i in data["games"] + data["episodes"] + data["tnbaEpisodes"] + [data["capedCrusader"]]]
    index.append({"title": data["person"]["title"], "original": data["person"]["original"], "summary": data["person"]["intro"], "tags": ["蝙蝠侠之声", "Kevin Conroy", "共同演员"], "site": "shared", "status": "人物档案", "url": "/#kevin-conroy"})
    pages["tas/watch/index.html"], watch_record = tas_watch.library(data, shell)
    index.append(watch_record)
    index.extend(tas_records)
    index.extend(bill_records)
    index.extend(atlas_records)
    index.extend(merch_records)
    index.extend(ark_records)
    index.extend(interactive_records)
    index.extend(crossover_records)
    artbook_images = finish_artbooks(pages, index)
    return pages, index, list(gear['assets'].values()) + artbook_images + tas_images + merch_images + ark_images + conroy_media_assets() + finding_assets()
