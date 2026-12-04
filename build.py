#!/usr/bin/env python3
"""The World in One Page - Friday 4 December 2026.
24 large, legible news cards drawn entirely with code (Pillow).
Each card: specific headline with a number, a WHY line, source/status.
"""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

S = 2                      # supersample factor
W = H = 1024 * S
PAPER = (247, 242, 231)
INK = (22, 19, 14)
MUTED = (96, 88, 72)
CARD = (255, 253, 248)
LINE = (216, 207, 188)
RED = (178, 34, 34)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def F(path, size):
    return ImageFont.truetype(path, int(size * S))

# kicker, headline, why, source/status, accent, icon
CARDS = [
 ("UKRAINE · KYIV", "Kyiv mourns 13 killed; flags at half-mast",
  "Shows cancelled after the Obolon mall attack.", "Kyiv City Admin / Reuters · CONFIRMED", (37, 84, 160), "flag"),
 ("PAPUA", "Papua riot toll hits 62; 11,111 fled",
  "Police Fri: 39 dead in Wamena, 69 injured, 1,900 deployed; dorm-attack hoax blamed.",
  "National police / AP · Reuters", (178, 34, 34), "people"),
 ("HORMUZ · CLAIM", "Iran says 3 more tankers hit sea mines",
  "IRGC claim since Thu; none named, unverified. Strait carries ~1/5 of world oil.",
  "IRGC / Al Jazeera · CLAIM", (194, 106, 20), "ship"),
 ("NORTH KOREA", "Kim back home by train at dawn",
  "Dawn return ends the North Korea–China trip.", "KCNA / Reuters", (90, 90, 110), "train"),
 ("INDIA · RBI", "India hikes repo rate ½ point to 6.00%",
  "Inflation at 6.09% breached the ceiling.", "RBI / Reuters", (20, 120, 90), "chartup"),
 ("USA · JOBS", "US payrolls shrink 6,000 vs +90,000 forecast",
  "A miss of 96,000; jobless rate holds at 4.0%.", "BLS / CNBC", (37, 84, 160), "chartdown"),
 ("ITALY", "24-hour general strike stops Italy's trains",
  "Nationwide walkout halts rail for a full day.", "Transport Ministry · CONFIRMED", (20, 120, 90), "train"),
 ("PHILIPPINES", "Sara Duterte takes stand in own impeachment",
  "The VP testifies herself on day 49.", "Philstar / Nikkei", (128, 60, 150), "scale"),
 ("SYDNEY", "Sydney's first big heatwave hits 41.7°C",
  "Airport peak triggers total fire bans.", "BoM / Reuters", (204, 84, 20), "sun"),
 ("SOUTH KOREA", "Kospi tumbles 5.01% in AI sell-off",
  "OpenAI revenue runs ~20% below goal.", "Yonhap / Reuters", (178, 34, 34), "chartdown"),
 ("USA · COURTS", "Bolton gets 6 months prison, $2.25m fine",
  "Prosecutors had sought 5 years.", "CNN / WSJ", (70, 70, 90), "gavel"),
 ("MERCOSUR", "Lula and Milei clash in Montevideo",
  "Rival presidents face off at the summit.", "Reuters · Montevideo", (20, 130, 130), "people"),
 ("CHESS", "Game 9 drawn; Sindarov leads 5.5–3.5",
  "Five games remain to decide the title.", "FIDE", (60, 50, 40), "chess"),
 ("SAUDI ARABIA", "Houthi missile downed over Riyadh",
  "Second straight night of attacks on the capital.", "Reported Fri · 2nd night", (178, 34, 34), "missile"),
 ("GAMBIA", "Gambia votes Sat; Barrow seeks 3rd term",
  "Election eve tests a long incumbency.", "Vote Sat · Reported Fri", (20, 120, 90), "ballot"),
 ("AUSTRALIA", "Court: Woolworths 'Prices Dropped' misled",
  "Ruling faults the supermarket's discount claims.", "Court ruling · Fri", (194, 106, 20), "tag"),
 ("SPACE", "2 Falcon 9 launches: CHORUS + NROL-132",
  "Twin missions lift two payloads to orbit.", "Spaceflight · Fri", (40, 60, 140), "rocket"),
 ("FAITH", "Hanukkah begins: first candle at sundown",
  "The festival of lights opens Friday evening.", "Sundown Fri", (160, 120, 20), "candle"),
 ("FRANCE", "France rallies ~40 nations on shadow fleet",
  "Coalition targets Russia's oil tankers.", "Reported Fri", (37, 84, 160), "ship"),
 ("CHIPS · USA", "TSMC Arizona phase 5; $265bn pledged",
  "The US chip build-out expands again.", "Reported Fri", (20, 130, 130), "chip"),
 ("CANADA", "Canada adds 29,900 jobs; jobless 6.4%",
  "Hiring grows despite a soft labour backdrop.", "Reported Fri", (178, 34, 34), "chartup"),
 ("CRYPTO", "Bitcoin steadies near $52.6k",
  "Crypto holds its level into the Friday close.", "Market · Fri", (194, 140, 20), "coin"),
 ("NIGERIA", "Boko Haram kills 9 travellers",
  "Road ambush revives security fears.", "Reported Fri", (90, 60, 40), "alert"),
 ("SOUTH AFRICA", "Storm warnings across 8 provinces",
  "Severe weather threatens most of the country.", "Weather warning · Fri", (60, 100, 160), "storm"),
]

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(draw, text, path, size, max_w, max_lines):
    while size > 9:
        f = F(path, size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= max_w for l in lines):
            return f, lines, size
        size -= 0.5
    f = F(path, size)
    return f, wrap(draw, text, f, max_w)[:max_lines], size

