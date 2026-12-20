"""posts/ フォルダの記事(.md)から、ブログのページ(_site/blog/)を作る。
- ファイル名は「2026-12-20-好きな名前.md」のように日付から始める
- 1行目の「# 〜」が記事のタイトル。2行目以降が本文
- 記事に使う写真は posts/ に入れて、本文に ![](写真のファイル名.jpg) と書く
"""
import html, os, re, shutil
import markdown
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'posts'), os.path.join(ROOT, '_site', 'blog')
IMG = ('.jpg', '.jpeg', '.png', '.webp')

CSS = """:root{color-scheme:dark;--bg:#131313;--ink:#ecebe7;--mute:#8d8c88;--line:#2b2b2a}
*{box-sizing:border-box;min-width:0}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:300 16px/2.1 "Zen Kaku Gothic New",system-ui,sans-serif;letter-spacing:.04em;overflow-x:clip}
a{color:inherit}img{max-width:100%;height:auto;display:block}
:focus-visible{outline:2px solid #fff;outline-offset:2px}
header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(6px)}
header .in{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px max(5vw,16px)}
.logo{font-family:"Shippori Mincho",serif;font-size:18px;font-weight:500;letter-spacing:.2em;text-decoration:none;white-space:nowrap}
.logo small{font-family:"Zen Kaku Gothic New",sans-serif;font-size:12px;color:var(--mute);margin-left:10px;letter-spacing:.2em}
nav{display:flex;gap:4px}nav a{text-decoration:none;padding:10px 12px;font-size:14px;white-space:nowrap;color:var(--mute)}nav a:hover,nav a[aria-current]{color:var(--ink)}
main{max-width:760px;margin:0 auto;padding:clamp(48px,8vw,120px) max(5vw,16px)}
h1,h2,h3{font-family:"Shippori Mincho",serif;font-weight:500;line-height:1.4;letter-spacing:.1em}
h1{font-size:clamp(26px,3.4vw,36px);margin:0 0 12px}
h2{font-size:22px;margin:2.4em 0 .8em}h3{font-size:18px;margin:2em 0 .6em}
time{color:var(--mute);font-size:14px}
.body{margin-top:48px}.body p{margin:0 0 1.6em}
.body img{margin:40px auto}
.body blockquote{margin:0 0 1.6em;padding-left:20px;border-left:1px solid var(--line);color:var(--mute)}
ul.list{list-style:none;margin:48px 0 0;padding:0;border-top:1px solid var(--line)}
ul.list a{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:16px;padding:22px 0;border-bottom:1px solid var(--line);text-decoration:none}
ul.list a:hover b{text-decoration:underline;text-underline-offset:6px}
ul.list b{font-weight:400}
.empty{color:var(--mute);margin-top:48px}
.back{display:inline-block;margin-top:64px;color:var(--mute);text-decoration:none}.back:hover{color:var(--ink)}
footer{padding:32px max(5vw,16px);font-size:13px;color:var(--mute);text-align:center;border-top:1px solid var(--line)}
@media(max-width:600px){ul.list a{grid-template-columns:minmax(0,1fr);gap:0}.logo small{display:none}header .in{flex-wrap:wrap;justify-content:center;row-gap:0;padding:10px 10px 2px}.logo{font-size:16px;letter-spacing:.14em;padding:2px 0}nav{width:100%;justify-content:center;gap:0}nav a{padding:8px 9px;font-size:13px}}"""

def page(title, body, root, blog=True):
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="icon" type="image/png" href="/icons/favicon.png"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500&family=Zen+Kaku+Gothic+New:wght@300;400&display=swap">
<style>{CSS}</style></head><body>
<header><div class="in"><a class="logo" href="{root}">Natsuki Wakasare</a>
<nav aria-label="メニュー"><a href="{root}#works">gallery</a><a href="{root}blog/" aria-current="page">notes</a><a href="{root}#about">profile</a><a href="{root}#contact">contact</a></nav></div></header>
<main>{body}</main>
<footer>© 2026 Natsuki Wakasare　掲載写真・文章の無断転載を禁じます</footer>
<script data-goatcounter="https://vidrotokyo.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body></html>"""

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    names = sorted(os.listdir(SRC)) if os.path.isdir(SRC) else []
    # 記事用の写真は軽くしてコピー（カメラ情報は削除）
    for f in names:
        if f.lower().endswith(IMG):
            im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert('RGB')
            im.thumbnail((1600, 1600), Image.LANCZOS)
            im.save(os.path.join(OUT, f), 'JPEG', quality=84, optimize=True, progressive=True)
    posts = []
    for f in names:
        if not f.lower().endswith('.md') or f.lower() == 'readme.md':
            continue
        m = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})', f)
        date = f'{m[1]}.{int(m[2]):02d}.{int(m[3]):02d}' if m else ''
        slug = os.path.splitext(f)[0]
        text = open(os.path.join(SRC, f), encoding='utf-8-sig').read()
        lines = text.strip().splitlines()
        title = slug
        if lines and lines[0].startswith('#'):
            title, text = lines[0].lstrip('#').strip(), '\n'.join(lines[1:])
        body = markdown.markdown(text, extensions=['nl2br'])
        body = re.sub(r'(<img [^>]*src=")(?!https?:|/)([^"]+)"', lambda x: x[1] + '../' + x[2] + '" loading="lazy"', body)
        d = os.path.join(OUT, slug)
        os.makedirs(d, exist_ok=True)
        art = f'<article><h1>{html.escape(title)}</h1><time>{date}</time><div class="body">{body}</div></article><a class="back" href="../">← notes の一覧へ</a>'
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(f'{title} | Natsuki Wakasare', art, '../../'))
        posts.append((date, slug, title))
    posts.sort(reverse=True)
    if posts:
        items = ''.join(f'<li><a href="{html.escape(s)}/"><time>{d}</time><b>{html.escape(t)}</b></a></li>' for d, s, t in posts)
        lst = f'<ul class="list">{items}</ul>'
    else:
        lst = '<p class="empty">まだ記事はありません。</p>'
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page('notes | Natsuki Wakasare', f'<h1>notes</h1>{lst}', '../'))
    print(f'ブログ記事 {len(posts)} 本')

if __name__ == '__main__':
    build()
