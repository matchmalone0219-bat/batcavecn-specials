"""Render the sourced TAS research packets as archive reading pages."""
import html
import json
from pathlib import Path
from render_common import paragraphs, external_link_icon
from artbook_pages import chapters as artbook_chapters, navigation as artbook_navigation, role_visual, production_preview as artbook_preview
import tas_films
from tas_opening import render as opening_table, search_record as opening_record

ROOT = Path(__file__).resolve().parent
SECTIONS = [
    ('production', '制作与美术', '角色设定稿、分镜台本、黑卡纸绘制片头与未制作剧目档案。'),
    ('voices', '角色与声音', '十五组核心角色与英语原版配音，重现全员现场同棚合录传统。'),
    ('films', '动画电影', '从《幽灵的面具》到《蝙蝠女侠之谜》，走进三部长片的制作现场，听见哥谭的三种声音。'),
    ('publications', '漫画与出版', '衍生漫画、动画分集改编与全彩合集书目版本分类考据。'),
    ('music', '配乐档案', '暗夜交响：雪莉·沃克管弦配乐、经典片头主题与厂牌唱片收录署名。'),
    ('history', '创作与延续', 'Dark Deco美学起源、角色演化史与精神续作深度档案。'),
]
LABELS = {'officialYears':'系列年份','catalogEpisodes':'基础目录集数','executiveProducers':'执行制片','producers':'制片','combinedBluRayTVEpisodes':'合辑电视集数','year':'原作年份','director':'导演','writersAsListedByDC':'DC列名（岗位未区分）','writers':'编剧／作者','cast':'配音演员列名','editionOnSale':'本版上架日','pages':'页数','artist':'画师','otherContents':'其他收录','collects':'合集收录','announcementWriters':'公告作者','announcementArtist':'公告画师','originalPlanIssues':'最初计划期数','artistsAsCollected':'合集画师列名','isbn':'ISBN','creditedAuthor':'出版方作者列名','creditedIllustrators':'出版方画师列名','publisherCollection':'出版方收录说明','sku':'发行编号','discs':'碟数','historicalEditionUnits':'历史限量数量','linerNotesPages':'册子页数','linerNotesWriter':'册子作者','producer':'唱片制片','mastering':'母带制作','approach':'创作视角'}


def esc(v):
    return html.escape(str(v), quote=True)


def load():
    return [json.loads((ROOT / f).read_text()) for f in ('tas-research.json', 'tas-production-research.json')]


def production_preview():
    return artbook_preview()


# Each archive room is a numbered screening hall on the lobby directory.
HALLS = {
    'production': ('PRODUCTION', 'tas-production-on-leather-wings-storyboard.png', 1512, 918, 'On Leather Wings分镜台本页'),
    'voices': ('CAST & VOICES', 'tas-research-harley-tas.jpg', 900, 682, '哈莉与小丑的动画画面'),
    'films': ('FEATURE FILMS', 'mask-of-phantasm.jpg', 800, 619, '《幽灵的面具》中的蝙蝠侠与布鲁斯'),
    'publications': ('COMICS & PRINT', 'tas-research-adventures-omnibus.jpg', 298, 450, 'The Batman Adventures Omnibus封面'),
    'music': ('SCORE', None, 0, 0, ''),
    'history': ('LEGACY', 'caped-timm-marquee.jpg', 1200, 400, '《披风斗士》系列美术宣传图'),
}


def hall(number, slug, title, text):
    english, file, width, height, alt = HALLS[slug]
    poster = f'<img src="/assets/media/{esc(file)}" width="{width}" height="{height}" alt="{esc(alt)}" loading="lazy">' if file else '<i data-deco="spire" class="hall-mark"></i>'
    return f'<a class="screening-hall hall-{slug}" href="/tas/archive/{slug}/"><div class="hall-poster">{poster}</div><div class="hall-copy"><p class="hall-number"><span>{number:02d}</span>号厅 · {english}</p><h2>{title}</h2><p>{text}</p></div></a>'