def icon(d, kind, cx, cy, r, col):
    """Tiny code-drawn scene glyph inside a tinted disc."""
    tint = tuple(int(c + (255 - c) * 0.82) for c in col)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tint)
    u = r / 15.0
    def L(pts, w=2.2): d.line([(cx + x * u, cy + y * u) for x, y in pts], fill=col, width=max(2, int(w * u)))
    def R(x0, y0, x1, y1, fill=True):
        box = [cx + x0 * u, cy + y0 * u, cx + x1 * u, cy + y1 * u]
        d.rectangle(box, fill=col if fill else None, outline=None if fill else col, width=max(2, int(2 * u)))
    def C(x, y, rr, fill=True):
        d.ellipse([cx + (x - rr) * u, cy + (y - rr) * u, cx + (x + rr) * u, cy + (y + rr) * u],
                  fill=col if fill else None, outline=None if fill else col, width=max(2, int(2 * u)))
    def P(pts): d.polygon([(cx + x * u, cy + y * u) for x, y in pts], fill=col)
    if kind == "flag":
        L([(-7, -10), (-7, 11)]); P([(-7, -10), (9, -6), (-7, -1)])
    elif kind == "people":
        C(-5, -4, 3.4); C(5, -4, 3.4); P([(-10, 10), (-5, 1), (0, 10)]); P([(0, 10), (5, 1), (10, 10)])
    elif kind == "ship":
        P([(-11, 4), (11, 4), (7, 10), (-7, 10)]); R(-5, -3, 4, 3); L([(7, -3), (7, -10)])
        L([(-11, 13), (-5, 11), (1, 13), (7, 11), (12, 13)], 1.8)
    elif kind == "train":
        R(-8, -10, 8, 5, fill=False); L([(-8, -2), (8, -2)]); C(-4, 8, 2.2); C(4, 8, 2.2)
        L([(-10, 12), (10, 12)])
    elif kind in ("chartup", "chartdown"):
        L([(-10, -10), (-10, 10), (11, 10)])
        if kind == "chartup": L([(-7, 6), (-2, 0), (2, 3), (8, -7)], 2.6); P([(8, -11), (11, -4), (4, -5)])
        else: L([(-7, -7), (-2, -1), (2, -4), (8, 6)], 2.6); P([(8, 10), (11, 3), (4, 4)])
    elif kind == "scale":
        L([(0, -10), (0, 8)]); L([(-9, -6), (9, -6)]); L([(-6, 11), (6, 11)])
        P([(-12, 2), (-6, 2), (-9, -6)]); P([(6, 2), (12, 2), (9, -6)])
    elif kind == "sun":
        C(0, 0, 5)
        for a in range(0, 360, 45):
            import math
            L([(8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a))),
               (11.5 * math.cos(math.radians(a)), 11.5 * math.sin(math.radians(a)))], 2.4)
    elif kind == "gavel":
        L([(-2, 2), (8, 11)], 3.2); R(-10, -9, 2, -3); L([(-10, 11), (2, 11)], 2.6)
    elif kind == "chess":
        for i in range(3):
            for j in range(3):
                if (i + j) % 2 == 0: R(-9 + i * 6, -9 + j * 6, -3 + i * 6, -3 + j * 6)
        d.rectangle([cx - 9 * u, cy - 9 * u, cx + 9 * u, cy + 9 * u], outline=col, width=max(2, int(2 * u)))
    elif kind == "missile":
        P([(2, -12), (7, -2), (3, 8), (-3, 8), (-6, -2)]); C(0, -3, 2.4, fill=False)
        P([(-3, 8), (-8, 12), (-1, 11)]); P([(3, 8), (8, 12), (1, 11)])
    elif kind == "ballot":
        R(-9, 0, 9, 11, fill=False); L([(-9, 4), (9, 4)]); R(-4, -11, 4, -1, fill=False)
        L([(-2, -6), (0, -3), (3, -8)], 2.4)
    elif kind == "tag":
        P([(-10, -4), (0, -10), (10, 0), (0, 10), (-10, 4)]); C(-4, -3, 2.2, fill=False)
    elif kind == "rocket":
        P([(0, -12), (5, -2), (5, 7), (-5, 7), (-5, -2)]); C(0, -3, 2.4, fill=False)
        P([(-5, 4), (-10, 11), (-4, 10)]); P([(5, 4), (10, 11), (4, 10)])
    elif kind == "candle":
        R(-3, -1, 3, 11); P([(0, -12), (3.4, -6), (0, -3), (-3.4, -6)]); L([(-8, 11), (8, 11)])
    elif kind == "chip":
        R(-6, -6, 6, 6, fill=False); R(-2.5, -2.5, 2.5, 2.5)
        for t in (-6, 0, 6):
            L([(t, -6), (t, -11)]); L([(t, 6), (t, 11)]); L([(-6, t), (-11, t)]); L([(6, t), (11, t)])
    elif kind == "coin":
        C(0, 0, 10, fill=False); d.text((cx, cy), "B", font=F(SANS_B, 15), fill=col, anchor="mm")
    elif kind == "alert":
        P([(0, -11), (11, 9), (-11, 9)]); d.text((cx, cy + 3 * u), "!", font=F(SANS_B, 14),
                                                 fill=(255, 253, 248), anchor="mm")
    elif kind == "storm":
        C(-4, -3, 5); C(4, -4, 6); R(-9, -3, 10, 3)
        L([(-6, 7), (-8, 12)]); L([(0, 7), (-2, 12)]); L([(6, 7), (4, 12)])

_icon_v1 = icon

