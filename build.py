# きょうのAIニュース（ainews.hibitool.com）を作る
# 使い方: python build.py → docs/ に全ページ（GitHub Pages は main ブランチの /docs を公開）
# データは data/news.json（ニュース）と data/weekly.json（週1回の解説）だけ。ルーティンもこれを書き換えて build.py → push する。
import io, os, json, shutil, html, datetime as dt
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

ADS = ('<meta name="google-adsense-account" content="ca-pub-3965836277553422">\n'
       '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3965836277553422" crossorigin="anonymous"></script>\n')


def d_(s): return dt.date.fromisoformat(s)


def fmt(s, year=False):
    d = d_(s)
    out = f'{d.month}月{d.day}日（{WD[d.weekday()]}）'
    return (f'{d.year}年' + out) if (year or d.year != TODAY.year) else out


def card(n, root='', link=True, full=False):
    title = f'<a href="{root}n/{n["id"]}.html">{H(n["title"])}</a>' if link else H(n['title'])
    summ = n['summary'] if full else n['summary'][:1]
    more = '' if full else f'<a class="more" href="{root}n/{n["id"]}.html">続きと「仕事への影響」を読む</a>'
    imp = f'<div class="impact"><b>仕事への影響</b><p>{H(n["impact"])}</p></div>' if full and n.get('impact') else ''
    who = f'<p class="who"><b>対象</b>{H(n["who"])}</p>' if full and n.get('who') else ''
    src = f'<p class="src">出典：<a href="{H(n["url"])}" target="_blank" rel="noopener">{H(n["src"])}</a>（{fmt(n["checked"])}に確認）</p>' if full else ''
    return f'''<article class="card" data-cat="{n["cat"]}" data-added="{n.get("added", "")}">
  <p class="c-top"><a class="cat cat-{n["cat"]}" href="{root}c/{n["cat"]}/">{CNAME_[n["cat"]]}</a><span class="co">{H(n["company"])}</span><time datetime="{n["date"]}">{fmt(n["date"])}</time><span class="new" hidden>NEW</span></p>
  {'' if full and not link else f'<h3 class="c-title">{title}</h3>'}
  {''.join(f'<p class="sum">{H(s)}</p>' for s in summ)}
  {imp}{who}{src}{more}
</article>'''


def by_date(news, root=''):
    out, cur = [], None
    for n in news:
        if n['date'] != cur:
            if cur is not None: out.append('</div></section>')
            cur = n['date']
            out.append(f'<section class="day"><h2 class="dhead">{fmt(cur)}</h2><div class="list">')
        out.append(card(n, root))
    if cur is not None: out.append('</div></section>')
    return ''.join(out)


def page(path, title, desc, body, root='', h1=None, crumbs=None, ld=None, og_type='website'):
    canon = SITE + path
    bc = ''
    if crumbs:
        bc = '<nav class="crumbs">' + ' › '.join(f'<a href="{root}{u}">{H(n)}</a>' if u is not None else H(n) for n, u in crumbs) + '</nav>'
    lds = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>\n' for x in (ld or []))
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
{ADS}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H(title)}</title>
<meta name="description" content="{H(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#0f2a3d">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}icon-180.png">
<link rel="manifest" href="{root}manifest.json">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{SITE}feed.xml">
<meta property="og:type" content="{og_type}"><meta property="og:title" content="{H(title)}"><meta property="og:description" content="{H(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}og-image.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
{lds}</head>
<body>
<header class="top"><div class="in">
  <a class="logo" href="{root}./"><span class="mark" aria-hidden="true">AI</span>{NAME}</a>
  <nav class="gnav">{''.join(f'<a href="{root}c/{c}/">{n}</a>' for c, n, _ in CATS)}<a class="wk" href="{root}weekly/">週の解説</a></nav>
