# きょうのAIニュース（ainews.hibitool.com）を作る
# 使い方: python build.py → docs/ に全ページ（GitHub Pages は main ブランチの /docs を公開）
# データは data/news.json（ニュース）・data/weekly.json（週の解説）・data/photos.json（写真の一覧）だけ。
# ルーティンも news.json / weekly.json を書き換えて build.py → push する。
import io, os, json, shutil, html, math, datetime as dt
from email.utils import format_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, 'docs')
SITE = 'https://ainews.hibitool.com/'
NAME = 'きょうのAIニュース'
JST = dt.timezone(dt.timedelta(hours=9))
NOW = dt.datetime.now(JST).replace(tzinfo=None)
TODAY = NOW.date()
H = html.escape
WD = '月火水木金土日'

CATS = [
    ('service', '新機能・サービス', 'ChatGPT・Gemini・Claude・Copilot などの新しい機能や、仕事で使えるAIサービスのニュース。'),
    ('model', 'AIモデル', '新しいAIモデルの発表と、性能・料金・使える場所の変化をまとめたニュース。'),
    ('case', '企業・導入事例', '企業がAIをどう使っているか、導入事例や提携のニュース。'),
    ('rules', 'ルール・安全', 'AIの法律・規制・著作権・安全対策・環境負荷など、使う前に知っておきたいニュース。'),
]
CNAME_ = {c[0]: c[1] for c in CATS}
CAT_PHOTO = {'service': 'work', 'model': 'ai', 'case': 'hand', 'rules': 'sec'}

ADS = ('<meta name="google-adsense-account" content="ca-pub-3965836277553422">\n'
       '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3965836277553422" crossorigin="anonymous"></script>\n')

PHOTOS = json.load(io.open(os.path.join(HERE, 'data', 'photos.json'), encoding='utf-8'))['photos']


def d_(s): return dt.date.fromisoformat(s)


def fmt(s, year=False):
    d = d_(s)
    out = f'{d.month}月{d.day}日（{WD[d.weekday()]}）'
    return (f'{d.year}年' + out) if (year or d.year != TODAY.year) else out


def photo(key, fallback='work'):
    p = PHOTOS.get(key) or PHOTOS[fallback]
    return p


def img(key, w, cls='', eager=False, fallback='work'):
    p = photo(key, fallback)
    base = f'https://images.unsplash.com/photo-{p["id"]}?auto=format&fit=crop&q=70'
    src = f'{base}&w={w}'
    srcset = f'{base}&w={w // 2} {w // 2}w, {src} {w}w, {base}&w={w * 2} {w * 2}w'
    return (f'<img class="{cls}" src="{H(src)}" srcset="{H(srcset)}" sizes="(max-width: 700px) 100vw, {w}px" alt="{H(p["alt"])}" '
            f'width="{w}" height="{w * 9 // 16}"{"" if eager else " loading=\"lazy\""} decoding="async">')


def nchars(n):
    """本文（要約＋仕事への影響）の文字数を10字単位で"""
    c = len(''.join(n['summary']) + n.get('impact', ''))
    return int(math.ceil(c / 10.0) * 10)


def read_label(c):
    m = max(1, round(c / 500))
    return f'約{c:,}字・{m}分'


def wchars(w):
    t = w['lead'] + ''.join(w['points']) + ''.join(s['h'] + ''.join(s['p']) for s in w['sections'])
    return int(math.ceil(len(t) / 100.0) * 100)


def ptag(n): return n.get('photo') or CAT_PHOTO.get(n['cat'], 'work')


def meta(n):
    return f'<p class="meta"><span class="co">{H(n["company"])}</span><time datetime="{n["date"]}">{fmt(n["date"])}</time><span class="len">{read_label(nchars(n))}</span></p>'