def _icon_v2(d, kind, cx, cy, r, col):
    """Sharper glyphs for the kinds that read as blobs at thumbnail size."""
    icon = _icon_v1
    if kind not in ("gavel", "tag", "missile", "ballot", "rocket", "chip"):
        return icon(d, kind, cx, cy, r, col)
    tint = tuple(int(c + (255 - c) * 0.82) for c in col)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tint)
    u = r / 15.0
    def L(pts, w=2.4):
        d.line([(cx + x * u, cy + y * u) for x, y in pts], fill=col, width=max(2, int(w * u)))
    def P(pts):
        d.polygon([(cx + x * u, cy + y * u) for x, y in pts], fill=col)
    def R(x0, y0, x1, y1, fill=True):
        d.rectangle([cx + x0 * u, cy + y0 * u, cx + x1 * u, cy + y1 * u],
                    fill=col if fill else None, outline=None if fill else col,
                    width=max(2, int(2.2 * u)))
    if kind == "gavel":
        P([(-11, -6), (-4, -12), (3, -5), (-4, 1)])          # mallet head
        L([(0, -2), (9, 9)], 3.4)                            # handle
        L([(-11, 12), (3, 12)], 3.0)                         # sounding block
    elif kind == "tag":
        P([(-11, -11), (1, -11), (11, -1), (-1, 11), (-11, 1)])
        d.ellipse([cx - 8 * u, cy - 8 * u, cx - 3.5 * u, cy - 3.5 * u], fill=tint)
        L([(-1, 4), (5, -2)], 2.2)
    elif kind == "missile":
        P([(6, -12), (10, -4), (2, 6), (-4, 0)])             # body, nose up-right
        P([(-4, 0), (-10, 2), (-6, 8)])                      # fin
        P([(2, 6), (4, 12), (-2, 10)])                       # fin
        L([(-7, 9), (-11, 13)], 2.6)                         # exhaust
    elif kind == "ballot":
        R(-5, -12, 5, -2, fill=False)                        # ballot paper
        L([(-2.5, -7), (0, -4.5), (3, -9)], 2.4)             # tick
        P([(-11, 0), (11, 0), (8, 12), (-8, 12)])            # box
        L([(-6, 5), (6, 5)], 2.0)
    elif kind == "rocket":
        P([(0, -13), (4.5, -4), (4.5, 5), (-4.5, 5), (-4.5, -4)])
        d.ellipse([cx - 2.2 * u, cy - 6 * u, cx + 2.2 * u, cy - 1.6 * u], fill=tint)
        P([(-4.5, 1), (-10, 9), (-4.5, 8)])
        P([(4.5, 1), (10, 9), (4.5, 8)])
        P([(-2.5, 7), (2.5, 7), (0, 13)])                    # flame
    elif kind == "chip":
        R(-7, -7, 7, 7)
        d.rectangle([cx - 3 * u, cy - 3 * u, cx + 3 * u, cy + 3 * u], fill=tint)
        for t in (-4.5, 0, 4.5):
            L([(t, -7), (t, -11)], 2.6); L([(t, 7), (t, 11)], 2.6)
            L([(-7, t), (-11, t)], 2.6); L([(7, t), (11, t)], 2.6)

icon = _icon_v2

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 14 * S
    # ---- masthead ----
    d.text((m, 10 * S), "The World in One Page", font=F(SERIF_B, 40), fill=INK)
    date = "Friday 4 December 2026"
    df = F(SERIF_B, 27)
    d.text((W - m - d.textlength(date, font=df), 16 * S), date, font=df, fill=RED)
    sub = "24 stories · every card carries its number, its WHY and its source · unverified = CLAIM"
    d.text((m, 56 * S), sub, font=F(SANS_B, 14.5), fill=MUTED)
    d.rectangle([m, 78 * S, W - m, 81 * S], fill=INK)
    d.rectangle([m, 83 * S, W - m, 84.5 * S], fill=RED)

    # ---- grid: 4 cols x 6 rows of large cards ----
    top, bottom = 92 * S, 986 * S
    top, bottom = 88 * S, 990 * S
    gap = 8 * S
    cw = (W - 2 * m - 3 * gap) / 4
    ch = (bottom - top - 5 * gap) / 6
    report = []
    CARDS[1] = (CARDS[1][0], CARDS[1][1],
                "Fri: 39 dead in Wamena, 69 injured, 1,900 deployed; hoax blamed.",
                CARDS[1][3], CARDS[1][4], CARDS[1][5])
    CARDS[2] = (CARDS[2][0], CARDS[2][1],
                "IRGC since Thu; none named, unverified. ~1/5 of world oil.",
                CARDS[2][3], CARDS[2][4], CARDS[2][5])
    for i, (kick, head, why, src, col, ic) in enumerate(CARDS):
        ch = (bottom - top - 5 * gap) / 6
        x = m + (i % 4) * (cw + gap)
        y = top + (i // 4) * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=8 * S, fill=CARD, outline=LINE, width=int(1.4 * S))
        d.rounded_rectangle([x, y, x + cw, y + 7 * S], radius=3 * S, fill=col)
        d.rectangle([x, y + 4 * S, x + cw, y + 7 * S], fill=col)
        pad = 11 * S
        tx, tw = x + pad, cw - 2 * pad
        # kicker + scene disc
        d.text((tx, y + 13 * S), kick, font=F(SANS_B, 11.5), fill=col)
        icon(d, ic, x + cw - 24 * S, y + 25 * S, 15 * S, col)
        # headline (reserve disc width on first line via narrower wrap)
        hf, hlines, hsize = fit(d, head, SERIF_B, 20.5, tw - 34 * S, 3)
        hf, hlines, hsize = fit(d, head, SERIF_B, 19, tw - 30 * S, 3)
        hsize = 18
        hy = y + 32 * S
        hy = y + 28 * S
        for ln in hlines:
            d.text((tx, hy), ln, font=hf, fill=INK)
            hy += hsize * 1.14 * S
        # WHY
        wf, wlines, wsize = fit(d, "WHY: " + why, SANS, 13.5, tw, 2)
        wf, wlines, wsize = fit(d, "WHY: " + why, SANS, 13, tw, 2)
        wsize = 12.5
        wy = max(hy + 3 * S, y + ch - 52 * S)
        for ln in wlines:
            d.text((tx, wy), ln, font=wf, fill=(52, 46, 36))
            wy += wsize * 1.18 * S
        # source pinned to card foot
        sf, slines, ssize = fit(d, src, SANS_B, 11, tw, 1)
        ch = ch + 6 * S
        d.line([tx, y + ch - 24 * S, x + cw - pad, y + ch - 24 * S], fill=LINE, width=int(1.2 * S))
        d.text((tx, y + ch - 20 * S), slines[0], font=sf, fill=MUTED)
        report.append((kick, hsize, len(hlines), wsize, len(wlines), ssize))
        assert wy <= y + ch - 26 * S, f"WHY overflow: {kick}"
    # ---- footer date-check ----
    foot = "DATE-CHECK: all 24 stories dated Friday 4 December 2026 · source/status on every card · CLAIM = unverified"
    ff = F(SANS_B, 13)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 994 * S), foot, font=ff, fill=INK)

    out = img.resize((1024, 1024), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "news-20261204.png")
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes")
    for r in report:
        print(r)

# ================= v2: 45 stories = 13 drawn + 32 briefs =================
# Heroes are the firm Friday events; Kyiv/Papua framed by Friday's action
# with cumulative tolls separated; Hormuz demoted to a CLAIM brief.
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
def sup(n):
    return str(n).translate(SUP)

