"""Public work identities, read-only HTML and offline original share cards."""
import base64
import hashlib
import html
import json
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from fontTools.ttLib import TTFont
import resvg_py

from artwork.generate import _file_lock
from catalog import BASE

from deployment import DEFAULT, PUBLIC_BASE, page_shell, work_id, work_key
CARD_VERSION = '2'
FONT = BASE / 'assets/fonts/NotoSerifCJKsc-Regular.otf'


def public_url(identity, deployment=DEFAULT):
    return deployment.public_url(identity)


@lru_cache(maxsize=1)
def _advances():
    """Read horizontal advances from the single bundled font, never from host fonts."""
    with TTFont(FONT, lazy=True) as face:
        metrics = face['hmtx'].metrics
        units = face['head'].unitsPerEm
        widths = {point: metrics[glyph][0] for point, glyph in face.getBestCmap().items()}
        return widths, units, metrics['.notdef'][0]


class _CardFont:
    def __init__(self, size):
        self.size = size

    def getlength(self, text):
        widths, units, fallback = _advances()
        return sum(widths.get(ord(ch), fallback) for ch in text) * self.size / units


@lru_cache(maxsize=24)
def font(size):
    return _CardFont(size)


def title_lines(title, size, width=660):
    """Wrap words where possible; CJK and long single tokens remain bounded."""
    lines, line = [], ''
    for char in ' '.join(str(title).split()):
        if line and font(size).getlength(line + char) > width:
            split = line.rfind(' ')
            if split > len(line) // 2:
                lines.append(line[:split])
                line = line[split + 1:] + char
            else:
                lines.append(line)
                line = char
        else:
            line += char
    if line:
        lines.append(line)
    return lines


def card_layout(title):
    for size in range(54, 19, -2):
        lines = title_lines(title, size)
        if len(lines) * (size + 15) <= 350:
            return size, lines
    lines = title_lines(title, 20)[:10]
    if len(title_lines(title, 20)) > 10:
        lines[-1] = lines[-1].rstrip()[:-1] + '…'
    return 20, lines


@lru_cache(maxsize=256)
def plate_png(svg):
    # Generated plates contain no text. Scanning host fonts here is unnecessary,
    # expensive and makes an offline build depend on the host's installed fonts.
    return resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True)


def plate_image(svg, x, y, width, height):
    # Keep each plate in its own image so definitions and IDs cannot collide.
    data = base64.b64encode(plate_png(svg)).decode('ascii')
    return (f'<image x="{x}" y="{y}" width="{width}" height="{height}" '
            f'xlink:href="data:image/png;base64,{data}"/>')


def render_panel(width, height, elements, *, text=False):
    markup = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
              f'width="{width}" height="{height}"><rect width="100%" height="100%" fill="#161e2b"/>'
              + ''.join(elements) + '</svg>')
    options = {'font_files': [str(FONT)]} if text else {}
    return resvg_py.svg_to_bytes(svg_string=markup, skip_system_fonts=True, **options)


def _label(x, top, size, value, color):
    # The Noto Serif CJK ascender is 1.151 em. SVG positions text by its baseline.
    value = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]', '\ufffd', value)
    return (f'<text x="{x}" y="{top + round(size * 1.151)}" font-size="{size}" '
            f'font-family="Noto Serif CJK SC" fill="{color}">{html.escape(value)}</text>')


def card_bytes(row, svg):
    parts = [plate_image(svg, 790, 70, 360, 480),
             _label(64, 44, 28, 'Spinning Top', '#c4a574')]
    title = row.get('title_zh') or row.get('title') or 'Untitled'
    size, lines = card_layout(title)
    top = 145 + (350 - len(lines) * (size + 15)) // 2
    for line in lines:
        parts.append(_label(64, top, size, line, '#f5f0e8'))
        top += size + 15
    year = row.get('year')
    if isinstance(year, int) and not isinstance(year, bool) and 1 <= year <= 9999:
        parts.append(_label(66, 535, 25, str(year), '#c4a574'))
    return render_panel(1200, 630, parts, text=True)


@lru_cache(maxsize=1)
def font_hash():
    return hashlib.sha256(FONT.read_bytes()).hexdigest()


