#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static site builder for gemtour.lk

    python3 build.py           # build into public/
    python3 build.py --fast    # skip image processing (reuse existing files)

No framework and no build step on the server: Vercel just serves public/.
Every photo is graded once, then cut into purpose-made crops (tall / card /
wide / square / full) at several widths in AVIF + WebP with a JPEG fallback.
Nothing is ever enlarged past the pixels the original really has.
"""
import os, sys, shutil, base64, io, json, html, re, hashlib, math
from datetime import date
from urllib.parse import quote
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageStat

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import content as C

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
PHOTOS_IN = os.path.join(SRC, "photos")
OUT = os.path.join(ROOT, "public")
IMG_OUT = os.path.join(OUT, "img")

# name -> (aspect ratio, widths). The sources are tall phone portraits, so each
# place a photo appears gets a crop made for that box instead of a huge file
# that the browser has to throw most of away. Variants are only encoded when a
# page actually asks for them, so unused crops cost nothing.
CROPS = {
    "tall": (4 / 5, [400, 640, 960],  640),    # arch heroes, polaroids      (ratio, widths, jpeg fallback width)
    "card": (4 / 3, [440, 720, 1000], 720),    # tour / guide cards
    "wide": (16 / 9, [720, 1200],     1200),   # article banners
    "sq":   (1.0,   [88, 176, 264],   176),    # avatars
    "full": (None,  [480, 800, 1200], 800),    # uncropped: gallery + lightbox
}
AVIF_MAX = {"full": 800}                       # the 1200px lightbox copy is WebP only
OG = (1200, 630)                               # social share image

# Where the subject sits in each photo: (x, y) as a fraction of width/height.
FOCUS = {
    "pit-site": (.5, .45), "gravel-washing": (.5, .50), "sinharaja": (.5, .40),
    "shaft-descent": (.5, .45), "guests-harindu": (.5, .36), "lapidary-loupe": (.5, .42),
    "rough-sapphires": (.6, .42), "miner-stones": (.5, .45), "lapidary-shop": (.5, .42),
    "harindu": (.71, .27),
}
# Photos that are too small to run large are only ever cut as avatars.
AVATAR_ONLY = {"harindu"}

FAST = "--fast" in sys.argv
SITE, S = C.SITE, C.SITE
TODAY = date.today().isoformat()


# ============================================================ images
def grade(im):
    """One gentle, consistent grade so phone photos from different days sit together.

    Lifts under-exposed frames toward a comfortable mid-tone, then adds a touch
    of colour and contrast. Deliberately subtle: it should look like a good
    photo, not an edited one.
    """
    small = im.convert("L").resize((64, 64))
    mean = ImageStat.Stat(small).mean[0] / 255
    if mean < 0.43:
        g = max(0.84, math.log(0.43) / math.log(max(mean, 0.05)))
        lut = [int(255 * ((i / 255) ** g) + .5) for i in range(256)]
        im = im.point(lut * 3)
    im = ImageEnhance.Color(im).enhance(1.07)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return im


def sharpen(im, w):
    """Downscaling softens an image; put a little bite back, scaled to the size."""
    return im.filter(ImageFilter.UnsharpMask(radius=0.55 if w < 600 else 0.85, percent=48, threshold=3))


def save(img, dst, fmt, q):
    if not (FAST and os.path.exists(dst)):
        if fmt == "webp":
            img.save(dst, "WEBP", quality=q, method=6)
        elif fmt == "avif":
            img.save(dst, "AVIF", quality=q)
        else:
            img.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
    return os.path.getsize(dst)


def crop_box(im, ratio, focus):
    ow, oh = im.size
    cw, ch = ow, round(ow / ratio)
    if ch > oh:
        ch, cw = oh, round(oh * ratio)
    fx, fy = focus
    left = max(0, min(ow - cw, round(ow * fx - cw / 2)))
    top = max(0, min(oh - ch, round(oh * fy - ch / 2)))
    return im.crop((left, top, left + cw, top + ch))


PHOTO = {}      # key -> loaded + graded photo
MANIFEST = {}   # key -> metadata (alt, caption, plate flag)
STATS = {"bytes": 0, "files": 0}


def load_photos():
    os.makedirs(IMG_OUT, exist_ok=True)
    for key, (fname, alt, cap) in C.PHOTOS.items():
        path = os.path.join(PHOTOS_IN, fname)
        if not os.path.exists(path):
            # accept the same name with another extension (.png, .jpeg, .webp ...)
            stem = os.path.splitext(fname)[0]
            for ext in (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".heic"):
                if os.path.exists(os.path.join(PHOTOS_IN, stem + ext)):
                    path = os.path.join(PHOTOS_IN, stem + ext); break
        if not os.path.exists(path):
            MANIFEST[key] = {"plate": True, "alt": alt, "caption": cap}
            print(f"  {key:16s} -- no photo yet, using illustration ({fname})")
            continue
        with open(path, "rb") as fh:
            tag = hashlib.sha256(fh.read()).hexdigest()[:8]
        raw = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        ow, oh = raw.size
        tiny = raw.resize((16, max(1, round(16 * oh / ow))), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
        b = io.BytesIO(); tiny.save(b, "JPEG", quality=40)
        MANIFEST[key] = {"alt": alt, "caption": cap, "w": ow, "h": oh, "tag": tag, "path": path,
                         "lqip": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(),
                         "variants": {}}
        small = " (small source: avatar only)" if key in AVATAR_ONLY else ""
        print(f"  {key:16s} {ow}x{oh}{small}")


def _graded(key):
    if key not in PHOTO:
        PHOTO[key] = grade(ImageOps.exif_transpose(Image.open(MANIFEST[key]["path"])).convert("RGB"))
    return PHOTO[key]


def variant(key, name):
    """AVIF + WebP at several widths and one JPEG fallback, encoded on first use.
    Never enlarges beyond the pixels the original really has."""
    m = MANIFEST[key]
    if name in m["variants"]:
        return m["variants"][name]
    if key in AVATAR_ONLY and name != "sq":
        name = "sq"
        if name in m["variants"]:
            return m["variants"][name]
    ratio, widths, fb_w = CROPS[name]
    im = _graded(key)
    if name == "sq":   # avatars: a tight face crop, not the whole frame
        iw, ih = im.size; side = min(iw, ih, 340); fx, fy = FOCUS.get(key, (.5, .5))
        l = max(0, min(iw - side, round(iw * fx - side / 2))); t = max(0, min(ih - side, round(ih * fy - side / 2)))
        src = im.crop((l, t, l + side, t + side))
    else:
        src = crop_box(im, ratio, FOCUS.get(key, (.5, .5))) if ratio else im
    sw, sh = src.size
    ws = sorted({min(w, sw) for w in widths})
    v = {"w": sw, "h": sh, "avif": [], "webp": []}
    for w in ws:
        r = sharpen(src.resize((w, round(sh * w / sw)), Image.LANCZOS) if w != sw else src.copy(), w)
        for fmt, q in (("avif", 50), ("webp", 76)):
            if fmt == "avif" and w > AVIF_MAX.get(name, 99999):
                continue
            fn = f"{key}-{name}{w}.{m['tag']}.{fmt}"
            STATS["bytes"] += save(r, os.path.join(IMG_OUT, fn), fmt, q); STATS["files"] += 1
            v[fmt].append((f"/img/{fn}", w))
    fw = min(ws, key=lambda x: abs(x - min(fb_w, sw)))
    r = sharpen(src.resize((fw, round(sh * fw / sw)), Image.LANCZOS) if fw != sw else src.copy(), fw)
    fn = f"{key}-{name}{fw}.{m['tag']}.jpg"
    STATS["bytes"] += save(r, os.path.join(IMG_OUT, fn), "jpg", 80); STATS["files"] += 1
    v["fallback"] = f"/img/{fn}"
    m["variants"][name] = v
    return v


def og_image(key):
    """1200x630 JPEG for link previews (only made for photos a page shares)."""
    m = MANIFEST.get(key)
    if not m or m.get("plate") or key in AVATAR_ONLY:
        key = "pit-site"; m = MANIFEST[key]
    if "og" not in m:
        og = crop_box(_graded(key), OG[0] / OG[1], FOCUS.get(key, (.5, .5))).resize(OG, Image.LANCZOS)
        fn = f"og-{key}.{m['tag']}.jpg"
        STATS["bytes"] += save(sharpen(og, 1200), os.path.join(IMG_OUT, fn), "jpg", 82); STATS["files"] += 1
        m["og"] = f"/img/{fn}"
    return m["og"]


def srcset(pairs):
    return ", ".join(f"{u} {w}w" for u, w in pairs)


ART_SVG = {
    "bopath-ella": open(os.path.join(SRC, "static", "waterfall-art.svg"), encoding="utf8").read(),
}


def picture(key, sizes="100vw", ratio="", cls="", eager=False, alt=None, crop=None):
    """<picture> inside a .ph box. crop in {None, tall, card, wide, sq}."""
    m = MANIFEST.get(key)
    if not m:
        return f'<div class="ph {ratio} {cls}"></div>'
    if m.get("plate"):
        return (f'<div class="ph plate {ratio} {cls}" role="img" aria-label="{html.escape(m["alt"], quote=True)}">'
                f'{ART_SVG.get(key, "")}</div>')
    v = variant(key, crop or "full")
    a = html.escape(alt if alt is not None else m["alt"], quote=True)
    load = 'loading="eager" fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return (
        f'<div class="ph {ratio} {cls}"><picture>'
        f'<source type="image/avif" srcset="{srcset(v["avif"])}" sizes="{sizes}">'
        f'<source type="image/webp" srcset="{srcset(v["webp"])}" sizes="{sizes}">'
        f'<img src="{v["fallback"]}" alt="{a}" width="{v["w"]}" height="{v["h"]}" {load} '
        f'style="background-image:url({m["lqip"]})"></picture></div>'
    )


def full_url(key):
    """Biggest WebP of the uncropped photo, for the lightbox."""
    return variant(key, "full")["webp"][-1][0]


# ============================================================ fragments
FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,800;1,9..144,500;1,9..144,700"
         "&family=Karla:wght@400;600;700;800&family=Caveat:wght@700&display=swap")
WA_PATH = '<path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35zM12 2C6.48 2 2 6.48 2 12c0 1.97.52 3.82 1.44 5.42L2 22l4.73-1.39A9.95 9.95 0 0 0 12 22c5.52 0 10-4.48 10-10S17.52 2 12 2zm0 18c-1.73 0-3.34-.47-4.72-1.3l-.34-.2-3.51 1.03 1.04-3.43-.22-.35A7.94 7.94 0 0 1 4 12c0-4.42 3.58-8 8-8s8 3.58 8 8-3.58 8-8 8z"/>'
LOGO = '<svg viewBox="0 0 48 48" aria-hidden="true"> <circle cx="24" cy="24" r="22" fill="#2E4F35"/> <circle cx="24" cy="24" r="18.5" fill="none" stroke="#E7C3A0" stroke-width="1" stroke-dasharray="2 2"/> <path d="M8 31 L17 20 L22 26 L28 17 L40 31 Z" fill="#B5502A"/> <path d="M24 9 L30 14 L28 20 H20 L18 14 Z" fill="#6C8FE0" stroke="#fff" stroke-width=".8"/> <path d="M18 14 H30 M24 9 L22 14 L24 20 L26 14 Z" stroke="#fff" stroke-width=".6" fill="none"/> <circle cx="35" cy="14" r="3" fill="#E7C3A0"/> </svg>'
TEAR_PATH = 'M0 18 L40 10 L85 20 L130 8 L180 19 L230 12 L270 22 L320 9 L370 18 L420 11 L470 21 L520 7 L575 17 L620 12 L670 22 L720 9 L770 19 L820 10 L870 20 L915 8 L965 18 L1010 12 L1060 22 L1110 10 L1160 19 L1200 12 V34 H0 Z'
TEAR = ('<svg class="tear" viewBox="0 0 1200 34" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="' + TEAR_PATH + '" fill="#EDE1CE"/></svg>')
STAMP = '<svg class="stamp" viewBox="0 0 160 160" aria-hidden="true"> <defs><path id="circ" d="M80 80 m-58 0 a58 58 0 1 1 116 0 a58 58 0 1 1 -116 0"/></defs> <circle cx="80" cy="80" r="74" fill="none" stroke="currentColor" stroke-width="3"/> <circle cx="80" cy="80" r="66" fill="none" stroke="currentColor" stroke-width="1.2"/> <circle cx="80" cy="80" r="42" fill="none" stroke="currentColor" stroke-width="1.2"/> <text font-family="Karla, sans-serif" font-weight="800" font-size="13" letter-spacing="3.2" fill="currentColor"><textPath href="#circ">RATNAPURA &#8226; CITY OF GEMS &#8226; SRI LANKA &#8226;</textPath></text> <path d="M80 54 L96 66 L91 92 H69 L64 66 Z" fill="none" stroke="currentColor" stroke-width="2.2"/> <path d="M64 66 H96 M80 54 L74 66 L80 92 L86 66 Z" fill="none" stroke="currentColor" stroke-width="1.4"/> <text x="80" y="110" text-anchor="middle" font-family="Fraunces, serif" font-weight="800" font-size="11" fill="currentColor">GEM COUNTRY</text> </svg>'

GEM_SVGS = {
 "sapphire-blue": '<path d="M12 8h24l8 10-20 20L4 18z" fill="#2B4D96"/><path d="M4 18h40M12 8l4 10-4 0M36 8l-4 10 4 0M16 18l8 20 8-20" stroke="#A9C0EE" stroke-width="1.2" fill="none"/>',
 "padparadscha": '<path d="M12 8h24l8 10-20 20L4 18z" fill="#E4825C"/><path d="M4 18h40M16 18l8 20 8-20" stroke="#FBD9C8" stroke-width="1.2" fill="none"/><path d="M12 8h12l-8 10z" fill="#EFA98A"/>',
 "ruby": '<ellipse cx="24" cy="24" rx="19" ry="15" fill="#A11B38"/><ellipse cx="24" cy="24" rx="11" ry="8" fill="none" stroke="#E8788F" stroke-width="1.2"/><path d="M5 24h38M24 9v30M11 13l26 22M37 13L11 35" stroke="#C7405C" stroke-width=".9"/>',
 "sapphire-yellow": '<path d="M24 4l17 10v20L24 44 7 34V14z" fill="#D9A520"/><path d="M7 14l17 10 17-10M24 24v20M7 34l17-10 17 10" stroke="#F7E3A6" stroke-width="1.2" fill="none"/>',
 "cats-eye": '<defs><linearGradient id="ce" x1="0" x2="1"><stop offset=".4" stop-color="#8F6B22" stop-opacity="0"/><stop offset=".5" stop-color="#FFF3CC"/><stop offset=".6" stop-color="#8F6B22" stop-opacity="0"/></linearGradient></defs><ellipse cx="24" cy="24" rx="14" ry="19" fill="#9A7A2E"/><ellipse cx="24" cy="24" rx="14" ry="19" fill="url(#ce)"/>',
 "moonstone": '<ellipse cx="24" cy="24" rx="18" ry="15" fill="#DDE4EC"/><ellipse cx="20" cy="20" rx="10" ry="6" fill="#9FBDE8" opacity=".75"/><ellipse cx="17" cy="18" rx="4" ry="2" fill="#fff"/>',
 "spinel": '<path d="M24 5l15 12-15 26L9 17z" fill="#C2436A"/><path d="M9 17h30M24 5l-5 12 5 26 5-26-5-12" stroke="#F0A6BC" stroke-width="1.1" fill="none"/>',
 "garnet": '<path d="M24 6l14 7v16l-14 9-14-9V13z" fill="#7A2E1E"/><path d="M10 13l14 8 14-8M24 21v17" stroke="#C97A62" stroke-width="1.2" fill="none"/><circle cx="24" cy="21" r="3" fill="#E3A58F" opacity=".6"/>',
}





# ============================================================ small helpers
def wa(msg):
    return f'https://wa.me/{S["phone_wa"]}?text={quote(msg)}'


def money(n):
    return f'<span class="price"><small>$</small>{n}</span>'


def first_sentence(text, limit=165):
    m = re.match(r"(.+?[.!?])(\s|$)", text.strip())
    s = m.group(1) if m else text
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def og_of(key):
    return og_image(key)


# Per-tour presentation details (the facts themselves live in content.py).
TOURMETA = {
    "ratnapura-gem-mine-tour":   {"kick": "Half day · Gem tour",    "dur": "~4 hrs",   "rc": "",      "second": "rough-sapphires", "cap": "straight from the pit!",
        "blurb": "Step into a working pit, wash the gem gravel by hand and watch a cutter bring rough stones to life.",
        "incl": ["Working gem pit visit (climbing down is optional)", "Washing river gravel with the miners", "Lapidary cutting &amp; polishing workshop", "King coconut or Ceylon tea"]},
    "gem-mine-and-waterfall-day": {"kick": "Full day · Combo",       "dur": "Full day", "rc": "blue",  "second": "pit-site",        "cap": "morning in the pit",
        "blurb": "The gem tour in the morning, then cool off at the leaf-shaped waterfall in the afternoon.",
        "incl": ["Everything in the Gem Mine Tour", "Bopath Ella Waterfall with tickets", "Time to swim in the natural pools", "One private car for the whole day"]},
    "sinharaja-rainforest-tour": {"kick": "Full day · Rainforest",  "dur": "~7 hrs",   "rc": "green", "second": "guests-harindu",  "cap": "your guide",
        "blurb": "Trek Sri Lanka&rsquo;s UNESCO-listed rainforest with a naturalist guide: endemic birds, giant trees and hidden falls.",
        "incl": ["Certified naturalist guide", "Forest entrance fee covered", "Waterfalls &amp; an optional swim", "Leech socks provided"]},
    "bopath-ella-waterfall-tour": {"kick": "Half day · Waterfall",   "dur": "~4 hrs",   "rc": "green", "second": "guests-harindu",  "cap": "your guide",
        "blurb": "A 40-minute drive through villages to the famous leaf-shaped cascade. Swim, relax and take photos.",
        "incl": ["Pickup from Ratnapura city", "Waterfall entrance tickets", "Free time to swim &amp; explore", "No hiking experience needed"]},
}
SHORTCAP = {
    "pit-site": "the pit", "rough-sapphires": "rough & ready", "shaft-descent": "down we go",
    "gravel-washing": "illam washing", "lapidary-loupe": "up close", "sinharaja": "Sinharaja",
    "miner-stones": "sorting the find", "lapidary-shop": "new friends &#9829;", "guests-harindu": "ready to roll!",
}
NOTE_HAND = {  # handwritten line above each tour title
    "ratnapura-gem-mine-tour": "The classic!", "gem-mine-and-waterfall-day": "Mud and then a swim",
    "sinharaja-rainforest-tour": "Out into the green", "bopath-ella-waterfall-tour": "Time to cool off",
}


# ============================================================ layout
def layout(*, title, desc, path, body, schema=None, og_img="pit-site", noindex=False):
    url = S["domain"] + path
    og = S["domain"] + og_of(og_img)
    links = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if path.startswith(href) else ""}>{label}</a></li>'
        for label, href in C.NAV)
    schema_tags = "".join(
        '<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + '</script>'
        for b in (schema or []))
    ask = wa("Hi Harindu! I would like to ask about a tour.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{url}">{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="{S['name']}">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2A1C12">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/css/site.css">
{schema_tags}
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <symbol id="wa" viewBox="0 0 24 24">{WA_PATH}</symbol>
</defs></svg>
<a class="skip" href="#main">Skip to content</a>

<div class="strip"><div class="wrap">
  <span>Private tours from Ratnapura &middot; <b>one flat price for 1&ndash;3 guests</b> &middot; pay on the day</span>
  <span class="hide-sm">WhatsApp Harindu: <a href="{wa('Hi Harindu!')}">{S['phone_display']}</a></span>
</div></div>

<nav class="nav" id="nav" aria-label="Main">
  <div class="wrap">
    <a class="brand" href="/" aria-label="{S['name']} home">{LOGO}<span><b>Summer Ridge</b><small>Travels &middot; Ratnapura</small></span></a>
    <ul class="nav-links" id="navLinks">{links}</ul>
    <a class="btn btn-earth btn-sm" href="/#plan">Plan my trip</a>
    <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="navLinks"><span></span><span></span><span></span><span class="sr">Menu</span></button>
  </div>
</nav>

<main id="main">
{body}
</main>

<footer class="footer">
  <div class="wrap">
    <div class="grid">
      <div>
        <a class="brand" href="/">{LOGO}<span><b>Summer Ridge</b><small>Travels &middot; Ratnapura</small></span></a>
        <p>Gem mine tours, rainforest treks and waterfall days from Ratnapura, Sri Lanka, with local host {S['host']}.</p>
      </div>
      <div><h4>Tours</h4><ul>
        {''.join(f'<li><a href="/tours/{t["slug"]}/">{t["nav"]}</a></li>' for t in C.TOURS)}
      </ul></div>
      <div><h4>Guides</h4><ul>
        {''.join(f'<li><a href="/guides/{g["slug"]}/">{g["nav"]}</a></li>' for g in C.GUIDES)}
        <li><a href="/about/">About Harindu</a></li>
      </ul></div>
      <div><h4>Say hello</h4><ul>
        <li>WhatsApp: <a href="{wa('Hi Harindu!')}">{S['phone_display']}</a></li>
        <li>Email: <a href="mailto:{S['email']}">{S['email']}</a></li>
        <li>{S['city']}, {S['region']}, Sri Lanka</li>
      </ul></div>
    </div>
    <div class="bottom"><span>&copy; {date.today().year} Summer Ridge Travels &middot; {S['host']}</span><span>Made in the City of Gems &#9670;</span></div>
  </div>
</footer>

<div class="dock">
  <div><b>From $40 per group</b><small>1&ndash;3 guests &middot; pickup included</small></div>
  <a class="btn btn-wa btn-sm" href="{ask}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Ask</a>
</div>
<script src="/js/site.js" defer></script>
</body>
</html>"""