</div></header>
<main class="in">
{bc}
{f'<h1>{H(h1)}</h1>' if h1 else ''}
{body}
</main>
<footer class="foot"><div class="in">
  <p class="policy">{NAME}は、<b>仕事でAIを使う人</b>のためのニュースサイトです。各社の<b>公式発表で確かめたニュースだけ</b>を、自分の言葉で短くまとめて出典を添えています。くわしい条件や最新の情報は、必ず出典の公式ページでご確認ください。</p>
  <p><a href="{root}about/">このサイトについて</a>　<a href="{root}feed.xml">RSS</a>　<a href="https://hibitool.com/contact.html">お問い合わせ</a>　<a href="https://hibitool.com/privacy.html">プライバシーポリシー</a>　<a href="https://hibitool.com/">ひびツール</a></p>
</div></footer>
<script src="{root}app.js" defer></script>
</body>
</html>
'''


def faq_ld(qa):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}


def faq_html(qa):
    return '<section class="read"><h2>よくある質問</h2><dl class="faq">' + ''.join(f'<dt>{H(q)}</dt><dd>{H(a)}</dd>' for q, a in qa) + '</dl></section>'


def write(path, text):
    p = os.path.join(PUB, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(text)


def wk_range(w): return f'{fmt(w["from"])}〜{fmt(w["to"])}'


def main():
    data = json.load(io.open(os.path.join(HERE, 'data', 'news.json'), encoding='utf-8'))
    N = sorted(data['news'], key=lambda n: (n['date'], n.get('added', '')), reverse=True)
    W = sorted(json.load(io.open(os.path.join(HERE, 'data', 'weekly.json'), encoding='utf-8'))['weekly'], key=lambda w: w['from'], reverse=True)
    byid = {n['id']: n for n in N}
    upd = dt.datetime.fromisoformat(data['updated'])
    upd_s = f'{upd.month}/{upd.day} {upd.hour}:{upd.minute:02d}'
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

    # ---- トップ ----
    chips = '<div class="chips" data-chips><button type="button" class="chip" data-c="" aria-pressed="true">すべて</button>' + ''.join(
        f'<button type="button" class="chip chip-{c}" data-c="{c}" aria-pressed="false">{n}</button>' for c, n, _ in CATS) + '</div>'
    wcard = ''
    if W:
        w = W[0]
        wcard = f'''<a class="wcard" href="weekly/{w["id"]}/"><span class="wl">週の解説・{wk_range(w)}</span><span class="wt">{H(w["title"])}</span>
<ul>{''.join(f'<li>{H(p)}</li>' for p in w["points"])}</ul><span class="wgo">解説を読む →</span></a>'''
    qa = [(f'{NAME}とは何ですか？', '仕事でAIを使う人のためのニュースサイトです。ChatGPT・Gemini・Claude・Copilot などの新機能、新しいAIモデル、企業の導入事例、AIのルールや安全のニュースを、各社の公式発表で確かめて短くまとめています。'),
          ('どのくらいの頻度で更新しますか？', '毎日、朝と夕方の2回更新します。週に1回、その週の大事なニュースをまとめた「週の解説」も出します。'),
          ('ニュースの出典はどこですか？', '各社の公式ブログ・プレスリリース・リリースノートです。まとめサイトやSNSのうわさだけで確かめられない話は載せません。各ニュースに出典へのリンクと確認した日を書いています。'),
          ('「仕事への影響」とは何ですか？', 'そのニュースで仕事のやり方がどう変わりそうか、何をしておくとよいかを、ひとことで書いた欄です。')]
    body = f'''<section class="hero"><h1>{NAME}<small>仕事でAIを使う人のための、毎日のAIニュース</small></h1>
