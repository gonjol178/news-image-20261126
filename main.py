"""The Horizon Herald — one image summing up Thursday 26 November 2026.

Draws a one-page broadsheet at 1024x1024 with compose.py (pure stdlib)
and writes entry.png to $MAKEFUN_OUTPUT_DIR (default "out").

Every story below was checked against at least two independent news wires
on the morning of 26 November 2026; the sources are listed in
BUILD-REPORT.md. Nothing is invented: figures are the wires' own, claims
are attributed to whoever made them.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compose import (Canvas, PAPER, INK, NAVY, GOLD, RED, GREY, LIGHT,
                     WHITE, text_width, tanker_scene, market_chart, flame)

W = 1024
H = 1024
MARGIN = 32
COL_W = (W - 2 * MARGIN - 24) // 2   # two text columns, 24 px gutter


def kicker(cv, x, y, label, color=RED):
    cv.text(x, y, label, 2, color)
    return y + 20


def headline(cv, x, y, text, scale, max_w, color=INK):
    for line in cv.wrap(text, scale, max_w):
        cv.text(x, y, line, scale, color)
        y += 8 * scale + 4
    return y


def rule(cv, x, y, w, color=INK, thick=2):
    cv.rect(x, y, w, thick, color)
    return y + thick


def story(cv, x, y, width, kick, head, body, head_scale=2):
    y = kicker(cv, x, y, kick)
    y = headline(cv, x, y, head, head_scale, width)
    y = rule(cv, x, y + 2, width, GOLD, 3) + 8
    y = cv.paragraph(x, y, body, 2, INK, width)
    return y


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.rect(0, 0, W, 110, NAVY)
    cv.rect(0, 110, W, 4, GOLD)
    cv.text_center(W // 2, 22, 'THE HORIZON HERALD', 5, WHITE)
    cv.text_center(W // 2, 76, 'ONE DAY\u2019S WORLD NEWS \u2014 IN ONE IMAGE', 2, GOLD)

    # ---- dateline ------------------------------------------------------
    y = 132
    cv.text(MARGIN, y, 'THURSDAY, 26 NOVEMBER 2026', 2, INK)
    right = 'VOL. I \u2014 No. 26'
    cv.text(W - MARGIN - text_width(right, 2), y, right, 2, INK)
    y = rule(cv, MARGIN, y + 24, W - 2 * MARGIN, INK, 2) + 10

    # ---- lead story: Hormuz -------------------------------------------
    lead_top = y
    y = kicker(cv, MARGIN, y, 'STRAIT OF HORMUZ \u2022 OIL')
    y = headline(cv, MARGIN, y,
                 'HOUTHIS STRIKE SAUDI REFINERY, MINES HIT HORMUZ',
                 3, 560)
    y = rule(cv, MARGIN, y + 2, 560, GOLD, 3) + 8
    body_end = cv.paragraph(
        MARGIN, y,
        'Yemen\u2019s Houthis said they struck Saudi Arabia\u2019s Ras Tanura '
        'refinery, the kingdom\u2019s largest, and Iran\u2019s Revolutionary '
        'Guards said two tankers hit naval mines in the Strait of Hormuz. '
        'Brent crude rose in early Asian trade on Thursday to $94.71 a '
        'barrel. Riyadh said it shot down four drones over Ras Tanura.',
        2, INK, 560)
    tanker_scene(cv, 620, lead_top + 8, 372, 220)
    cv.rect(620, lead_top + 228, 372, 24, NAVY)
    cv.text(628, lead_top + 234, 'A TANKER BURNS IN THE STRAIT', 1, WHITE)

    y = max(body_end, lead_top + 252) + 10
    y = rule(cv, MARGIN, y, W - 2 * MARGIN, INK, 2) + 10

    # ---- row two: Kim (left) and markets (right) -----------------------
    row2 = y
    kim_end = story(
        cv, MARGIN, row2, COL_W,
        'NORTH KOREA \u2022 NUCLEAR',
        'KIM ORDERS WIDER TACTICAL NUCLEAR DEPLOYMENT',
        'North Korea\u2019s Kim Jong Un called deploying tactical nuclear '
        'weapons an urgent task, state media KCNA reported. He said the '
        'North\u2019s status as a nuclear-weapons state was '
        '\u201cabsolutely inviolable\u201d.')
    mkt_end = story(
        cv, MARGIN + COL_W + 24, row2, COL_W,
        'MARKETS \u2022 ASIA',
        'ASIAN SHARES REBOUND AFTER WEDNESDAY\u2019S ROUT',
        'Asian shares bounced on Thursday after Wall Street fought back '
        'from deep lows. Japan\u2019s Nikkei gained 1.6% and South Korea\u2019s '
        'Kospi rose 1.9%, with Taiwan\u2019s Taiex up 2%.')
    chart_top = max(kim_end, mkt_end) + 4
    market_chart(cv, MARGIN + COL_W + 24, chart_top, COL_W, 60)

    y = max(chart_top + 60, kim_end, mkt_end) + 10
    y = rule(cv, MARGIN, y, W - 2 * MARGIN, INK, 2) + 10

    # ---- row three: tariffs (left) and Cairo (right) --------------------
    row3 = y
    tar_end = story(
        cv, MARGIN, row3, COL_W,
        'TRADE \u2022 UNITED STATES',
        'U.S. TARIFFS HIT 14 PARTNERS',
        'Washington proposed new tariffs on 14 partners after a probe '
        'into excess capacity, with the highest rates aimed at China.')
    flame(cv, MARGIN + COL_W + 24 + COL_W - 26, row3 + 2, 18)
    cai_end = story(
        cv, MARGIN + COL_W + 24, row3, COL_W,
        'EGYPT \u2022 DISASTER',
        '31 KILLED IN CAIRO TANKER FIRE',
        'A fuel tanker overturned and caught fire on Cairo\u2019s Ring Road, '
        'killing at least 31 and injuring 21, Egypt\u2019s health ministry '
        'said.')

    # ---- in brief -------------------------------------------------------
    by = max(tar_end, cai_end) + 10
    cv.rect(MARGIN, by, W - 2 * MARGIN, 96, LIGHT)
    cv.rect(MARGIN, by, W - 2 * MARGIN, 3, NAVY)
    cv.text(MARGIN + 12, by + 8, 'IN BRIEF', 2, NAVY)
    briefs = [
        ('SPACE \u2014 ', 'FCC clears SpaceX \u201cStarmind\u201d satellites.'),
        ('UKRAINE \u2014 ', 'Kyiv says it hit Savasleyka air base.'),
        ('GAZA \u2014 ', 'Drone strike kills three in Gaza City.'),
        ('U.S. \u2014 ', 'Macy\u2019s delays Thanksgiving parade.'),
    ]
    bw = (W - 2 * MARGIN - 24 - 48) // 2
    xs = [MARGIN + 12, MARGIN + 12 + bw + 24, MARGIN + 12,
          MARGIN + 12 + bw + 24]
    ys = [by + 28, by + 28, by + 60, by + 60]
    for i, (lead, rest) in enumerate(briefs):
        x = xs[i]
        yy = ys[i]
        cv.text(x, yy, lead, 2, RED)
        lx = x + text_width(lead, 2)
        for ln, line in enumerate(cv.wrap(rest, 2, bw - text_width(lead, 2))):
            cv.text(lx if ln == 0 else x, yy + ln * 18, line, 2, INK)

    # ---- footer ---------------------------------------------------------
    cv.text_center(W // 2, by + 104,
                   'THE HORIZON HERALD \u2014 THURSDAY, 26 NOVEMBER 2026 '
                   '\u2014 EVERY STORY CHECKED AGAINST TWO INDEPENDENT WIRES',
                   1, GREY)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', 'out')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(build().png_bytes())
    print('wrote', path)


if __name__ == '__main__':
    main()