def crumbs(items):
    out = []
    for i, (label, href) in enumerate(items):
        last = i == len(items) - 1
        out.append(f'<span aria-current="page">{label}</span>' if last or not href
                   else f'<a href="{href}">{label}</a>')
        if not last:
            out.append("<i>/</i>")
    return f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb">{"".join(out)}</nav></div>'


def crumb_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n,
                 **({"item": S["domain"] + h} if h else {})}
                for i, (n, h) in enumerate(items)]}


def faq_schema(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                           for q, a in pairs]}


BIZ = {
    "@context": "https://schema.org", "@type": "TravelAgency",
    "@id": S["domain"] + "/#business",
    "name": S["name"], "url": S["domain"],
    "description": "Private gem mine tours, rainforest treks and waterfall trips from Ratnapura, Sri Lanka.",
    "telephone": "+" + S["phone_wa"], "email": S["email"],
    "priceRange": "$$",
    "address": {"@type": "PostalAddress", "addressLocality": S["city"],
                "addressRegion": S["region"], "addressCountry": S["country"]},
    "geo": {"@type": "GeoCoordinates", "latitude": S["lat"], "longitude": S["lng"]},
    "areaServed": {"@type": "City", "name": "Ratnapura"},
    "founder": {"@type": "Person", "name": S["host"]},
    "knowsLanguage": ["en", "ta"],
}