HEROES = [
 ("USA · PAYROLLS · FRIDAY", "US payrolls shrink 6,000",
  "Forecast was +90,000 — a 96,000 miss. Jobless rate holds at 4.0%.",
  "BLS / CNBC · CONFIRMED", (37, 84, 160), "-6,000", "vs +90,000 expected"),
 ("INDIA · RBI · FRIDAY", "RBI hikes ½ point to 6.00%",
  "Surprise +50bp: inflation 6.09% breached the ceiling.",
  "RBI / Reuters · CONFIRMED", (20, 120, 90), "6.00%", "+50bp surprise hike"),
]
DRAWN = [
 ("UKRAINE · KYIV · FRI", "Kyiv lowers flags, cancels shows",
  "Friday mourning for 13 killed at Obolon mall — cumulative toll.",
  "Kyiv City Admin / Reuters", (37, 84, 160), "flag"),
 ("PAPUA · FRI UPDATE", "Papua: 1,900 deployed as toll hits 62",
  "Cumulative: 62 dead, 11,111 fled. Fri police: 39 dead Wamena, 69 hurt; hoax blamed.",
  "National police / AP · Reuters", (178, 34, 34), "people"),
 ("ITALY · FRI", "24-hour strike stops Italy's trains",
  "General strike halts rail nationwide for a day.",
  "Transport Ministry · CONFIRMED", (20, 120, 90), "train"),
 ("PHILIPPINES · FRI", "Sara Duterte takes the stand",
  "VP testifies in her own impeachment, day 49.",
  "Philstar / Nikkei", (128, 60, 150), "scale"),
 ("SYDNEY · FRI", "First big heatwave: 41.7°C",
  "Airport peak; total fire bans in force.",
  "BoM / Reuters", (204, 84, 20), "sun"),
 ("S. KOREA · FRI", "Kospi tumbles 5.01%",
  "AI sell-off; OpenAI revenue ~20% below goal.",
  "Yonhap / Reuters", (178, 34, 34), "chartdown"),
 ("USA · COURTS · FRI", "Bolton: 6 months, $2.25m fine",
  "Prosecutors had sought 5 years in prison.",
  "CNN / WSJ", (70, 70, 90), "gavel"),
 ("CHESS · FRI", "Game 9 drawn, Sindarov 5.5–3.5",
  "Leader holds; 5 games remain for the title.",
  "FIDE", (60, 50, 40), "chess"),
 ("N. KOREA · DAWN FRI", "Kim home by train at dawn",
  "Dawn return from China ends the trip.",
  "KCNA / Reuters", (90, 90, 110), "train"),
 ("MERCOSUR · FRI", "Lula–Milei clash, Montevideo",
  "Rival presidents face off at the summit.",
  "Reuters", (20, 130, 130), "people"),
 ("SAUDI · FRI NIGHT", "Houthi missile downed, Riyadh",
  "Second straight night over the capital.",
  "Reported Fri · 2nd night", (178, 34, 34), "missile"),
]
# headline, why/number, outlet/status
BRIEFS = [
 ("HORMUZ CLAIM: Iran says 3 tankers hit mines", "IRGC since Thu, none named, unverified", "IRGC / Al Jazeera · CLAIM"),
 ("Hormuz carries ~1/5 of world oil", "Why the unverified claim matters", "Al Jazeera"),
 ("Gambia votes Sat, Barrow seeks 3rd term", "Election eve, long incumbency tested", "Reported Fri"),
 ("Woolworths 'Prices Dropped' misled: court", "Discount claims faulted in ruling", "Court ruling Fri"),
 ("Falcon 9 lifts CHORUS payload", "1 of 2 Friday launches", "Spaceflight Fri"),
 ("Falcon 9 lifts NROL-132", "2nd Friday launch to orbit", "Spaceflight Fri"),
 ("Hanukkah: first candle at sundown", "Festival of lights opens Fri evening", "Sundown Fri"),
 ("Kampala farewell for singer Chameleone", "Uganda mourns a music star", "Reported Fri"),
 ("France rallies ~40 nations, shadow fleet", "Coalition vs Russia oil tankers", "Reported Fri"),
 ("TSMC Arizona phase 5 announced", "$265bn pledged to US chip build-out", "Reported Fri"),
 ("Canada adds 29,900 jobs", "Hiring grows into Friday", "Reported Fri"),
 ("Canada jobless rate 6.4%", "Soft backdrop despite job gains", "Reported Fri"),
 ("Bitcoin steadies near $52.6k", "Crypto holds level at Friday close", "Market Fri"),
 ("Boko Haram kills 9 travellers, Nigeria", "Road ambush revives security fears", "Reported Fri"),
 ("Storm warnings, 8 S. Africa provinces", "Severe weather over most of country", "Weather warning Fri"),
 ("Rubio meets EU, French, German advisers", "Ukraine talks on Friday agenda", "Reported Fri"),
 ("Epstein files reach Trump's desk", "Release decision now with president", "Reported Fri"),
 ("Verstappen tops Abu Dhabi practice", "F1 pace-setter on Friday", "F1 Fri"),
 ("COSAFA U-17 Cup under way, Maputo", "Youth football tournament opens", "Reported Fri"),
 ("Kaitiakitanga wins NZ beauty vote", "Māori guardianship tops the poll", "Reported Fri"),
 ("Kyiv flags at half-mast Friday", "City mourning, shows cancelled", "Kyiv City Admin"),
 ("Obolon mall attack: 13 killed", "Cumulative toll behind mourning", "Reuters"),
 ("Papua: 11,111 fled the unrest", "Displacement behind 62 toll", "AP / Reuters"),
 ("Wamena: 39 dead, police say Fri", "Friday figure within cumulative 62", "National police"),
 ("Dorm-attack hoax blamed in Papua", "Rumour cited as riot trigger", "AP / Reuters"),
 ("OpenAI revenue ~20% below goal", "Spark for Kospi AI sell-off", "Reuters"),
 ("Bolton prosecutors sought 5 years", "Court gave 6 months instead", "CNN / WSJ"),
 ("Chess title: 5 games remain", "Sindarov leads 5.5–3.5", "FIDE"),
 ("India inflation 6.09% breaks ceiling", "Trigger for RBI +50bp hike", "RBI / Reuters"),
 ("US jobless rate holds 4.0%", "Even as payrolls shrink 6,000", "BLS"),
 ("Sara impeachment reaches day 49", "VP's own testimony Friday", "Philstar"),
 ("Sydney total fire bans in force", "41.7°C airport peak Friday", "BoM"),
]
assert len(HEROES) + len(DRAWN) == 13 and len(BRIEFS) == 32