def card(n, root='', size='m'):
    """size: lead（大きく）/ m（写真つき）/ s（文字だけ）"""
    u = f'{root}n/{n["id"]}.html'
    kicker = f'<a class="kicker k-{n["cat"]}" href="{root}c/{n["cat"]}/">{CNAME_[n["cat"]]}</a><span class="new" hidden>NEW</span>'
    if size == 's':
        return f'<li class="sitem" data-cat="{n["cat"]}"><a href="{u}">{H(n["title"])}</a><span class="sm">{H(n["company"])}・{fmt(n["date"])}・{read_label(nchars(n))}</span></li>'
    if size == 'lead':
        return f'''<article class="lead-story" data-cat="{n["cat"]}">
  <a class="ph" href="{u}">{img(ptag(n), 880, eager=True)}</a>
  <div class="lb"><p class="kick">{kicker}</p>
  <h2 class="lt"><a href="{u}">{H(n["title"])}</a></h2>
  <p class="ls">{H(n["summary"][0])}{H(n["summary"][1]) if len(n["summary"]) > 1 else ""}</p>
  {meta(n)}<a class="readmore" href="{u}">続きと「仕事への影響」を読む</a></div>
</article>'''
    return f'''<article class="card" data-cat="{n["cat"]}">
  <a class="ph" href="{u}" tabindex="-1" aria-hidden="true">{img(ptag(n), 480)}</a>
  <div class="cb"><p class="kick">{kicker}</p>
  <h3 class="ct"><a href="{u}">{H(n["title"])}</a></h3>
  <p class="cs">{H(n["summary"][0])}</p>
  {meta(n)}</div>
</article>'''


def page(path, title, desc, body, root='', side='', ld=None, og_type='website', og_img=None, wide=False, bc=None):
    canon = SITE + path
    ld = list(ld or [])
    if bc:   # 画面のパンくずと同じ内容を構造化データにも入れる（最後の項目はこのページ）
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': canon if u is None else SITE + u.replace('./', '')} for i, (n, u) in enumerate(bc)]})
    lds = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>\n' for x in ld)
    ogi = og_img or f'{SITE}og-image.png'
    today = f'{TODAY.year}年{TODAY.month}月{TODAY.day}日（{WD[TODAY.weekday()]}）'
    nav = ''.join(f'<a href="{root}c/{c}/"{" aria-current=\"page\"" if path == f"c/{c}/" else ""}>{n}</a>' for c, n, _ in CATS)
    layout = f'<div class="cols"><div class="main">{body}</div><aside class="side">{side}</aside></div>' if side else body
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
{ADS if path == '' else ''}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H(title)}</title>
<meta name="description" content="{H(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#f6f3ec">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}icon-180.png">
<link rel="manifest" href="{root}manifest.json">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{SITE}feed.xml">
<meta property="og:type" content="{og_type}"><meta property="og:title" content="{H(title)}"><meta property="og:description" content="{H(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{H(ogi)}"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preconnect" href="https://images.unsplash.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@600;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
{lds}</head>
<body>
<header class="mast">
  <div class="in mrow"><span class="dateline">{today}</span><span class="tag">仕事でAIを使う人のための、公式発表で確かめたニュース</span><a class="rss" href="{root}feed.xml">RSS</a></div>
  <div class="in"><a class="logo" href="{root}./">{NAME}</a></div>
  <nav class="gnav"><div class="in"><a href="{root}./"{" aria-current=\"page\"" if path == "" else ""}>トップ</a>{nav}<a href="{root}weekly/"{" aria-current=\"page\"" if path.startswith("weekly/") else ""}>週の解説</a></div></nav>
</header>
<main class="in{" wide" if wide else ""}">
{layout}
</main>
<footer class="foot"><div class="in">
  <p class="flogo">{NAME}</p>
  <p class="policy">仕事でAIを使う人のためのニュースサイトです。各社の公式発表で確かめたニュースだけを、自分たちの言葉で短くまとめ、出典を添えています。くわしい条件や最新の情報は、必ず出典の公式ページでご確認ください。写真は Unsplash の無料写真で、記事の内容を表すイメージです。</p>
  <p class="flinks"><a href="{root}about/">このサイトについて</a><a href="{root}weekly/">週の解説</a><a href="{root}feed.xml">RSS</a><a href="https://hibitool.com/yomimono/">読み物</a><a href="https://hibitool.com/about.html">運営者情報</a><a href="https://hibitool.com/contact.html">お問い合わせ</a><a href="https://hibitool.com/privacy.html">プライバシーポリシー</a><a href="https://hibitool.com/">ひびツール</a></p>