def tour_schema(t):
    return {
        "@context": "https://schema.org", "@type": "TouristTrip",
        "name": t["name"], "description": t["meta"],
        "url": f'{S["domain"]}/tours/{t["slug"]}/',
        "image": S["domain"] + og_of(t["hero"]),
        "touristType": "Cultural and nature travellers",
        "itinerary": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": h} for i, (h, _) in enumerate(t["itinerary"])]},
        "provider": {"@id": S["domain"] + "/#business"},
        "offers": {"@type": "Offer", "price": t["price"], "priceCurrency": "USD",
                   "availability": "https://schema.org/InStock",
                   "url": f'{S["domain"]}/tours/{t["slug"]}/',
                   "description": f'Total price for a group of up to 3 guests. {t["duration"]}.'},
    }


# ============================================================ shared blocks
def pkg_card(t, sizes="(min-width:1100px) 275px, (min-width:760px) 46vw, 92vw"):
    m = TOURMETA[t["slug"]]
    inc = "".join(f"<li>{x}</li>" for x in m["incl"])
    gyg = (f'<a class="gyg" href="{t["gyg"]}" target="_blank" rel="noopener">Also bookable on GetYourGuide &#8599;</a>'
           if t.get("gyg") else '<span class="gyg">Book directly with Harindu</span>')
    msg = f"Hi Harindu! I would like to book the {t['name']} (${t['price']} for up to 3 guests). Which dates are free?"
    return f"""<article class="pkg">
  <div class="pkg-media">{picture(t['photo'], sizes=sizes, crop='card')}
    <span class="ribbon {m['rc']}">{t['badge']}</span><span class="dur">&#9201; {m['dur']}</span></div>
  <div class="pkg-body">
    <span class="pkg-kicker">{m['kick']}</span>
    <h3><a href="/tours/{t['slug']}/">{t['h1']}</a></h3>
    <p>{m['blurb']}</p>
    <ul class="incl">{inc}</ul>
    <div class="price-row">{money(t['price'])}<span class="price-note">total for<br>1&ndash;3 guests</span></div>
    <div class="pkg-actions">
      <a class="btn btn-line" href="/tours/{t['slug']}/">Full details</a>
      <a class="btn btn-wa" href="{wa(msg)}" target="_blank" rel="noopener">Book</a>
    </div>
    {gyg}
  </div>
</article>"""