<p>ChatGPT・Gemini・Claude・Copilot の新機能から、AIのルールまで。各社の<b>公式発表で確かめたニュース</b>を、3行の要約と「仕事への影響」でまとめています。<span class="upd">{upd_s} 更新・朝と夕方に更新</span></p></section>
{wcard}
{chips}
<div data-feed>{by_date(N[:60])}</div>
<p class="tolink"><a href="weekly/">これまでの週の解説 →</a></p>
<section class="read"><h2>このサイトの読み方</h2>
<h3>1. まず見出しと1行目だけ</h3><p>各ニュースの最初の1行に、何が起きたかを書いています。気になったものだけ開いてください。</p>
<h3>2. 「仕事への影響」で、自分に関係あるかを判断</h3><p>ニュースのページには、仕事のやり方がどう変わるか、何をしておくとよいかを書いています。「対象」の欄で、自分の使っているプランが対象かも分かります。</p>
<h3>3. 週に1回は「週の解説」</h3><p>1週間の流れを、仕事の目線でまとめて解説します。忙しい人は、これだけ読めば大事な話を押さえられます。</p></section>
{faq_html(qa)}'''
    write('index.html', page('', f'{NAME}｜仕事で使えるAIの最新ニュースを毎日まとめ（ChatGPT・Gemini・Claude）',
                             'ChatGPT・Gemini・Claude・Copilot などのAIの最新ニュースを、公式発表で確かめて毎日まとめています。3行の要約と「仕事への影響」つき。週1回の解説も。', body,
                             ld=[faq_ld(qa), {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE}]))

    # ---- 分野ページ ----
    for c, name, lead in CATS:
        cl = [n for n in N if n['cat'] == c]
        body = f'''<p class="lead">{H(lead)}<span class="upd">{upd_s} 更新</span></p>
{by_date(cl, '../../') if cl else '<p class="empty">まだニュースがありません。</p>'}'''
        write(f'c/{c}/index.html', page(f'c/{c}/', f'{name}のAIニュース一覧｜{NAME}', f'{lead}公式発表で確かめて、3行の要約と「仕事への影響」つきで毎日まとめています。', body,
                                        root='../../', h1=f'{name}のニュース', crumbs=[(NAME, './'), (name, None)]))
        urls.append((f'c/{c}/', d_(cl[0]['date']) if cl else TODAY))

    # ---- 1件ずつ ----
    wk_of = {}
    for w in W:
        for i in w.get('news', []): wk_of.setdefault(i, w)
    for n in N:
        same = [x for x in N if x['cat'] == n['cat'] and x['id'] != n['id']][:5]
        rel = ''.join(f'<li><a href="{x["id"]}.html">{H(x["title"])}</a>（{fmt(x["date"])}）</li>' for x in same)
        w = wk_of.get(n['id'])
        wl = f'<p class="tolink"><a href="../weekly/{w["id"]}/">このニュースを含む週の解説「{H(w["title"])}」を読む →</a></p>' if w else ''
        body = f'''{card(n, '../', link=False, full=True)}
{wl}
{f'<section class="read"><h2>ほかの{CNAME_[n["cat"]]}のニュース</h2><ul>{rel}</ul></section>' if rel else ''}
<p class="tolink"><a href="../">きょうのAIニュース トップへ →</a></p>'''
        ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': n['title'], 'datePublished': n.get('added', n['date']),
              'description': n['summary'][0], 'author': {'@type': 'Organization', 'name': NAME, 'url': SITE}, 'isBasedOn': n['url']}
        write(f'n/{n["id"]}.html', page(f'n/{n["id"]}.html', f'{n["title"]}｜{NAME}', ''.join(n['summary'])[:120], body, root='../',
                                        h1=n['title'], crumbs=[(NAME, './'), (CNAME_[n['cat']], f'c/{n["cat"]}/'), (n['company'], None)], ld=[ld], og_type='article'))
        urls.append((f'n/{n["id"]}.html', d_(n.get('added', n['date']))))

    # ---- 週の解説 ----
    for w in W:
        secs = ''.join(f'<h2>{H(s["h"])}</h2>' + ''.join(f'<p>{H(p)}</p>' for p in s['p']) for s in w['sections'])
        nl = ''.join(card(byid[i], '../../') for i in w.get('news', []) if i in byid)
        body = f'''<p class="wmeta">{wk_range(w)}のAIニュースから・{fmt(w["date"])}公開</p>