</div></footer>
<script src="{root}app.js" defer></script>
</body>
</html>
'''


def faq_ld(qa):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}


def faq_html(qa):
    return '<section class="box"><h2 class="sh">よくある質問</h2><dl class="faq">' + ''.join(f'<dt>{H(q)}</dt><dd>{H(a)}</dd>' for q, a in qa) + '</dl></section>'


def write(path, text):
    p = os.path.join(PUB, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)


def wk_range(w): return f'{fmt(w["from"])}〜{fmt(w["to"])}'


def crumbs(root, items):
    return '<nav class="crumbs">' + ' ／ '.join(f'<a href="{root}{u}">{H(n)}</a>' if u is not None else f'<span>{H(n)}</span>' for n, u in items) + '</nav>'


def main():
    data = json.load(io.open(os.path.join(HERE, 'data', 'news.json'), encoding='utf-8'))
    N = sorted(data['news'], key=lambda n: (n['date'], n.get('added', '')), reverse=True)
    W = sorted(json.load(io.open(os.path.join(HERE, 'data', 'weekly.json'), encoding='utf-8'))['weekly'], key=lambda w: w['from'], reverse=True)
    byid = {n['id']: n for n in N}
    upd = dt.datetime.fromisoformat(data['updated'])
    upd_s = f'{upd.month}月{upd.day}日 {upd.hour}:{upd.minute:02d}'
    os.makedirs(PUB, exist_ok=True)
    # 消したニュースのページを片づける（docs を丸ごと消すと OneDrive が掴んでいて失敗するので個別に）
    nd = os.path.join(PUB, 'n')
    if os.path.isdir(nd):
        keep = {n['id'] + '.html' for n in N}
        for fn in os.listdir(nd):
            if fn not in keep:
                try: os.remove(os.path.join(nd, fn))
                except OSError: pass
    urls = [('', TODAY)]

    # ---- 横の欄（どのページにも） ----
    def side(root, cur_id=None, cat=None):
        out = []
        if W:
            w = W[0]
            out.append(f'''<section class="wbox"><p class="wl">週の解説</p><a class="wph" href="{root}weekly/{w["id"]}/">{img(w.get("photo", "team"), 400)}</a>
<h3><a href="{root}weekly/{w["id"]}/">{H(w["title"])}</a></h3><p class="wr">{wk_range(w)}・{read_label(wchars(w))}</p>
<ol>{''.join(f'<li>{H(p)}</li>' for p in w["points"])}</ol><a class="readmore" href="{root}weekly/{w["id"]}/">解説を読む</a></section>''')
        lst = [n for n in N if n['id'] != cur_id and (cat is None or n['cat'] == cat)][:6]
        if lst:
            out.append(f'<section class="sbox"><h2 class="sh">{"ほかの" + CNAME_[cat] + "の" if cat else "新着の"}ニュース</h2><ul class="slist">{"".join(card(n, root, "s") for n in lst)}</ul></section>')
        out.append('<section class="sbox"><h2 class="sh">分野から探す</h2><ul class="catlist">' + ''.join(
            f'<li><a href="{root}c/{c}/"><span class="kicker k-{c}">{n}</span><span class="cnt">{sum(1 for x in N if x["cat"] == c)}件</span></a></li>' for c, n, _ in CATS) + '</ul></section>')
        out.append(f'<section class="sbox about"><h2 class="sh">このサイトについて</h2><p>各社の<b>公式発表で確かめたニュースだけ</b>を、3行の要約と「仕事への影響」でまとめています。朝と夕方に更新。</p><a href="{root}about/">載せる基準を読む</a></section>')
        return ''.join(out)

    # ---- トップ ----
    chips = '<div class="chips" data-chips><button type="button" class="chip" data-c="" aria-pressed="true">すべて</button>' + ''.join(
        f'<button type="button" class="chip" data-c="{c}" aria-pressed="false">{n}</button>' for c, n, _ in CATS) + '</div>'
    lead, rest = N[0], N[1:60]
    feed = f'<section class="day"><h2 class="dhead"><span>新着のニュース</span></h2><div class="grid">{"".join(card(n) for n in rest)}</div></section>'
    qa = [(f'{NAME}とは何ですか？', '仕事でAIを使う人のためのニュースサイトです。ChatGPT・Gemini・Claude・Copilot などの新機能、新しいAIモデル、企業の導入事例、AIのルールや安全のニュースを、各社の公式発表で確かめて短くまとめています。'),
          ('どのくらいの頻度で更新しますか？', '毎日、朝と夕方の2回更新します。週に1回、その週の大事なニュースをまとめた「週の解説」も出します。'),
          ('ニュースの出典はどこですか？', '各社の公式ブログ・プレスリリース・リリースノートです。まとめサイトやSNSのうわさだけで確かめられない話は載せません。各ニュースに出典へのリンクと確認した日を書いています。'),
          ('「約300字・1分」とは何ですか？', 'そのニュースの本文（要約と仕事への影響）の文字数と、読み終えるまでのおよその時間です。1分に500字ほどを目安にしています。'),
          ('写真は発表の写真ですか？', 'いいえ。写真は無料写真サイト Unsplash のもので、記事の内容を表すイメージです。各社の発表の画像ではありません。')]
    body = f'''<p class="upd">最終更新 {upd_s}・毎日 朝と夕方に更新</p>
{card(lead, size="lead")}
{chips}
<div data-feed>{feed}</div>
{faq_html(qa)}'''
    write('index.html', page('', f'{NAME}｜仕事で使えるAIの最新ニュースを毎日まとめ（ChatGPT・Gemini・Claude）',
                             'ChatGPT・Gemini・Claude・Copilot などのAIの最新ニュースを、公式発表で確かめて毎日まとめています。3行の要約と「仕事への影響」つき。週1回の解説も。', body,
                             side=side(''), ld=[faq_ld(qa), {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE}]))

    # ---- 分野ページ ----
    for c, name, lead_t in CATS:
        cl = [n for n in N if n['cat'] == c]
        bc = [(NAME, './'), (name, None)]
        body = f'''{crumbs('../../', bc)}