def guide_card(g):
    return f"""<article class="pkg">
  <div class="pkg-media">{picture(g['hero'], sizes="(min-width:1100px) 370px, (min-width:760px) 46vw, 92vw", crop='card')}
    <span class="ribbon green">Guide</span></div>
  <div class="pkg-body">
    <span class="pkg-kicker">{g['kicker']}</span>
    <h3><a href="/guides/{g['slug']}/">{g['h1']}</a></h3>
    <p>{first_sentence(g['standfirst'], 150)}</p>
    <span class="more">Read the guide &rarr;</span>
  </div>
</article>"""


def planner_block():
    opts = "".join(
        f'<label class="opt"><input type="radio" name="tour" value="{t["slug"]}"'
        f'{" checked" if i == 0 else ""} data-price="{t["price"]}" data-name="{html.escape(t["name"], quote=True)}">'
        f'<span>{t["nav"]}<small>{t["duration"]} &middot; ${t["price"]}</small></span></label>'
        for i, t in enumerate(C.TOURS))
    guests = "".join(
        f'<label class="opt"><input type="radio" name="guests" value="{g}"{" checked" if g == "2" else ""}>'
        f'<span>{g}</span></label>' for g in ["1", "2", "3", "4+"])
    return f"""
<section class="sec plan" id="plan">
 <div class="wrap">
  <div class="sec-head">
    <span class="kicker">Plan &amp; book</span>
    <h2 class="h2">Build your day, <em>get a straight price</em></h2>
    <p class="lead">Pick a tour, a date and a pickup point. Everything you choose is written into a WhatsApp message for Harindu, who replies with availability. No booking fee, no deposit, no card details.</p>
  </div>
  <div class="plan-grid">
    <form class="form" id="planner" onsubmit="return false">
      <div><span class="flabel">1 &middot; Which tour</span><div class="opt-grid">{opts}</div></div>
      <div><span class="flabel">2 &middot; How many of you</span><div class="guests">{guests}</div></div>
      <div><span class="flabel">3 &middot; When and where</span>
        <div class="fields">
          <label class="field"><span class="sr">Preferred date</span><input type="date" id="f-date"></label>
          <label class="field"><span class="sr">Pickup</span>
            <select id="f-pickup">
              <option value="Ratnapura city">Pickup: Ratnapura city (free)</option>
              <option value="Pelmadulla / Kuruwita / Balangoda">Pickup: nearby town (small fee)</option>
              <option value="Colombo">Pickup: Colombo</option>
              <option value="Galle / south coast">Pickup: Galle / south coast</option>
              <option value="Ella / hill country">Pickup: Ella / hill country</option>
              <option value="Udawalawe">Pickup: Udawalawe</option>
              <option value="Somewhere else">Pickup: somewhere else</option>
            </select></label>
          <label class="field"><span class="sr">Your name</span><input type="text" id="f-name" placeholder="Name (optional)" autocomplete="name"></label>
          <label class="field"><span class="sr">Hotel</span><input type="text" id="f-hotel" placeholder="Hotel (optional)"></label>
          <label class="field full"><span class="sr">Notes</span><textarea id="f-note" placeholder="Anything Harindu should know? Children, timing, a tight connection&hellip;"></textarea></label>
        </div>
      </div>
    </form>

    <aside class="ticket" aria-label="Your quote">
      <div class="ticket-head"><b>Your day</b><span>Draft</span></div>
      <div class="ticket-body">
        <div class="trow"><span>Tour</span><span id="t-tour">&mdash;</span></div>
        <div class="trow"><span>Date</span><span id="t-date">&mdash;</span></div>
        <div class="trow"><span>Guests</span><span id="t-guests">2</span></div>
        <div class="trow"><span>Pickup</span><span id="t-pickup">Ratnapura city</span></div>
      </div>
      <div class="perf" aria-hidden="true"><i></i></div>
      <div class="ticket-foot">
        <div class="total"><span>Total</span><b id="t-total"><sup>$</sup>60</b></div>
        <p class="flat" id="t-note">Flat rate for the whole group, up to 3 guests.</p>
        <a class="btn btn-wa" id="t-send" href="#" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Send to Harindu</a>
        <p class="tiny">Opens WhatsApp with the details filled in. Nothing is charged and nothing is confirmed until Harindu replies.</p>
      </div>
    </aside>
  </div>

  <div class="how">
    <div><h3>You send</h3><p>One tap puts your tour, date and pickup into a WhatsApp message.</p></div>
    <div><h3>Harindu replies</h3><p>He confirms the date and agrees a pickup time with you.</p></div>
    <div><h3>You pay on the day</h3><p>Cash after the tour. No deposit, no booking fee.</p></div>
  </div>
 </div>
</section>"""