<p class="lead">{H(w["lead"])}</p>
<section class="points"><h2>今週の3行まとめ</h2><ol>{''.join(f'<li>{H(p)}</li>' for p in w["points"])}</ol></section>
<section class="read article">{secs}</section>
{f'<section class="sec"><h2 class="dhead">この解説で取り上げたニュース</h2><div class="list">{nl}</div></section>' if nl else ''}
<p class="tolink"><a href="../">これまでの週の解説 →</a></p>'''
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': w['title'], 'datePublished': w['date'], 'description': w['lead'],
              'author': {'@type': 'Organization', 'name': NAME, 'url': SITE}}
        write(f'weekly/{w["id"]}/index.html', page(f'weekly/{w["id"]}/', f'{w["title"]}（{wk_range(w)}のAIニュース解説）｜{NAME}', w['lead'][:120], body, root='../../',
                                                   h1=w['title'], crumbs=[(NAME, './'), ('週の解説', 'weekly/'), (wk_range(w), None)], ld=[ld], og_type='article'))
        urls.append((f'weekly/{w["id"]}/', d_(w['date'])))
    wl = ''.join(f'<a class="wcard" href="{w["id"]}/"><span class="wl">{wk_range(w)}</span><span class="wt">{H(w["title"])}</span><span class="wgo">読む →</span></a>' for w in W)
    write('weekly/index.html', page('weekly/', f'週の解説（1週間のAIニュースを仕事の目線でまとめ）｜{NAME}', '1週間のAIニュースから大事なものを選び、仕事でどう変わるか・何をしておくとよいかを解説します。毎週更新。',
                                    f'<p class="lead">1週間のAIニュースから大事なものを選び、仕事の目線で解説します。毎週はじめに公開します。</p><div class="wlist">{wl}</div>',
                                    root='../', h1='週の解説', crumbs=[(NAME, './'), ('週の解説', None)]))
    urls.append(('weekly/', d_(W[0]['date']) if W else TODAY))

    # ---- このサイトについて ----
    body = f'''<section class="read">
<h2>仕事でAIを使う人のためのニュース</h2><p>AIの新しい機能やサービスは毎日のように発表されますが、英語の発表が多く、自分の仕事に関係あるのかも分かりにくいものです。{NAME}は、仕事でAIを使う人が「何が変わったか」「自分に関係あるか」を短い時間でつかめるようにしたニュースサイトです。</p>
<h2>載せる基準</h2><ul>
<li><b>各社の公式発表で確かめたニュースだけ</b>を載せます。公式ブログ・プレスリリース・リリースノートを読み、確かめた日を各ニュースに書いています。</li>
<li>まとめサイト・SNSのうわさ・リーク情報だけで確かめられない話は載せません。</li>
<li>要約は、出典を読んだうえで自分の言葉で書いています。記事の文章をそのまま写すことはしません。</li>
<li>提供の範囲・料金・日程は変わることがあります。使う前に必ず出典の公式ページを確かめてください。</li></ul>
<h2>更新</h2><p>毎日、朝と夕方の2回、各社の公式発表を確認して新しいニュースを追加します。週に1回、1週間の大事な流れをまとめた「週の解説」を出します。</p>
<h2>運営</h2><p>{NAME}は、暮らしと仕事の小さな道具を集めた<a href="https://hibitool.com/">ひびツール</a>のひとつです。内容の誤りや、取り上げてほしい話題は<a href="https://hibitool.com/contact.html">お問い合わせ</a>からお知らせください。</p>
</section>'''
    write('about/index.html', page('about/', f'このサイトについて（載せる基準・更新）｜{NAME}', f'{NAME}は、仕事でAIを使う人のために、公式発表で確かめたAIニュースを毎日まとめるサイトです。載せる基準と更新のしかた。',
                                   body, root='../', h1='このサイトについて', crumbs=[(NAME, './'), ('このサイトについて', None)]))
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
    print('ok', len(N), 'news,', len(W), 'weekly,', len(urls), 'pages')


if __name__ == '__main__':
    main()