def ensure_card(row, svg, directory):
    title = row.get('title_zh') or row.get('title') or 'Untitled'
    digest = hashlib.sha256(json.dumps([CARD_VERSION, title, row.get('year'), svg, font_hash()],
                                     ensure_ascii=False).encode('utf-8')).hexdigest()
    directory = Path(directory)
    name = digest + '.png'
    path = directory / name
    # Same lock protocol as artwork; atomically publish a complete image.
    if path.is_file():
        return name
    data = card_bytes(row, svg)
    with _file_lock(directory / '.share.lock'):
        if not path.is_file():
            temporary = directory / ('.card-' + digest + '.tmp')
            try:
                temporary.write_bytes(data)
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
    return name


def work_html(template, row=None, image_url=None, static=False, home=None, deployment=DEFAULT):
    """Crawler-visible metadata and content; JSON data never executes as code."""
    template = page_shell(template, deployment, static, home if home is not None else (deployment.base_path if static else '/'))
    row = dict(row or {})
    valid = bool(row.get('id')) and not row.get('unavailable')
    title = row.get('title_zh') or row.get('title') or 'Work unavailable · 作品不可用'
    e = lambda value: html.escape(str(value), quote=True)
    head = '<meta data-work-meta name="robots" content="' + deployment.frontend()['index_robots' if valid else 'missing_robots'] + '">'
    if valid:
        url = public_url(row['id'], deployment)
        description = title + ' · Spinning Top'
        head += '\n<link data-work-meta rel="canonical" href="' + e(url) + '">'
        fields = {'og:type': 'website', 'og:site_name': 'Spinning Top', 'og:title': title,
                  'og:description': description, 'og:url': url, 'og:image': image_url,
                  'og:image:width': '1200', 'og:image:height': '630', 'og:image:type': 'image/png',
                  'og:image:alt': description, 'twitter:card': 'summary_large_image',
                  'twitter:title': title, 'twitter:description': description, 'twitter:image': image_url,
                  'twitter:image:alt': description}
        for key, value in fields.items():
            if value:
                attr = 'name' if key.startswith('twitter:') else 'property'
                head += f'\n<meta data-work-meta {attr}="{key}" content="{e(value)}">'
    else:
        row.update(unavailable=True, title=title, intro_en='This work is unavailable. Return to today or explore explicitly. / 作品已移除或链接无效，请主动返回今日或自由探索。')
    row.update(mode='shared', date=None, detail_status='ready')
    encoded = json.dumps(row, ensure_ascii=False).replace('<', '\\u003c').replace('&', '\\u0026')
    head += '\n<script type="application/json" id="sharedWork">' + encoded + '</script>'
    result = template.replace('<!-- SHARE_HEAD -->', head).replace('<title>Spinning Top</title>', '<title>' + e(title) + ' · Spinning Top</title>')
    result = result.replace('>即将开场</h2>', '>' + e(title) + '</h2>')
    result = result.replace('>请稍候。</p>', '>' + e(row.get('intro_zh') or row.get('intro_en') or '') + '</p>')
    year = row.get('year')
    if isinstance(year, int) and not isinstance(year, bool) and 1 <= year <= 9999:
        result = result.replace('id="yearChip" class="year" hidden></p>', f'id="yearChip" class="year">{year}</p>')
    sources = []
    for source in (row.get('intro_source'), row.get('wiki_url')):
        try:
            parsed = urlsplit(source) if isinstance(source, str) else None
            safe = parsed and parsed.scheme in ('https', 'http') and parsed.netloc
        except ValueError:
            safe = False
        if safe and source not in sources:
            sources.append(source)
    if sources:
        result = re.sub(r'(<a id="introSource"[^>]*?) hidden>',
                        lambda match: match[1] + ' href="' + e(sources[0]) + '">', result, count=1)
    if valid:
        labels = ('Synopsis source / 简介来源', 'Work article / 作品条目')
        links = ' · '.join('<a href="' + e(source) + '">' + labels[index] + '</a>' for index, source in enumerate(sources))
        attribution = '<noscript><p class="share-help" id="sharedTextCredit">' + (links or 'Source unavailable / 暂无来源')
        if sources:
            attribution += ('<br>Wikipedia contributors / 维基百科贡献者 · '
                            '<a rel="license" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.'
                            ' Excerpts may be abridged or translated / 摘要可能经过截取或翻译。')
        attribution += '</p></noscript>'
        result = result.replace('<details id="original"', attribution + '\n        <details id="original"', 1)
    result = result.replace('id="artwork" alt=', 'id="artwork" src="' + e(row.get('artwork_url') or (deployment.frontend(static)['artwork_path'] + 'base.svg')) + '" alt=')
    result = result.replace('id="card" aria-busy="true"', 'id="card" aria-busy="false"')
    return result