def faq_block(pairs, kicker="Before you book", heading="Questions, <em>answered</em>"):
    items = "".join(
        f'<details{" open" if i == 0 else ""}><summary>{html.escape(q)}</summary>'
        f'<div class="ans"><p>{a}</p></div></details>' for i, (q, a) in enumerate(pairs))
    return f"""<section class="sec" id="faq"><div class="wrap">
  <div class="sec-head center"><span class="kicker">{kicker}</span><h2 class="h2">{heading}</h2></div>
  <div class="faq-wrap">{items}</div>
</div></section>"""


def polaroid(key, cap, sizes, cls="", crop="tall", tape=True):
    return (f'<figure class="polaroid{" tape" if tape else ""} {cls}">'
            f'{picture(key, sizes=sizes, crop=crop)}<figcaption>{cap}</figcaption></figure>')


# ============================================================ pages
def guide_meta(g):
    words = len(re.sub(r"<[^>]+>", " ", g["body"]).split())
    short = {"gem-mining-in-ratnapura": "How gem mining works",
             "how-to-get-to-ratnapura": "Getting to Ratnapura",
             "buying-gems-in-sri-lanka": "Buying gems safely"}
    return short.get(g["slug"], g["h1"]), f"Guide · {max(3, round(words / 210))} min read"


for _g in C.GUIDES:
    _g["nav"], _g["kicker"] = guide_meta(_g)


def page_home():
    steps = [
        ("Morning or afternoon", "Pickup at your stay", "Harindu collects you from your hotel or guesthouse in Ratnapura in a private air-conditioned car.", "guests-harindu"),
        ("At the pit", "Look down a real mine shaft", "See how miners brace the shaft with timber and haul up <i>illam</i>, the gem-bearing gravel. Climbing down the ladder is up to you.", "shaft-descent"),
        ("In the water", "Wash the gravel", "Swirl the gravel in a woven basket like the miners do, so the heavy stones settle at the bottom. Kids love this part.", "gravel-washing"),
        ("The exciting bit", "Spot the rough stones", "The miners show you what came up and how to tell a rough sapphire from an ordinary pebble.", "miner-stones"),
        ("At the workshop", "Watch the lapidary at work", "Visit a traditional cutting workshop, see stones being faceted and polished, and look through a 10&times; loupe yourself.", "lapidary-loupe"),
        ("To finish", "King coconut &amp; the drive back", "Cool down with a king coconut or Ceylon tea, then it&rsquo;s back to your stay with plenty of photos and stories.", "lapidary-shop"),
    ]
    trail = "".join(f"""<div class="step">
  <div class="step-mark">{i}</div>
  <div class="step-text"><span class="when">{when}</span><h3>{h}</h3><p>{p}</p></div>
  <div class="step-photo">{polaroid(k, SHORTCAP[k], "250px")}</div>
</div>""" for i, (when, h, p, k) in enumerate(steps, 1))

    gems = "".join(f"""<div class="gem"><svg viewBox="0 0 48 48" aria-hidden="true">{GEM_SVGS[icon]}</svg>
  <h3>{name}</h3><p>{desc}</p></div>""" for name, icon, desc in C.GEMS)

    gal = ["pit-site", "rough-sapphires", "shaft-descent", "gravel-washing",
           "lapidary-loupe", "sinharaja", "miner-stones", "lapidary-shop"]
    board = "".join(
        f'<figure><button type="button" data-lb data-full="{full_url(k)}" '
        f'data-cap="{html.escape(MANIFEST[k]["caption"], quote=True)}" '
        f'aria-label="Enlarge photo: {html.escape(MANIFEST[k]["caption"], quote=True)}">'
        f'<span class="polaroid tape" style="display:block;position:relative">'
        f'{picture(k, sizes="(min-width:1100px) 260px, (min-width:760px) 30vw, 46vw", ratio="r34")}'
        f'<figcaption>{SHORTCAP[k]}</figcaption></span></button></figure>' for k in gal)

    reviews = "".join(f"""<blockquote class="postcard">
  <div class="stars" role="img" aria-label="5 out of 5 stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
  <p>{html.escape(txt)}</p>
  <div class="who">{html.escape(who)}</div><div class="from">{html.escape(src)}</div>
</blockquote>""" for txt, who, src in C.REVIEWS)

    body = f"""
<header class="hero" id="top">
  <div class="wrap">
    <div class="hero-copy">
      <span class="note">Ayubowan, welcome to Ratnapura!</span>
      <h1>Go hunting for sapphires in the <em>City of Gems</em></h1>
      <p class="intro">Private day tours from Ratnapura, Sri Lanka. Walk into a real working gem pit, wash river gravel with local miners and watch rough stones being cut. Or swap the mud for a rainforest trek or a waterfall swim. Your host is local guide {S['host']}.</p>
      <div class="hero-ctas">
        <a class="btn btn-earth" href="/tours/">See the tour packages</a>
        <a class="btn btn-line" href="{wa('Hi Harindu! I would like to check tour availability.')}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Ask Harindu</a>
      </div>
      <div class="facts">
        <div><b>From $40</b><span>total for your group</span></div>
        <div><b>1&ndash;3 guests</b><span>private A/C car</span></div>
        <div><b>Free pickup</b><span>in Ratnapura city</span></div>
        <div><b>No deposit</b><span>pay on the day</span></div>
      </div>
    </div>
    <div class="hero-art">
      <div class="arch">{picture('pit-site', sizes="(min-width:960px) 440px, 78vw", crop='tall', eager=True)}</div>
      {polaroid('rough-sapphires', 'straight from the pit!', '230px')}
      <div class="hero-tag">&#9670; Real mines, <b>not a show</b></div>
      {STAMP}
    </div>
  </div>
  {TEAR}
</header>

<section class="sec packages" id="tours">
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">Tour packages</span>
      <h2 class="h2">Pick your <em>day out</em></h2>
      <p class="lead">Every tour is private, just you and your group. The price covers up to 3 guests and includes pickup in Ratnapura city. Open any tour to see the plan for the day.</p>
    </div>
    <div class="pkg-grid">{''.join(pkg_card(t) for t in C.TOURS)}</div>
    <p style="text-align:center;margin-top:36px"><a class="btn btn-line" href="/tours/">Compare all four tours</a></p>
  </div>
</section>

<section class="sec" id="day">
  <svg class="tear top" viewBox="0 0 1200 34" preserveAspectRatio="none" aria-hidden="true"><path d="{TEAR_PATH}" fill="#EDE1CE"/></svg>
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">The gem mine tour, step by step</span>
      <h2 class="h2">What your day <em>really</em> looks like</h2>
      <p class="lead">No staged demos. These are working family-run pits and the miners who dig them. Here is how the half day usually goes.</p>
    </div>
    <div class="trail">{trail}</div>
    <p style="text-align:center;margin-top:48px"><a class="btn btn-earth" href="/tours/ratnapura-gem-mine-tour/">See the full gem mine tour</a></p>
  </div>
</section>

{planner_block()}

<section class="sec host" id="guide">
  <div class="wrap">
    <div class="host-photo">
      {polaroid('guests-harindu', 'hi, I&rsquo;m Harindu!', '(min-width:960px) 340px, 78vw')}
      <span class="note">Ayubowan!</span>
    </div>
    <div>
      <span class="kicker">Your host</span>
      <h2>{S['host']}</h2>
      <p class="role">Founder &amp; lead guide &middot; Summer Ridge Travels</p>
      <blockquote>&ldquo;Officially I&rsquo;m a software engineer. Guiding is my side quest: I love meeting people from all over the world and showing them the hidden beauty of Ratnapura.&rdquo;</blockquote>
      <ul class="promises">
        <li><span>&#10003;</span>Zero sales pressure</li>
        <li><span>&#10003;</span>Private A/C vehicle</li>
        <li><span>&#10003;</span>Meet the miners directly</li>
        <li><span>&#10003;</span>Fluent English &amp; Tamil</li>
      </ul>
      <div class="hero-ctas">
        <a class="btn btn-wa" href="{wa('Hi Harindu! I would like to ask you about a tour.')}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Chat with Harindu</a>
        <a class="btn btn-line" href="/about/">Read my story</a>
      </div>
    </div>
  </div>
</section>

<section class="sec moments">
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">Moments</span>
      <h2 class="h2">Days in the <em>valley</em></h2>
      <p class="lead">Tap a photo to see it bigger.</p>
    </div>
    <div class="board four">{board}</div>
  </div>
</section>

<section class="sec" id="reviews">
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">Real traveller feedback</span>
      <h2 class="h2">What guests <em>say</em></h2>
      <p class="lead">Reviews from guests who spent a day in Ratnapura with Harindu, left on GetYourGuide.</p>
    </div>
    <div class="reviews-grid rail">{reviews}</div>
    <div class="reviews-cta"><a class="btn btn-line" href="{C.TOUR_BY_SLUG['ratnapura-gem-mine-tour']['gyg']}" target="_blank" rel="noopener">Read all reviews on GetYourGuide &#8599;</a></div>
  </div>
</section>

<section class="sec packages" id="guides">
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">Before you come</span>
      <h2 class="h2">Travel <em>guides</em></h2>
      <p class="lead">Practical answers to what visitors ask most about Ratnapura.</p>
    </div>
    <div class="pkg-grid three rail">{''.join(guide_card(g) for g in C.GUIDES)}</div>
  </div>
</section>

{faq_block(C.HOME_FAQ)}

<section class="sec gems" id="gems">
  <div class="wrap">
    <div class="sec-head center">
      <span class="kicker">Gem school, short version</span>
      <h2 class="h2">What you might <em>find</em></h2>
      <p class="lead">Sri Lanka produces an unusual number of gem species for its size. These are the stones that turn up around Ratnapura.</p>
    </div>
    <div class="gem-row four">{gems}</div>
    <p class="gems-foot">Ask Harindu, he grew up around the gem trade!</p>
    <p style="text-align:center;margin-top:22px"><a class="btn btn-line" style="color:#F1E7D4;border-color:rgba(241,231,212,.5)" href="/guides/gem-mining-in-ratnapura/">How the mining works</a></p>
  </div>
</section>
"""
    return layout(
        title=f"Ratnapura Gem Mine Tours, Sri Lanka | {S['name']}",
        desc="Private gem mine tours from Ratnapura, Sri Lanka. Visit a real working pit, wash gem gravel with the miners and watch a lapidary cut sapphires. Flat price for up to 3 guests, pickup included.",
        path="/", body=body, og_img="pit-site",
        schema=[BIZ, faq_schema(C.HOME_FAQ),
                {"@context": "https://schema.org", "@type": "WebSite", "name": S["name"], "url": S["domain"]}])