<h1 class="ptitle"><span class="kicker k-{c}">分野</span>{H(name)}のニュース</h1>
<p class="plead">{H(lead_t)}<span class="upd">最終更新 {upd_s}</span></p>
{card(cl[0], '../../', 'lead') if cl else '<p class="empty">まだニュースがありません。</p>'}
<div class="grid">{''.join(card(n, '../../') for n in cl[1:])}</div>'''
        write(f'c/{c}/index.html', page(f'c/{c}/', f'{name}のAIニュース一覧｜{NAME}', f'{lead_t}公式発表で確かめて、3行の要約と「仕事への影響」つきで毎日まとめています。', body,
                                        root='../../', side=side('../../'), bc=bc))
        urls.append((f'c/{c}/', d_(cl[0]['date']) if cl else TODAY))

    # ---- 1件ずつ ----
    wk_of = {}
    for w in W:
        for i in w.get('news', []): wk_of.setdefault(i, w)
    for n in N:
        w = wk_of.get(n['id'])
        wl = f'<a class="wlink" href="../weekly/{w["id"]}/"><span>このニュースを含む週の解説</span>{H(w["title"])}</a>' if w else ''
        c = nchars(n)
        bc = [(NAME, './'), (CNAME_[n['cat']], f'c/{n["cat"]}/'), (n['company'], None)]
        body = f'''{crumbs('../', bc)}
<article class="story">
  <p class="kick"><a class="kicker k-{n["cat"]}" href="../c/{n["cat"]}/">{CNAME_[n["cat"]]}</a></p>
  <h1 class="st">{H(n["title"])}</h1>
  <p class="smeta"><span class="co">{H(n["company"])}</span><time datetime="{n["date"]}">{fmt(n["date"], True)}の発表</time><span class="len">この記事は約{c:,}字（{max(1, round(c / 500))}分で読めます）</span></p>
  <figure class="sfig">{img(ptag(n), 880, eager=True)}<figcaption>イメージ写真（Unsplash）</figcaption></figure>
  <div class="sbody">{''.join(f'<p>{H(s)}</p>' for s in n['summary'])}</div>
  {f'<section class="impact"><h2>仕事への影響</h2><p>{H(n["impact"])}</p></section>' if n.get('impact') else ''}
  <dl class="facts">{f'<dt>対象</dt><dd>{H(n["who"])}</dd>' if n.get('who') else ''}<dt>出典</dt><dd><a href="{H(n["url"])}" target="_blank" rel="noopener">{H(n["src"])}</a>（{fmt(n["checked"])}に確認）</dd></dl>
  {wl}