def build_archive(data, shell):
    first, second = load()
    sources = {s['id']:s for p in (first,second) for s in p['sources']}
    images = {i['id']:i for p in (first,second) for i in p['images']}
    films = tas_films.load_films()
    for film in films:
        sources.update({s['id']: s for s in film.get('sources', [])})
        images.update({i['id']: i for i in film.get('images', [])})
    records, pages = [], {}

    def picture(id, folio=False):
        i=images[id]; title=i.get('title',i.get('caption',''))
        thumb=' archive-thumbnail' if i['width']<400 else ''
        return f'<figure class="archive-image{thumb}{" folio-sheet" if folio else ""}"><a href="/assets/media/{esc(i["file"])}"><img src="/assets/media/{esc(i["file"])}" width="{i["width"]}" height="{i["height"]}" alt="{esc(title)}" loading="lazy"></a></figure>'

    def record(item,base,tag='档案注释',image_id=None):
        title=item['title']; text=item['text']
        records.append(dict(title=title,original=title,summary=text,tags=[tag],site='tas',status=tag,url=base+'#'+item['id']))
        return f'<article class="archive-entry" id="{esc(item["id"])}"><p class="label">{esc(tag)}</p><h2>{esc(title)}</h2><p>{esc(text)}</p>{picture(image_id, base == "/tas/archive/production/") if image_id else ""}</article>'

    def facts(item):
        return '<dl class="archive-facts">'+''.join(f'<div><dt>{esc(LABELS[k])}</dt><dd>{esc("、".join(map(str,v)) if isinstance(v,list) else v)}</dd></div>' for k,v in item['facts'].items())+'</dl>'

    def work(item,base,image_id=None):
        records.append(dict(title=item['title'],original=item['title'],summary=item['relationship'],tags=[item['kind']],site='tas',status='作品／版本书目',url=base+'#'+item['id']))
        return f'<article class="archive-entry" id="{esc(item["id"])}"><p class="label">{esc(item["kind"])}</p><h2>{esc(item["title"])}</h2><p>{esc(item["relationship"])}</p>{picture(image_id) if image_id else ""}{facts(item)}</article>'

    def page(slug,title,intro,content):
        base='/tas/archive/'+(slug+'/' if slug else '')
        nav='<nav class="archive-nav" aria-label="档案馆分类">'+''.join(f'<a href="/tas/archive/{s}/" {"aria-current=page" if s==slug else ""}>{t}</a>' for s,t,_ in SECTIONS)+'</nav>'
        heading=esc(title).replace('幕后光影：Dark Deco 动画档案', '幕后光影：<br class="archive-title-break">Dark Deco 动画档案')
        breadcrumb = '<a class="breadcrumb" href="/tas/archive/">TAS档案馆</a>' if slug else ''
        is_movie = slug.startswith('films/')
        if is_movie:
            breadcrumb = '<a class="breadcrumb" href="/tas/archive/films/">动画电影</a>'
        artbook_toc = '' if is_movie else artbook_navigation(base)
        chapters = '' if is_movie else artbook_chapters(base)
        if slug == 'production':
            artbook_toc = '<a href="#opening-edit">片头剪辑台 · 分镜互动</a>' + artbook_toc
        chapter_nav = '<nav class="chapter-nav" aria-label="设计与制作章节">' + artbook_toc + '</nav>' if artbook_toc else ''
        interactive = opening_table() if slug == 'production' else ''
        body=f'<section class="section archive-room">{breadcrumb}<div class="archive-heading"><p class="label">DARK DECO / 档案馆</p><h1>{heading}</h1><p class="lead">{esc(intro)}</p></div>{nav}{interactive}{chapter_nav}{chapters}{content}</section>'
        pages[base.strip('/')+'/index.html']=shell(data,'tas',title,body,'archive')
        records.append(dict(title=title,original='Dark Deco / Archive',summary=intro,tags=['资料站','档案馆'],site='tas',status='专题档案',url=base))

    lead=picture('image-1')
    cards='<nav class="screening-halls" aria-label="档案馆分区">'+''.join(hall(n,s,t,d) for n,(s,t,d) in enumerate(SECTIONS,1))+'</nav>'
    page('','幕后光影：Dark Deco 动画档案','美术手稿、配音访谈与发行资料，记录了这部动画系列的制作过程。',f'<div class="archive-opening"><div><h2>黑卡纸上的光影，<br>定格暗夜传奇的起点。</h2><p>在纯黑卡纸上起稿，用好莱坞黑色电影的语法重构超级英雄动画。这里收录角色模型纸、分镜台本、主创访谈与经典衍生文献，还原 Dark Deco 黄金时代的艺术巅峰。</p><p class="fine">BTAS与TNBA各自编目；《披风斗士》作为现代精神续作独立对照。</p></div>{lead}</div>{cards}')

    base='/tas/archive/production/'
    content=production_preview()+'<div class="archive-reading"><h2>重回动画制作台：手稿与镜头语言</h2><p>标准化角色模型纸严控透视与转身比例，动态分镜台本组织镜头节奏与光影调度。循着手稿编号与修型标记，了解画稿如何用于实际的动画制作。</p>'
    picture_map={'batman-model':'image-5','leather-board':'image-6','opening-board':'image-1','twoface-card':'image-2'}
    for item in second['materials']:
        content+=record(item,base,item['kind'],picture_map.get(item['id']))
    page('production','制作与美术','角色模型纸、分镜台本与经典片头原案；系统收录未制作企划档案。',content+'</div>')
    records.append(opening_record())

    base='/tas/archive/voices/'
    names={'Batman':'蝙蝠侠','Alfred':'阿尔弗雷德','Commissioner Gordon':'戈登警长','Robin':'罗宾','Harvey Bullock':'哈维·布洛克','Joker':'小丑','Harvey Dent':'哈维·丹特','Catwoman':'猫女','Harley Quinn':'哈莉·奎茵','Penguin':'企鹅人','Barbara Gordon':'芭芭拉·戈登','Clayface':'泥脸','Dr. Victor Fries':'维克托·弗里斯博士','Ra’s al Ghul':'拉斯·奥·古','Edward Nygma':'爱德华·尼格玛'}
    content='<div class="archive-reading"><p>蝙蝠侠、盟友与反派的英语声音。罗宾与芭芭拉·戈登的演员按制作季别区分。</p><div class="voice-register">'
    for r in second['roles']:
        title=names.get(r['characterAsListed'],r['characterAsListed']); actor=r['englishActorAsListed']
        portrait, note = role_visual(r["id"])
        content+=f'<article class="artbook-role" id="{r["id"]}">{portrait}<div><h2>{esc(title)}</h2><p>{esc(r["characterAsListed"])}</p><strong>{esc(actor)}</strong>{note}</div></article>'
        records.append(dict(title=title+' · '+actor,original=r['characterAsListed'],summary='BTAS英语版角色配音；华纳合辑公告列名。',tags=['配音','声音',actor],site='tas',status='角色声音',url=base+'#'+r['id']))
    content+='</div>'+record(second['notes'][3],base)+picture('harley-tas')+'<a class="route-card" href="/?route=tas#voice"><h2>凯文·康罗伊：黑暗骑士的传世之声</h2><p>双重声线演绎、主创试音回忆与生平文献归档。</p></a></div>'
    page('voices','角色与声音','十五组核心角色英语原版声优名册，重温现场群录的黄金时代。',content)

    base = tas_films.BASE
    # The DC still is already managed by the main media catalogue.
    still = next(a for a in json.loads((ROOT / 'media.json').read_text())['assets']
                 if a['id'] == 'mask-of-phantasm')
    film_images = {**images, still['id']: still}
    content = tas_films.listing(films, film_images)
    content += '<div class="archive-reading"><h2>发行书目</h2>'
    for w in first['works']:
        if w['id'] in ('subzero', 'batwoman'):
            content += work(w, base, w['id'])
    page('films', '动画电影', '十年间，哥谭从电影院走进家庭放映室。三部长片，三位作曲家，三次重新审视蝙蝠的标志。', content + '</div>')
    notes = {note['id']: note for note in second['notes']}
    for film in films:
        content = tas_films.detail(film, film_images, sources, notes, picture, record)
        page('films/' + film['id'], film['title'], film['summary'], content)
        records[-1].update(original=film['original'], tags=tas_films.film_tags(film), status='电影档案')
    records.append(dict(title='幽灵的面具 · 2023修复版', original='Mask of the Phantasm 4K',
                        summary='修复版本、画幅与公告附录。', tags=['电影','修复','4K','幻影之面'],
                        site='tas', status='版本档案', url=base + 'mask-of-the-phantasm/#restoration'))

    base='/tas/archive/publications/'
    content='<div class="archive-reading"><p>经典原创篇章、动画改编刊物与权威合辑分别独立编目。详细载录出版年份、编绘主创与收录期数口径。</p>'
    cover={'mad-deluxe':'mad-love-deluxe','mad-stories':'mad-love-stories','continue-one':'continue-one','continue-two':'continue-two','adventures-omnibus':'adventures-omnibus'}
    for w in first['works']:
        if w['id'] in cover:content+=work(w,base,cover[w['id']])
    page('publications','漫画与出版','单行本、官方合辑与再版资料，记录动画漫画的出版历程。',content+'</div>')

    base='/tas/archive/music/'; score=next(w for w in first['works'] if w['id']=='score-vol2')
    content='<div class="archive-reading"><p>片头交响主题、单集剧目配乐与独立限定唱片曲目分别编目。下表列出La-La Land Records官方黑胶与CD收录署名。</p><div class="table-scroll"><table><caption>厂牌曲目分组署名</caption><thead><tr><th scope="col">分组／篇目</th><th scope="col">厂牌列名</th></tr></thead><tbody>'
    for i,c in enumerate(first['musicCredits']):
        content+=f'<tr id="music-{i+1}"><th scope="row">{esc(c["title"])}</th><td>{esc("、".join(c["albumGroupCredit"]))}</td></tr>'
        records.append(dict(title=c['title']+' · 配乐',original=c['title'],summary='厂牌分组署名：'+'、'.join(c['albumGroupCredit']),tags=['配乐','音乐']+c['albumGroupCredit'],site='tas',status='配乐档案',url=base+f'#music-{i+1}'))
    content+='</tbody></table></div><p>Heart of Ice分组同时列Todd Hayen与Shirley Walker；两位共同列名。</p>'+work(score,base)+'</div>'
    page('music','配乐档案','交响乐团现场实录、经典黑色主题变奏与权威唱片署名考证。',content)

    base='/tas/archive/history/';content='<div class="archive-reading">'
    for n in first['notes']:content+=record(n,base)
    for w in first['works']:
        if w['id'] in ('btas','tnba','caped-crusader'):content+=work(w,base)
    content+='<a class="route-card" href="/tas/series/caped-crusader/"><h2>蝙蝠侠：披风斗士</h2><p>布鲁斯·蒂姆重构黑色电影美学：两季二十集分集档案与演化对照。</p></a></div>'
    page('history','创作与延续','Dark Deco美学确立、经典角色起源革新与现代精神续作全景解析。',content)
    source_html='<section><h2>档案馆资料来源</h2><div class="source-list">'+''.join(f'<article><h3><a href="{esc(s["url"])}">{esc(s["title"])}{external_link_icon()}</a></h3><p>{esc(s.get("evidence",s.get("type","")))}</p></article>' for s in sources.values())+'</div></section>'
    gallery='<section><h2>制作与出版图片</h2><p>扫描节选、商业复制品、包装与封面分别说明；小封面保留原始尺寸。</p><div class="research-gallery">'+''.join(picture(i) for i in images)+'</div></section>'
    return pages,records,source_html,gallery,list(images.values())