def page_tours_index():
    rows = "".join(
        f'<tr><th scope="row"><a href="/tours/{t["slug"]}/">{t["nav"]}</a></th>'
        f'<td><b>${t["price"]}</b></td><td>{t["duration"]}</td><td>{t["effort"]}</td><td>{t["best_for"]}</td></tr>'
        for t in C.TOURS)
    body = f"""
{crumbs([("Home", "/"), ("Tours", None)])}
<section class="sec" style="padding-bottom:64px"><div class="wrap">
  <div class="sec-head center">
    <span class="kicker">Tours &amp; prices</span>
    <h1 class="h2">Four days out from <em>Ratnapura</em></h1>
    <p class="lead">Every tour is private: just your group, one car and one guide. The price is the total for up to three guests including pickup anywhere in Ratnapura city, not a price per person.</p>
  </div>
  <div class="pkg-grid">{''.join(pkg_card(t) for t in C.TOURS)}</div>

  <div class="compare">
    <h3>Which one suits you?</h3>
    <p class="small">Side by side. Want two in one day? Ask on WhatsApp and Harindu will work out a sensible price.</p>
    <div class="table-scroll"><table>
      <thead><tr><th>Tour</th><th>Total</th><th>Length</th><th>Effort</th><th>Best for</th></tr></thead>
      <tbody>{rows}</tbody></table></div>
  </div>
</div></section>
{planner_block()}
"""
    return layout(title="Tours & Prices | Gem Mine, Rainforest & Waterfall from Ratnapura",
                  desc="All four private day tours from Ratnapura, Sri Lanka, with prices, length and what each one involves. Flat rate for up to 3 guests with pickup included.",
                  path="/tours/", body=body, og_img="pit-site",
                  schema=[crumb_schema([("Home", "/"), ("Tours", "/tours/")]),
                          {"@context": "https://schema.org", "@type": "ItemList",
                           "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                                "url": f'{S["domain"]}/tours/{t["slug"]}/', "name": t["name"]}
                                               for i, t in enumerate(C.TOURS)]}])


