"""photos/ フォルダの写真から公開用のサイト(_site/)を作る。
- 写真は長辺2000px(トップ写真は2560px)に縮小し、位置情報などのカメラ情報を消す
- 並び順は order.txt の順。書かれていない写真は後ろにファイル名順で並ぶ
- トップ写真・プロフィール写真は settings.json で指定
"""
import json, os, shutil
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'photos'), os.path.join(ROOT, '_site')
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff')

settings = json.load(open(os.path.join(ROOT, 'settings.json'), encoding='utf-8'))
key = lambda n: os.path.splitext(n)[0].lower()
files = {key(f): f for f in os.listdir(SRC) if f.lower().endswith(EXT)}
# photos フォルダの外（いちばん上）に入れてしまった写真も作品として扱う
for f in os.listdir(ROOT):
    if f.lower().endswith(EXT) and key(f) not in files:
        files[key(f)] = os.path.join('..', f)

order = []
p = os.path.join(ROOT, 'order.txt')
if os.path.exists(p):
    for line in open(p, encoding='utf-8'):
        k = key(line.strip())
        if k in files and k not in order:
            order.append(k)
order += sorted(k for k in files if k not in order)

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'img', 'th'))
shutil.copy(os.path.join(ROOT, 'index.html'), OUT)
shutil.copytree(os.path.join(ROOT, 'tools'), os.path.join(OUT, 'tools'))
shutil.copytree(os.path.join(ROOT, 'icons'), os.path.join(OUT, 'icons'))
open(os.path.join(OUT, '.nojekyll'), 'w').close()

# 分類は categories.txt（「## 分類名」の下にファイル名を並べる）
cats, cat_of = [], {}
p = os.path.join(ROOT, 'categories.txt')
if os.path.exists(p):
    now = None
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if line.startswith('## '):
            now = line[3:].strip()
            if now and now not in cats:
                cats.append(now)
        elif line and not line.startswith('#') and now:
            k = key(line) if line.lower().endswith(EXT) else line.lower()
            if k in files and now not in cat_of.setdefault(k, []):
                cat_of[k].append(now)
            elif k not in files:
                print(f'categories.txt: {line} という写真が見つかりません')

# トップ写真は1枚でも、リストで複数（順番に切り替わる）でもよい
h = settings.get('hero', [])
heroes = [key(x) for x in ([h] if isinstance(h, str) else h)]
hero = heroes[0] if heroes else ''
portrait = key(settings.get('portrait', ''))
def save(k):
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, files[k]))).convert('RGB')
    size = 2560 if k in heroes else 2000
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(os.path.join(OUT, 'img', k + '.jpg'), 'JPEG', quality=84, optimize=True, progressive=True)
    # 一覧用の小さい版（幅1000pxまで）。拡大表示のときだけ大きい版を読む
    th = im.copy()
    th.thumbnail((1000, 1600), Image.LANCZOS)
    th.save(os.path.join(OUT, 'img', 'th', k + '.jpg'), 'JPEG', quality=80, optimize=True, progressive=True)
    return im.size

sizes = {k: save(k) for k in files}

# プロフィール写真は profile フォルダの写真を優先（一覧には載せない）
portrait_src = None
pdir = os.path.join(ROOT, 'profile')
pf = sorted(f for f in os.listdir(pdir) if f.lower().endswith(EXT)) if os.path.isdir(pdir) else []
if pf:
    im = ImageOps.exif_transpose(Image.open(os.path.join(pdir, pf[0]))).convert('RGB')
    im.thumbnail((1200, 1200), Image.LANCZOS)
    im.save(os.path.join(OUT, 'img', 'profile.jpg'), 'JPEG', quality=86, optimize=True, progressive=True)
    portrait_src = 'img/profile.jpg'
data = {
    'hero': {'src': f'img/{hero}.jpg', 'w': sizes[hero][0], 'h': sizes[hero][1]} if hero in sizes else None,
    'heroes': [{'src': f'img/{k}.jpg', 'w': sizes[k][0], 'h': sizes[k][1]} for k in heroes if k in sizes],
    'portrait': portrait_src or (f'img/{portrait}.jpg' if portrait in sizes else None),
    'cats': cats,
    'works': [{'t': k, 'src': f'img/{k}.jpg', 'th': f'img/th/{k}.jpg', 'w': sizes[k][0], 'h': sizes[k][1], 'c': cat_of.get(k, [])} for k in order],
}
json.dump(data, open(os.path.join(OUT, 'works.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(f'{len(order)} 枚の写真でサイトを作りました')

import blog
blog.build()

# 検索エンジン向けのファイル（robots.txt と sitemap.xml）
SITE = 'https://vidrotokyo.github.io/'
urls = [SITE, SITE + 'blog/'] + [SITE + 'blog/' + d + '/' for d in sorted(os.listdir(os.path.join(OUT, 'blog'))) if os.path.isdir(os.path.join(OUT, 'blog', d))]
open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nDisallow: /tools/\nSitemap: {SITE}sitemap.xml\n')