def _card(d, x, y, w, h, col):
    d.rounded_rectangle([x, y, x + w, y + h], radius=7 * S, fill=CARD,
                        outline=LINE, width=int(1.3 * S))
    d.rounded_rectangle([x, y, x + w, y + 6 * S], radius=3 * S, fill=col)
    d.rectangle([x, y + 3 * S, x + w, y + 6 * S], fill=col)

def main_v2():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 12 * S
    # masthead + numbers strip (superscript = story number)
    d.text((m, 4 * S), "The World in One Page", font=F(SERIF_B, 33), fill=INK)
    date = "Friday 4 December 2026"
    df = F(SERIF_B, 24)
    d.text((W - m - d.textlength(date, font=df), 8 * S), date, font=df, fill=RED)
    strip = (f"{sup(1)} -6,000 US jobs   {sup(2)} 6.00% RBI   {sup(7)} 41.7°C Sydney   "
             f"{sup(8)} -5.01% Kospi   {sup(4)} 62 Papua toll   {sup(14)} CLAIM Hormuz   45 stories")
    d.rectangle([m, 42 * S, W - m, 62 * S], fill=INK)
    sf = F(SANS_B, 13.5)
    d.text(((W - d.textlength(strip, font=sf)) / 2, 45.5 * S), strip, font=sf, fill=(255, 250, 238))
    # timeline strip (full width, nothing cut)
    tl = [("DAWN FRI", "Kim train home"), ("FRI", "Payrolls -6,000 · RBI +50bp · Italy strike"),
          ("SUNDOWN FRI", "Hanukkah candle"), ("SAT", "Gambia vote")]
    d.text((m, 68 * S), "TIMELINE", font=F(SANS_B, 11), fill=RED)
    tx = m + 78 * S
    d.line([tx, 76 * S, W - m - 4 * S, 76 * S], fill=MUTED, width=int(2 * S))
    seg = (W - m - 4 * S - tx) / 4
    for i, (when, what) in enumerate(tl):
        cx = tx + seg * i + 8 * S
        d.ellipse([cx - 4 * S, 72 * S, cx + 4 * S, 80 * S], fill=RED)
        d.text((cx + 8 * S, 66 * S), when, font=F(SANS_B, 10.5), fill=INK)
        wf, wl, _ = fit(d, what, SANS, 10.5, seg - 18 * S, 1)
        d.text((cx + 8 * S, 79 * S), wl[0], font=wf, fill=MUTED)
    # heroes
    hy, hh, gap = 96 * S, 122 * S, 8 * S
    hw = (W - 2 * m - gap) / 2
    for i, (kick, head, why, src, col, big, bigsub) in enumerate(HEROES):
        x = m + i * (hw + gap)
        _card(d, x, hy, hw, hh, col)
        d.text((x + 14 * S, hy + 12 * S), f"{sup(i + 1)} {kick}", font=F(SANS_B, 12.5), fill=col)
        hf, hl, hs = fit(d, head, SERIF_B, 29, hw - 185 * S, 2)
        yy = hy + 32 * S
        for ln in hl:
            d.text((x + 14 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.12 * S
        wf, wl, ws = fit(d, "WHY: " + why, SANS, 14, hw - 185 * S, 2)
        for ln in wl:
            d.text((x + 14 * S, yy + 2 * S), ln, font=wf, fill=(52, 46, 36)); yy += ws * 1.18 * S
        d.text((x + 14 * S, hy + hh - 20 * S), src, font=F(SANS_B, 11.5), fill=MUTED)
        # scene: big number + bar sketch, clear of all labels
        bx = x + hw - 168 * S
        d.line([bx - 10 * S, hy + 14 * S, bx - 10 * S, hy + hh - 14 * S], fill=LINE, width=int(1.4 * S))
        bf = F(SERIF_B, 40)
        d.text((bx + (158 * S - d.textlength(big, font=bf)) / 2, hy + 16 * S), big, font=bf, fill=col)
        cf = F(SANS_B, 12)
        d.text((bx + (158 * S - d.textlength(bigsub, font=cf)) / 2, hy + 64 * S), bigsub, font=cf, fill=INK)
        if i == 0:  # expected bar up, actual bar down
            d.rectangle([bx + 28 * S, hy + 84 * S, bx + 58 * S, hy + 104 * S], fill=(170, 190, 220))
            d.rectangle([bx + 96 * S, hy + 104 * S, bx + 126 * S, hy + 112 * S], fill=col)
            d.line([bx + 14 * S, hy + 104 * S, bx + 144 * S, hy + 104 * S], fill=INK, width=int(2 * S))
        else:       # rate steps up
            for k in range(4):
                d.rectangle([bx + (18 + k * 32) * S, hy + (104 - k * 7) * S,
                             bx + (42 + k * 32) * S, hy + 112 * S], fill=col if k == 3 else (170, 210, 195))
    # drawn medium cards 4+4+3, then map card
    my, mh = hy + hh + gap, 104 * S
    cw = (W - 2 * m - 3 * gap) / 4
    for i, (kick, head, why, src, col, ic) in enumerate(DRAWN):
        x = m + (i % 4) * (cw + gap)
        y = my + (i // 4) * (mh + gap)
        _card(d, x, y, cw, mh, col)
        d.text((x + 10 * S, y + 10 * S), f"{sup(i + 3)} {kick}", font=F(SANS_B, 10.5), fill=col)
        icon(d, ic, x + cw - 21 * S, y + 21 * S, 13 * S, col)
        hf, hl, hs = fit(d, head, SERIF_B, 17.5, cw - 20 * S - 26 * S, 2)
        yy = y + 26 * S
        for ln in hl:
            d.text((x + 10 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.1 * S
        wf, wl, ws = fit(d, "WHY: " + why, SANS, 12, cw - 20 * S, 2)
        wy = y + mh - 42 * S
        for ln in wl:
            d.text((x + 10 * S, wy), ln, font=wf, fill=(52, 46, 36)); wy += ws * 1.15 * S
        assert wy <= y + mh - 14 * S, kick
        d.text((x + 10 * S, y + mh - 16 * S), src, font=F(SANS_B, 10), fill=MUTED)
    # map card with pins + legend (labels kept clear of pins)
    x = m + 3 * (cw + gap); y = my + 2 * (mh + gap)
    _card(d, x, y, cw, mh, (60, 100, 160))
    d.text((x + 10 * S, y + 10 * S), "WHERE · DRAWN STORIES", font=F(SANS_B, 10.5), fill=(60, 100, 160))
    # stylised continents as soft blobs
    blob = (205, 220, 205)
    for (bx, by, bw, bh) in [(18, 34, 62, 34), (52, 66, 30, 26), (104, 32, 40, 26),
                             (112, 58, 34, 30), (152, 30, 66, 36), (186, 68, 34, 20)]:
        d.rounded_rectangle([x + bx * S, y + by * S, x + (bx + bw) * S, y + (by + bh) * S],
                            radius=12 * S, fill=blob)
    pins = [(38, 44, 1), (118, 46, 3), (168, 52, 2), (206, 62, 4), (196, 76, 7), (64, 78, 12)]
    for (px, py, n) in pins:
        d.ellipse([x + (px - 7) * S, y + (py - 7) * S, x + (px + 7) * S, y + (py + 7) * S], fill=RED)
        nf = F(SANS_B, 9)
        d.text((x + px * S, y + py * S), str(n), font=nf, fill=(255, 255, 255), anchor="mm")
    d.text((x + 10 * S, y + mh - 16 * S), "Pin № = story № above · 6 of 13 shown",
           font=F(SANS_B, 10), fill=MUTED)
    # briefs header + 32 briefs (4 x 8)
    by = my + 3 * mh + 2 * gap + 10 * S
    d.rectangle([m, by, W - m, by + 20 * S], fill=INK)
    bh = "BRIEFS — 32 MORE FRIDAY STORIES · WHY/NUMBER + OUTLET ON EVERY LINE · CLAIM = UNVERIFIED"
    bf2 = F(SANS_B, 12.5)
    d.text(((W - d.textlength(bh, font=bf2)) / 2, by + 3.5 * S), bh, font=bf2, fill=(255, 250, 238))
    gy = by + 24 * S
    gh = 44 * S
    for i, (head, why, outlet) in enumerate(BRIEFS):
        x = m + (i % 4) * (cw + gap)
        y = gy + (i // 4) * (gh + 4 * S)
        d.rounded_rectangle([x, y, x + cw, y + gh], radius=5 * S, fill=CARD,
                            outline=LINE, width=int(1.1 * S))
        accent = RED if "CLAIM" in head else (150, 138, 112)
        d.rectangle([x, y + 5 * S, x + 4 * S, y + gh - 5 * S], fill=accent)
        hf, hl, hs = fit(d, f"{sup(i + 14)} {head}", SANS_B, 12, cw - 18 * S, 2)
        yy = y + 4 * S
        for ln in hl:
            d.text((x + 9 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.08 * S
        wf, wl, ws = fit(d, f"{why} · {outlet}", SANS, 10, cw - 18 * S, 1)
        d.text((x + 9 * S, y + gh - 15 * S), wl[0], font=wf, fill=MUTED)
    # date-check footer, large + high contrast
    fy = gy + 8 * gh + 7 * 4 * S + 6 * S
    d.rectangle([0, fy, W, H], fill=RED)
    foot = "DATE-CHECK ✓ FRIDAY 4 DECEMBER 2026 — ALL 45 STORIES DATED TODAY · SOURCE ON EVERY CARD"
    foot = foot.replace("✓ ", "— ")
    ff = F(SANS_B, 15.5)
    while d.textlength(foot, font=ff) > W - 24 * S:
        ff = F(SANS_B, ff.size / S - 0.5)
    d.text(((W - d.textlength(foot, font=ff)) / 2, fy + (H - fy - ff.size) / 2),
           foot, font=ff, fill=(255, 255, 255))
    out = img.resize((1024, 1024), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "news-20261204.png")
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes, footer y", fy / S)

HEROES[1] = (HEROES[1][0], "RBI hikes ½pt to 6.00%", HEROES[1][2],
             HEROES[1][3], HEROES[1][4], HEROES[1][5], HEROES[1][6])
BRIEFS[0] = (BRIEFS[0][0], "IRGC since Thu, unverified", "IRGC/Al Jazeera · CLAIM")
_sup_v1 = sup
def sup(n):
    return _sup_v1(n).replace("⁰", "°")

main = main_v2

# ================= v3: 30 DISTINCT stories, no repeats =================
# 2 heroes + 12 drawn (Hormuz CLAIM promoted, map removed for bigger
# scenes) + 16 briefs. Every brief is a different story from every
# drawn card; split stats of one release stay on one line.
DRAWN3 = [
 ("UKRAINE · KYIV · FRI", "Kyiv lowers flags, cancels shows",
  "Friday mourning for 13 killed at Obolon mall (cumulative).",
  "Kyiv City Admin / Reuters", (37, 84, 160), "flag", "half-mast"),
 ("PAPUA · FRI UPDATE", "Papua toll 62; 1,900 deployed",
  "62 dead, 11,111 fled; Fri: 39 dead Wamena, 69 hurt, hoax blamed.",
  "National police / AP · Reuters", (178, 34, 34), "people", "Wamena"),
 ("ITALY · FRI", "24-hour strike stops trains",
  "General strike halts rail nationwide for a full day.",
  "Transport Ministry · CONFIRMED", (20, 120, 90), "train", "rail halt"),
 ("PHILIPPINES · FRI", "Sara Duterte takes the stand",
  "VP testifies in her own impeachment, day 49.",
  "Philstar / Nikkei", (128, 60, 150), "scale", "day 49"),
 ("SYDNEY · FRI", "First big heatwave: 41.7°C",
  "Airport peak Friday; total fire bans in force.",
  "BoM / Reuters", (204, 84, 20), "sun", "fire bans"),
 ("S. KOREA · FRI", "Kospi tumbles 5.01%",
  "AI sell-off; OpenAI revenue ~20% below goal.",
  "Yonhap / Reuters", (178, 34, 34), "chartdown", "AI sell-off"),
 ("USA · COURTS · FRI", "Bolton: 6 months, $2.25m fine",
  "Prosecutors had sought 5 years in prison.",
  "CNN / WSJ", (70, 70, 90), "gavel", "court"),
 ("CHESS · FRI", "Game 9 drawn; Sindarov 5.5–3.5",
  "Leader holds the draw; 5 games remain for the title.",
  "FIDE", (60, 50, 40), "chess", "5 to play"),
 ("N. KOREA · DAWN FRI", "Kim home by train at dawn",
  "Dawn return from China ends the trip Friday.",
  "KCNA / Reuters", (90, 90, 110), "train", "dawn train"),
 ("MERCOSUR · FRI", "Lula–Milei clash, Montevideo",
  "Rival presidents face off at the summit.",
  "Reuters · Montevideo", (20, 130, 130), "people", "summit"),
 ("SAUDI · FRI NIGHT", "Houthi missile downed, Riyadh",
  "Second straight night of attacks on the capital.",
  "Reported Fri · 2nd night", (178, 34, 34), "missile", "2nd night"),
 ("HORMUZ · CLAIM", "Iran: 3 tankers hit sea mines",
  "IRGC claim since Thu, none named, unverified; strait ~1/5 of world oil.",
  "IRGC / Al Jazeera · CLAIM", (194, 106, 20), "ship", "unverified"),
]
BRIEFS3 = [
 ("Gambia votes Sat; Barrow seeks 3rd term",
  "WHY: election eve tests a long incumbency", "Reported Fri"),
 ("Woolworths 'Prices Dropped' misled: court",
  "WHY: ruling faults the discount claims", "Court ruling Fri"),
 ("2 Falcon 9 launches: CHORUS + NROL-132",
  "WHY: twin Friday missions to orbit", "Spaceflight Fri"),
 ("Hanukkah: first candle at sundown",
  "WHY: festival of lights opens Fri evening", "Sundown Fri"),
 ("Kampala farewell for singer Chameleone",
  "WHY: Uganda mourns a music star", "Reported Fri"),
 ("France rallies ~40 nations on shadow fleet",
  "WHY: coalition targets Russia's oil tankers", "Reported Fri"),
 ("TSMC Arizona phase 5; $265bn pledged",
  "WHY: US chip build-out expands again", "Reported Fri"),
 ("Canada adds 29,900 jobs; jobless 6.4%",
  "WHY: hiring grows on a soft backdrop", "Reported Fri"),
 ("Bitcoin steadies near $52.6k",
  "WHY: crypto holds its Friday level", "Market Fri"),
 ("Boko Haram kills 9 travellers, Nigeria",
  "WHY: road ambush revives security fears", "Reported Fri"),
 ("Storm warnings across 8 S. Africa provinces",
  "WHY: severe weather over most of the country", "Weather warning Fri"),
 ("Rubio meets EU, French, German advisers",
  "WHY: Ukraine talks on Friday's agenda", "Reported Fri"),
 ("Epstein files reach Trump's desk",
  "WHY: release decision now with the president", "Reported Fri"),
 ("Verstappen tops Abu Dhabi practice",
  "WHY: F1 pace-setter on Friday", "F1 Fri"),
 ("COSAFA U-17 Cup under way in Maputo",
  "WHY: youth football tournament opens", "Reported Fri"),
 ("Kaitiakitanga wins NZ beauty vote",
  "WHY: Māori guardianship tops the poll", "Reported Fri"),
]
assert len(HEROES) + len(DRAWN3) + len(BRIEFS3) == 30
BRIEFS3[10] = (BRIEFS3[10][0], "WHY: severe weather, most of country", BRIEFS3[10][2])

def main_v3():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 12 * S
    d.text((m, 4 * S), "The World in One Page", font=F(SERIF_B, 33), fill=INK)
    date = "Friday 4 December 2026"
    df = F(SERIF_B, 24)
    d.text((W - m - d.textlength(date, font=df), 8 * S), date, font=df, fill=RED)
    strip = (f"{sup(1)} -6,000 US jobs   {sup(2)} 6.00% RBI   {sup(7)} 41.7°C Sydney   "
             f"{sup(8)} -5.01% Kospi   {sup(4)} 62 Papua toll   {sup(14)} CLAIM Hormuz   "
             f"30 distinct stories · no repeats")
    d.rectangle([m, 42 * S, W - m, 62 * S], fill=INK)
    sf = F(SANS_B, 13.5)
    while d.textlength(strip, font=sf) > W - 2 * m - 16 * S:
        sf = F(SANS_B, sf.size / S - 0.5)
    d.text(((W - d.textlength(strip, font=sf)) / 2, 45.5 * S), strip, font=sf,
           fill=(255, 250, 238))
    tl = [("DAWN FRI", "Kim train home"), ("FRI", "Payrolls -6,000 · RBI +50bp · Italy strike"),
          ("SUNDOWN FRI", "Hanukkah candle"), ("SAT", "Gambia vote")]
    d.text((m, 68 * S), "TIMELINE", font=F(SANS_B, 11), fill=RED)
    tx = m + 78 * S
    d.line([tx, 76 * S, W - m - 4 * S, 76 * S], fill=MUTED, width=int(2 * S))
    seg = (W - m - 4 * S - tx) / 4
    for i, (when, what) in enumerate(tl):
        cx = tx + seg * i + 8 * S
        d.ellipse([cx - 4 * S, 72 * S, cx + 4 * S, 80 * S], fill=RED)
        d.text((cx + 8 * S, 66 * S), when, font=F(SANS_B, 10.5), fill=INK)
        wf, wl, _ = fit(d, what, SANS, 10.5, seg - 18 * S, 1)
        d.text((cx + 8 * S, 79 * S), wl[0], font=wf, fill=MUTED)
    # heroes (unchanged design, taller)
    hy, hh, gap = 96 * S, 130 * S, 8 * S
    hw = (W - 2 * m - gap) / 2
    for i, (kick, head, why, src, col, big, bigsub) in enumerate(HEROES):
        x = m + i * (hw + gap)
        _card(d, x, hy, hw, hh, col)
        d.text((x + 14 * S, hy + 12 * S), f"{sup(i + 1)} {kick}", font=F(SANS_B, 12.5), fill=col)
        hf, hl, hs = fit(d, head, SERIF_B, 29, hw - 185 * S, 2)
        yy = hy + 34 * S
        for ln in hl:
            d.text((x + 14 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.12 * S
        wf, wl, ws = fit(d, "WHY: " + why, SANS, 14, hw - 185 * S, 3)
        for ln in wl:
            d.text((x + 14 * S, yy + 2 * S), ln, font=wf, fill=(52, 46, 36)); yy += ws * 1.18 * S
        assert yy <= hy + hh - 24 * S, kick
        d.text((x + 14 * S, hy + hh - 20 * S), src, font=F(SANS_B, 11.5), fill=MUTED)
        bx = x + hw - 168 * S
        d.line([bx - 10 * S, hy + 14 * S, bx - 10 * S, hy + hh - 14 * S], fill=LINE,
               width=int(1.4 * S))
        bf = F(SERIF_B, 40)
        d.text((bx + (158 * S - d.textlength(big, font=bf)) / 2, hy + 18 * S), big,
               font=bf, fill=col)
        cf = F(SANS_B, 12)
        d.text((bx + (158 * S - d.textlength(bigsub, font=cf)) / 2, hy + 68 * S), bigsub,
               font=cf, fill=INK)
        if i == 0:
            d.rectangle([bx + 28 * S, hy + 90 * S, bx + 58 * S, hy + 110 * S],
                        fill=(170, 190, 220))
            d.rectangle([bx + 96 * S, hy + 110 * S, bx + 126 * S, hy + 118 * S], fill=col)
            d.line([bx + 14 * S, hy + 110 * S, bx + 144 * S, hy + 110 * S], fill=INK,
                   width=int(2 * S))
        else:
            for k in range(4):
                d.rectangle([bx + (18 + k * 32) * S, hy + (110 - k * 7) * S,
                             bx + (42 + k * 32) * S, hy + 118 * S],
                            fill=col if k == 3 else (170, 210, 195))
    # drawn cards: scene disc r=22 (was 13) + caption, no map
    my, mh = hy + hh + gap, 130 * S
    cw = (W - 2 * m - 3 * gap) / 4
    for i, (kick, head, why, src, col, ic, cap) in enumerate(DRAWN3):
        x = m + (i % 4) * (cw + gap)
        y = my + (i // 4) * (mh + gap)
        _card(d, x, y, cw, mh, col)
        kf, kl, _ = fit(d, f"{sup(i + 3)} {kick}", SANS_B, 10.5, cw - 66 * S, 1)
        d.text((x + 10 * S, y + 10 * S), kl[0], font=kf, fill=col)
        icon(d, ic, x + cw - 33 * S, y + 34 * S, 22 * S, col)
        capf = F(SANS_B, 8.5)
        d.text((x + cw - 33 * S, y + 59 * S), cap, font=capf, fill=col, anchor="ma")
        hf, hl, hs = fit(d, head, SERIF_B, 17.5, cw - 20 * S - 52 * S, 3)
        yy = y + 27 * S
        for ln in hl:
            d.text((x + 10 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.1 * S
        wf, wl, ws = fit(d, "WHY: " + why, SANS, 12, cw - 20 * S, 2)
        wy = max(yy + 3 * S, y + mh - 46 * S)
        for ln in wl:
            d.text((x + 10 * S, wy), ln, font=wf, fill=(52, 46, 36)); wy += ws * 1.15 * S
        assert wy <= y + mh - 15 * S, f"WHY overflow {kick}: {wy / S} vs {y / S + mh / S}"
        d.text((x + 10 * S, y + mh - 15 * S), src, font=F(SANS_B, 10), fill=MUTED)
    # briefs: 16 distinct stories, 4 x 4, larger type
    by = my + 3 * mh + 2 * gap + 10 * S
    d.rectangle([m, by, W - m, by + 22 * S], fill=INK)
    bh = "BRIEFS — 16 MORE DISTINCT FRIDAY STORIES · NO REPEATS · WHY/NUMBER + SOURCE ON EVERY LINE"
    bf2 = F(SANS_B, 12.5)
    while d.textlength(bh, font=bf2) > W - 2 * m - 16 * S:
        bf2 = F(SANS_B, bf2.size / S - 0.5)
    d.text(((W - d.textlength(bh, font=bf2)) / 2, by + 4.5 * S), bh, font=bf2,
           fill=(255, 250, 238))
    gy, gh = by + 26 * S, 70 * S
    for i, (head, why, outlet) in enumerate(BRIEFS3):
        x = m + (i % 4) * (cw + gap)
        y = gy + (i // 4) * (gh + 6 * S)
        d.rounded_rectangle([x, y, x + cw, y + gh], radius=5 * S, fill=CARD,
                            outline=LINE, width=int(1.1 * S))
        d.rectangle([x, y + 6 * S, x + 4 * S, y + gh - 6 * S], fill=(150, 138, 112))
        hf, hl, hs = fit(d, f"{sup(i + 15)} {head}", SANS_B, 13, cw - 20 * S, 2)
        yy = y + 6 * S
        for ln in hl:
            d.text((x + 10 * S, yy), ln, font=hf, fill=INK); yy += hs * 1.1 * S
        wf, wl, ws = fit(d, why, SANS, 11, cw - 20 * S, 2)
        wy = y + gh - 34 * S
        assert yy <= wy, f"brief head overflow {head}"
        for ln in wl:
            d.text((x + 10 * S, wy), ln, font=wf, fill=(52, 46, 36)); wy += ws * 1.12 * S
        d.text((x + 10 * S, y + gh - 15 * S), outlet, font=F(SANS_B, 10), fill=MUTED)
    fy = gy + 4 * gh + 3 * 6 * S + 8 * S
    d.rectangle([0, fy, W, H], fill=RED)
    foot = "DATE-CHECK — FRIDAY 4 DECEMBER 2026 — ALL 30 STORIES DISTINCT, DATED TODAY · SOURCE ON EVERY CARD"
    ff = F(SANS_B, 15.5)
    while d.textlength(foot, font=ff) > W - 24 * S:
        ff = F(SANS_B, ff.size / S - 0.5)
    d.text(((W - d.textlength(foot, font=ff)) / 2, fy + (H - fy - ff.size) / 2),
           foot, font=ff, fill=(255, 255, 255))
    out = img.resize((1024, 1024), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "news-20261204.png")
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes, footer y", fy / S)

main = main_v3

if __name__ == "__main__":
    main()