def page_tour(t):
    m = TOURMETA[t["slug"]]
    others = [x for x in C.TOURS if x["slug"] != t["slug"]][:3]
    itin = "".join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h, p in t["itinerary"])
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    intro = "".join(f"<p>{p}</p>" for p in t["intro"])
    gyg = (f'<a class="gyg" href="{t["gyg"]}" target="_blank" rel="noopener">Also bookable on GetYourGuide &#8599;</a>'
           if t.get("gyg") else '<span class="gyg">Booked directly with Harindu</span>')
    msg = f"Hi Harindu! I would like to book the {t['name']} (${t['price']} for up to 3 guests). Which dates are free?"
    body = f"""
{crumbs([("Home", "/"), ("Tours", "/tours/"), (t["nav"], None)])}
<header class="phero">
  <div class="wrap">
    <div>
      <span class="note">{NOTE_HAND[t['slug']]}</span>
      <h1>{t['h1']}</h1>
      <p class="lede">{t['lede']}</p>
      <ul class="chips">
        <li><b>${t['price']}</b> for 1&ndash;3 guests</li><li>{t['duration']}</li><li>Private car</li><li>Pickup included</li>
      </ul>
      <div class="hero-ctas">
        <a class="btn btn-wa" href="{wa(msg)}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Check dates on WhatsApp</a>
        <a class="btn btn-line" href="/#plan">Build a full quote</a>
      </div>
    </div>
    <div class="phero-art">
      <div class="arch">{picture(t['hero'], sizes="(min-width:960px) 440px, 84vw", crop='tall', eager=True)}</div>
      {polaroid(m['second'], SHORTCAP[m['second']], '190px')}
    </div>
  </div>
</header>

<section class="sec" style="padding-top:36px"><div class="wrap">
 <div class="tour-layout">
  <div>
    <div class="prose">{intro}</div>

    <h2 class="h2">The short <em>version</em></h2>
    <ul class="keyline">{li(t['highlights'])}</ul>

    <h2 class="h2">How the day <em>runs</em></h2>
    <ol class="itin big">{itin}</ol>

    <div class="cols">
      <div class="box yes"><h4>Included in ${t['price']}</h4><ul>{li(t['included'])}</ul></div>
      <div class="box no"><h4>Not included</h4><ul>{li(t['excluded'])}</ul></div>
    </div>
    <div class="box bring" style="margin-top:20px"><h4>Bring with you</h4><ul>{li(t['bring'])}</ul></div>
  </div>

  <aside class="book-box">
    <div>{money(t['price'])}</div>
    <div class="price-note">total for 1&ndash;3 guests, not per person</div>
    <div class="trow"><span>Length</span><span>{t['duration']}</span></div>
    <div class="trow"><span>Effort</span><span>{t['effort']}</span></div>
    <div class="trow"><span>Group</span><span>Private, up to 3</span></div>
    <div class="trow"><span>Pickup</span><span>Ratnapura city, free</span></div>
    <div class="trow" style="margin-bottom:6px"><span>Payment</span><span>Cash on the day</span></div>
    <a class="btn btn-wa" href="{wa(msg)}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Check dates</a>
    <a class="btn btn-line" href="/#plan">Build a full quote</a>
    {gyg}
  </aside>
 </div>
</div></section>

{faq_block(t['faq'], kicker='Questions', heading='About this <em>tour</em>')}

<section class="sec packages"><div class="wrap">
  <div class="sec-head center"><span class="kicker">Also from Ratnapura</span><h2 class="h2">Other <em>days out</em></h2></div>
  <div class="pkg-grid three rail">{''.join(pkg_card(x, sizes="(min-width:1100px) 370px, (min-width:760px) 46vw, 92vw") for x in others)}</div>
</div></section>
"""
    return layout(title=t["title"], desc=t["meta"], path=f'/tours/{t["slug"]}/', body=body,
                  og_img=t["hero"],
                  schema=[tour_schema(t), BIZ, faq_schema(t["faq"]),
                          crumb_schema([("Home", "/"), ("Tours", "/tours/"), (t["nav"], f'/tours/{t["slug"]}/')])])


def page_guides_index():
    body = f"""
{crumbs([("Home", "/"), ("Guides", None)])}
<section class="sec" style="padding-top:44px"><div class="wrap">
  <div class="sec-head center">
    <span class="kicker">Guides</span>
    <h1 class="h2">Reading before <em>you come</em></h1>
    <p class="lead">Practical answers to what visitors ask most: how the mining works, how to reach Ratnapura, and how to buy a gemstone without getting burned.</p>
  </div>
  <div class="pkg-grid three">{''.join(guide_card(g) for g in C.GUIDES)}</div>
</div></section>
"""
    return layout(title="Ratnapura Travel Guides | Gem Mining, Getting Here, Buying Gems",
                  desc="Practical guides to Ratnapura, Sri Lanka: how gem mining works, how to get here from Colombo, Galle and Ella, and how to buy gemstones safely.",
                  path="/guides/", body=body, og_img="shaft-descent",
                  schema=[crumb_schema([("Home", "/"), ("Guides", "/guides/")])])


def page_guide(g):
    rel = "".join(f'<a class="tlink" href="{h}">{l} &rarr;</a>' for l, h in g["links"])
    body = f"""
{crumbs([("Home", "/"), ("Guides", "/guides/"), (g["nav"], None)])}
<article>
<div class="narrow art-head">
  <span class="kicker">{g['kicker']}</span>
  <h1>{g['h1']}</h1>
  <p class="standfirst">{g['standfirst']}</p>
  <div class="byline">{picture('harindu', sizes='44px', crop='sq', alt='Harindu Samarasinghe')}
    <span>{S['host']} &middot; Summer Ridge Travels<br>Updated {g['updated']}</span></div>
</div>
<div class="narrow"><div class="frame">{picture(g['hero'], sizes="(min-width:800px) 728px, 96vw", ratio="r169", crop='wide', eager=True)}</div></div>
<div class="narrow">
  <div class="article">{g['body']}</div>
  <div class="cta-note">
    <div><b>Want to see it for yourself?</b><span>Private gem mine tours from Ratnapura, from $40 for the whole group.</span></div>
    <a class="btn btn-wa" href="{wa('Hi Harindu! I read your guide and would like to ask about a tour.')}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Message Harindu</a>
  </div>
  <div class="related">{rel}</div>
</div>
</article>
<div style="height:72px"></div>
"""
    plain = re.sub(r"<[^>]+>", " ", g["body"])
    return layout(title=g["title"], desc=g["meta"], path=f'/guides/{g["slug"]}/', body=body, og_img=g["hero"],
                  schema=[{"@context": "https://schema.org", "@type": "Article",
                           "headline": g["h1"], "description": g["meta"],
                           "image": S["domain"] + og_of(g["hero"]),
                           "datePublished": g["updated"], "dateModified": g["updated"],
                           "wordCount": len(plain.split()),
                           "author": {"@type": "Person", "name": S["host"]},
                           "publisher": {"@id": S["domain"] + "/#business"},
                           "mainEntityOfPage": f'{S["domain"]}/guides/{g["slug"]}/'},
                          crumb_schema([("Home", "/"), ("Guides", "/guides/"), (g["h1"], f'/guides/{g["slug"]}/')])])