</article>'''
        ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': n['title'], 'datePublished': n.get('added', n['date']),
              'description': n['summary'][0], 'image': f'https://images.unsplash.com/photo-{photo(ptag(n))["id"]}?auto=format&fit=crop&w=1200&q=70',
              'author': {'@type': 'Organization', 'name': NAME, 'url': SITE}, 'isBasedOn': n['url'], 'wordCount': c}
        write(f'n/{n["id"]}.html', page(f'n/{n["id"]}.html', f'{n["title"]}｜{NAME}', ''.join(n['summary'])[:120], body, root='../',
                                        side=side('../', n['id'], n['cat']), ld=[ld], bc=bc, og_type='article',
                                        og_img=f'https://images.unsplash.com/photo-{photo(ptag(n))["id"]}?auto=format&fit=crop&w=1200&h=630&q=70'))
        urls.append((f'n/{n["id"]}.html', d_(n.get('added', n['date']))))

    # ---- 週の解説 ----
    for w in W:
        secs = ''.join(f'<h2>{H(s["h"])}</h2>' + ''.join(f'<p>{H(p)}</p>' for p in s['p']) for s in w['sections'])
        nl = ''.join(card(byid[i], '../../') for i in w.get('news', []) if i in byid)
        c = wchars(w)
        bc = [(NAME, './'), ('週の解説', 'weekly/'), (wk_range(w), None)]
        body = f'''{crumbs('../../', bc)}
<article class="story">
  <p class="kick"><span class="kicker">週の解説</span></p>
  <h1 class="st">{H(w["title"])}</h1>
  <p class="smeta"><span>{wk_range(w)}のAIニュースから</span><time datetime="{w["date"]}">{fmt(w["date"], True)}公開</time><span class="len">この解説は約{c:,}字（{max(1, round(c / 500))}分で読めます）</span></p>
  <figure class="sfig">{img(w.get("photo", "team"), 880, eager=True)}<figcaption>イメージ写真（Unsplash）</figcaption></figure>
  <p class="slead">{H(w["lead"])}</p>
  <section class="points"><h2>この週の3行まとめ</h2><ol>{''.join(f'<li>{H(p)}</li>' for p in w["points"])}</ol></section>
  <div class="sbody">{secs}</div>
</article>
{f'<section class="day"><h2 class="dhead"><span>この解説で取り上げたニュース</span></h2><div class="grid">{nl}</div></section>' if nl else ''}'''
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': w['title'], 'datePublished': w['date'], 'description': w['lead'], 'wordCount': c,
              'author': {'@type': 'Organization', 'name': NAME, 'url': SITE}}
        write(f'weekly/{w["id"]}/index.html', page(f'weekly/{w["id"]}/', f'{w["title"]}（{wk_range(w)}のAIニュース解説）｜{NAME}', w['lead'][:120], body, root='../../',
                                                   side=side('../../'), ld=[ld], bc=bc, og_type='article',
                                                   og_img=f'https://images.unsplash.com/photo-{photo(w.get("photo", "team"))["id"]}?auto=format&fit=crop&w=1200&h=630&q=70'))
        urls.append((f'weekly/{w["id"]}/', d_(w['date'])))
    wl = ''.join(f'''<article class="card"><a class="ph" href="{w["id"]}/">{img(w.get("photo", "team"), 480)}</a><div class="cb"><p class="kick"><span class="kicker">{wk_range(w)}</span></p>
<h3 class="ct"><a href="{w["id"]}/">{H(w["title"])}</a></h3><p class="cs">{H(w["lead"])}</p><p class="meta"><span class="len">{read_label(wchars(w))}</span></p></div></article>''' for w in W)
    bc = [(NAME, './'), ('週の解説', None)]
    write('weekly/index.html', page('weekly/', f'週の解説（1週間のAIニュースを仕事の目線でまとめ）｜{NAME}', '1週間のAIニュースから大事なものを選び、仕事でどう変わるか・何をしておくとよいかを解説します。毎週更新。',
                                    f'''{crumbs('../', bc)}<h1 class="ptitle">週の解説</h1>
<p class="plead">1週間のAIニュースから大事なものを選び、仕事の目線で解説します。毎週はじめに公開します。</p><div class="grid">{wl}</div>''',
                                    root='../', side=side('../'), bc=bc))
    urls.append(('weekly/', d_(W[0]['date']) if W else TODAY))

    # ---- このサイトについて ----
    bc = [(NAME, './'), ('このサイトについて', None)]
    body = f'''{crumbs('../', bc)}