def page_about():
    body = f"""
{crumbs([("Home", "/"), ("About", None)])}
<section class="sec host" style="padding-top:48px">
  <div class="wrap about">
    <div class="host-photo">
      {polaroid('guests-harindu', 'hi, I&rsquo;m Harindu!', '(min-width:960px) 340px, 78vw')}
      {polaroid('lapidary-shop', 'new friends &#9829;', '190px', cls='two')}
    </div>
    <div class="copy">
      <span class="note" style="display:inline-block;font-size:1.9rem;transform:rotate(-2deg)">Ayubowan!</span>
      <h1 class="h2" style="margin-top:6px">Hi, I&rsquo;m <em>Harindu</em></h1>
      <p class="big">Officially, I&rsquo;m a software engineer. <em>Guiding is my side quest.</em></p>
      <p>I love to travel, and I love connecting with people from all over the world: swapping stories, hearing what brought them to Sri Lanka, and building new connections along the way.</p>
      <p>I grew up in Ratnapura, surrounded by the gem trade. The city is famous for its gems, but there is a lot more to it than that: rivers, rainforest, waterfalls and warm people that most visitors never get to see. I want to show that hidden beauty to the world.</p>
      <p>That is how guiding started. It lets me do what I enjoy most, meeting people and sharing experiences, and it lets me show you my corner of Sri Lanka the way I would show a friend.</p>
      <p>So come with questions. Send me a message, tell me what you are into, and we will build a day around it.</p>
      <ul class="promises">
        <li><span>&#10003;</span>Zero sales pressure</li>
        <li><span>&#10003;</span>Private A/C vehicle</li>
        <li><span>&#10003;</span>Meet the miners directly</li>
        <li><span>&#10003;</span>Fluent English &amp; Tamil</li>
      </ul>
      <div class="hero-ctas">
        <a class="btn btn-wa" href="{wa('Hi Harindu! I found your site and would like to say hello.')}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Say hello on WhatsApp</a>
        <a class="btn btn-line" href="/tours/">See the tours</a>
      </div>
    </div>
  </div>
</section>

<section class="sec packages"><div class="wrap">
  <div class="sec-head center">
    <span class="kicker">What a day with me is like</span>
    <h2 class="h2">Less <em>script</em>, more conversation</h2>
  </div>
  <div class="tiles">
    <div class="tile"><span class="n">01</span><h3>Ask me anything</h3><p>About the mines, the gems, Sri Lanka or where you should eat tonight. I would rather talk with you than at you.</p></div>
    <div class="tile"><span class="n">02</span><h3>The hidden side of Ratnapura</h3><p>Working pits, river gravel, rainforest and waterfalls. The parts of the city that never make it onto a postcard.</p></div>
    <div class="tile"><span class="n">03</span><h3>Easy to reach, easy to plan</h3><p>Message me on WhatsApp before you arrive and we will shape the day around you. Pay cash on the day, with no deposit.</p></div>
  </div>
</div></section>
"""
    return layout(title=f"About {S['host']} | Summer Ridge Travels, Ratnapura",
                  desc="Meet Harindu Samarasinghe, a software engineer who guides gem mine, rainforest and waterfall tours in Ratnapura, Sri Lanka as a side quest, and loves showing the hidden side of his home town.",
                  path="/about/", body=body, og_img="guests-harindu",
                  schema=[BIZ, crumb_schema([("Home", "/"), ("About", "/about/")]),
                          {"@context": "https://schema.org", "@type": "Person", "name": S["host"],
                           "description": "Software engineer and tour guide in Ratnapura, Sri Lanka.",
                           "jobTitle": "Founder and guide", "worksFor": {"@id": S["domain"] + "/#business"},
                           "knowsLanguage": ["English", "Tamil"], "homeLocation": {"@type": "City", "name": "Ratnapura"}}])


def page_contact():
    body = f"""
{crumbs([("Home", "/"), ("Contact", None)])}
<section class="sec" style="padding-top:44px"><div class="wrap">
  <div class="sec-head center">
    <span class="kicker">Contact</span>
    <h1 class="h2">Message <em>Harindu</em></h1>
    <p class="lead">WhatsApp is the fastest way to reach me. There is no booking system to fight with and no deposit to pay.</p>
  </div>
  <div class="contact-grid">
    <div class="box">
      <h4 style="font-family:var(--f-display);font-size:1.25rem;margin-bottom:14px">Direct</h4>
      <ul class="keyline">
        <li><span><strong>WhatsApp</strong><br><a href="{wa('Hi Harindu!')}">{S['phone_display']}</a></span></li>
        <li><span><strong>Email</strong><br><a href="mailto:{S['email']}">{S['email']}</a></span></li>
        <li><span><strong>Where</strong><br>{S['city']}, {S['region']}, Sri Lanka</span></li>
        <li><span><strong>Languages</strong><br>English, Tamil</span></li>
      </ul>
      <p style="margin-top:20px"><a class="btn btn-wa" href="{wa('Hi Harindu! I have a question about your tours.')}" target="_blank" rel="noopener"><svg class="wa-ico"><use href="#wa"/></svg>Open WhatsApp</a></p>
    </div>
    <div class="box">
      <h4 style="font-family:var(--f-display);font-size:1.25rem;margin-bottom:14px">Useful things to include</h4>
      <ul class="keyline">
        <li>Which tour, or just what you are interested in</li>
        <li>Your dates, even roughly</li>
        <li>How many of you, and any children</li>
        <li>Where you are staying or coming from</li>
        <li>Anything that affects the day: mobility, a tight connection, a fear of ladders</li>
      </ul>
      <p style="margin-top:18px;color:var(--ink-2)">Prefer to work it out first? The quote builder below writes the message for you.</p>
    </div>
  </div>
</div></section>
{planner_block()}
"""
    return layout(title="Contact | Summer Ridge Travels, Ratnapura",
                  desc="Contact Harindu Samarasinghe at Summer Ridge Travels in Ratnapura, Sri Lanka by WhatsApp or email to book a gem mine, rainforest or waterfall tour.",
                  path="/contact/", body=body, og_img="guests-harindu",
                  schema=[BIZ, crumb_schema([("Home", "/"), ("Contact", "/contact/")])])


def page_404():
    body = f"""
<section class="sec"><div class="wrap lost">
  <span class="note">Oh no&hellip;</span>
  <h1>Nothing in this part of the gravel</h1>
  <p class="lead" style="margin:0 auto 28px">That page does not exist. The tours are all still here, though.</p>
  <a class="btn btn-earth" href="/tours/">See the tours</a>
</div></section>"""
    return layout(title="Page not found | Summer Ridge Travels", desc="Page not found.",
                  path="/404.html", body=body, noindex=True)


# ============================================================ write
def write(path, text):
    full = os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)
    return len(text.encode())


def main():
    keep_img = FAST and os.path.isdir(IMG_OUT)
    if os.path.isdir(OUT):
        for name in os.listdir(OUT):
            if name == "img" and keep_img:
                continue
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)

    print("Images:")
    load_photos()

    print("Static:")
    for sub in ("css", "js"):
        shutil.copytree(os.path.join(SRC, "static", sub), os.path.join(OUT, sub), dirs_exist_ok=True)
    shutil.copy(os.path.join(SRC, "static", "favicon.svg"), os.path.join(OUT, "favicon.svg"))

    print("Pages:")
    pages = [("/index.html", page_home()), ("/tours/index.html", page_tours_index()),
             ("/guides/index.html", page_guides_index()), ("/about/index.html", page_about()),
             ("/contact/index.html", page_contact()), ("/404.html", page_404())]
    pages += [(f'/tours/{t["slug"]}/index.html', page_tour(t)) for t in C.TOURS]
    pages += [(f'/guides/{g["slug"]}/index.html', page_guide(g)) for g in C.GUIDES]

    urls = []
    for path, text in pages:
        n = write(path, text)
        if not path.endswith("404.html"):
            urls.append("/" + path.lstrip("/").replace("index.html", ""))
        print(f"  {path:46s} {n/1024:6.1f} KB")

    prio = {"/": "1.0", "/tours/": "0.9"}
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f'<url><loc>{S["domain"]}{u}</loc><lastmod>{TODAY}</lastmod>'
                  f'<priority>{prio.get(u, "0.8" if u.startswith("/tours/") else "0.7")}</priority></url>')
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))
    write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {S['domain']}/sitemap.xml\n")
    print(f"\nImages written: {STATS['files']} files, {STATS['bytes']/1e6:.1f} MB")
    print(f"Done. {len(pages)} pages, {len(MANIFEST)} photos -> {OUT}")


if __name__ == "__main__":
    main()