<article class="story"><h1 class="st">このサイトについて</h1><div class="sbody">
<h2>仕事でAIを使う人のためのニュース</h2><p>AIの新しい機能やサービスは毎日のように発表されますが、英語の発表が多く、自分の仕事に関係あるのかも分かりにくいものです。{NAME}は、仕事でAIを使う人が「何が変わったか」「自分に関係あるか」を短い時間でつかめるようにしたニュースサイトです。</p>
<h2>載せる基準</h2><ul>
<li><b>各社の公式発表で確かめたニュースだけ</b>を載せます。公式ブログ・プレスリリース・リリースノートを読み、確かめた日を各ニュースに書いています。</li>
<li>まとめサイト・SNSのうわさ・リーク情報だけで確かめられない話は載せません。</li>
<li>要約は、出典を読んだうえで自分たちの言葉で書いています。記事の文章をそのまま写すことはしません。</li>
<li>提供の範囲・料金・日程は変わることがあります。使う前に必ず出典の公式ページを確かめてください。</li></ul>
<h2>文字数と読む時間</h2><p>各ニュースには、本文（要約と仕事への影響）の文字数と、読み終えるまでのおよその時間（1分に500字ほど）を書いています。時間のないときの目安にしてください。</p>
<h2>写真について</h2><p>写真は無料写真サイト <a href="https://unsplash.com/" target="_blank" rel="noopener">Unsplash</a> のもので、記事の内容を表すイメージです。各社の発表の画像ではありません。</p>
<h2>更新</h2><p>毎日、朝と夕方の2回、各社の公式発表を確認して新しいニュースを追加します。週に1回、1週間の大事な流れをまとめた「週の解説」を出します。</p>
<h2>運営</h2><p>{NAME}は、暮らしと仕事の小さな道具を集めた<a href="https://hibitool.com/">ひびツール</a>のひとつです。内容の誤りや、取り上げてほしい話題は<a href="https://hibitool.com/contact.html">お問い合わせ</a>からお知らせください。</p>
</div></article>'''
    write('about/index.html', page('about/', f'このサイトについて（載せる基準・更新）｜{NAME}', f'{NAME}は、仕事でAIを使う人のために、公式発表で確かめたAIニュースを毎日まとめるサイトです。載せる基準と更新のしかた。',
                                   body, root='../', side=side('../'), bc=bc))
    urls.append(('about/', TODAY))

    # ---- RSS ----
    items = ''
    for n in N[:30]:
        t = dt.datetime.fromisoformat(n.get('added', n['date']) + 'T07:00').replace(tzinfo=JST)
        items += (f'<item><title>{H(n["title"])}</title><link>{SITE}n/{n["id"]}.html</link><guid>{SITE}n/{n["id"]}.html</guid>'
                  f'<pubDate>{format_datetime(t)}</pubDate><category>{CNAME_[n["cat"]]}</category><description>{H("".join(n["summary"]))}</description></item>\n')
    write('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NAME}</title><link>{SITE}</link>'
                      f'<description>仕事でAIを使う人のための、公式発表で確かめたAIニュース</description><language>ja</language>\n{items}</channel></rss>\n')

    # ---- 共通ファイル ----
    src_gv = os.path.join(HERE, '..', 'kondate-app', 'public', 'google17e460ef0b4cede4.html')
    if os.path.exists(src_gv): shutil.copyfile(src_gv, os.path.join(HERE, 'src', 'google17e460ef0b4cede4.html'))
    for fn in os.listdir(os.path.join(HERE, 'src')):
        shutil.copyfile(os.path.join(HERE, 'src', fn), os.path.join(PUB, fn))
    write('data.json', json.dumps({'updated': data['updated'], 'news': [{k: n.get(k, '') for k in ('id', 'date', 'cat', 'company', 'title', 'added')} for n in N]},
                                  ensure_ascii=False, separators=(',', ':')))
    write('CNAME', 'ainews.hibitool.com\n')
    write('.nojekyll', '')
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    sm = ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{d.isoformat()}</lastmod></url>\n' for u, d in urls)
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + sm + '</urlset>\n')
    bad = [n['id'] for n in N if n.get('photo') and n['photo'] not in PHOTOS]
    if bad: print('注意: photos.json にない写真キー', bad)
    print('ok', len(N), 'news,', len(W), 'weekly,', len(urls), 'pages')


if __name__ == '__main__':
    main()
