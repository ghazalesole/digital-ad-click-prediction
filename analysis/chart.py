"""Build the cumulative gains figure from the public counts using only Python."""
from html import escape
from pathlib import Path

from click_metrics import load


def figure(rows):
    first, third, last = rows[0], rows[2], rows[-1]
    ink, muted, teal, slate = "#122C3E", "#485E70", "#00796C", "#7A8D99"
    content = []

    def text(x, y, s, size=18, color=ink, weight=400, align="start"):
        content.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                       f'font-weight="{weight}" text-anchor="{align}">{escape(s)}</text>')

    def line(x, y, u, v, color, width=1, dash=""):
        style = f' stroke-dasharray="{dash}"' if dash else ""
        content.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" '
                       f'stroke="{color}" stroke-width="{width}"{style}/>')

    def point(x, y):
        return round(98 + x * 634, 2), round(420 - y * 280, 2)

    content.append('<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="514" '
                   'viewBox="0 0 1120 514" role="img" aria-labelledby="title desc">')
    content.append('<title id="title">Observed clicks by share of ranked impressions</title>')
    content.append(f'<desc id="desc">The highest scoring tenth contained {first.clicks} '
                   f'of {last.clicks} clicks. A random tenth would contain '
                   f'{first.share * last.clicks:.1f} clicks on average.</desc>')
    content.append('<rect width="1120" height="514" rx="16" fill="#F6F9F9"/>')
    content.append('<g font-family="Arial, Helvetica, sans-serif">')
    text(38, 44, "How concentrated were the clicks?", 32, ink, 700)
    text(39, 80, f"Logistic regression  /  {last.impressions:,} validation impressions  /  "
                 f"{last.clicks:,} observed clicks", 19, muted)
    text(38, 119, "Share of all clicks", 17, ink, 700)
    for tick in range(6):
        x, y = point(tick / 5, tick / 5)
        line(98, y, 732, y, "#CEDCDC" if tick else "#A4B8BE")
        text(82, y+6, f"{tick*20}%", 17, muted, align="end")
        text(x, 449, f"{tick*20}%", 17, muted, align="middle")
    text(415, 490, "Share of impressions, highest scores first", 18, ink, 700, "middle")
    line(98, 420, 732, 140, slate, 2.5, "8 7")
    text(508, 320, "Random ranking", 17, muted)
    points = [point(0, 0)] + [point(r.share, r.capture) for r in rows]
    path = " ".join(f"{x},{y}" for x, y in points)
    content.append(f'<polyline points="{path}" stroke="{teal}" stroke-linejoin="round" '
                   'stroke-width="4.5" fill="none"/>')
    for r, (x, y) in zip(rows, points[1:]):
        if r in [first, third]:
            line(x, y, x, 420, teal, 1.5, "5 6")
            text(x-6, y-19, f"{r.capture:.1%}", 19, teal, 700, "middle")
        radius = 7 if r in [first, third] else 4.5
        content.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{teal}" '
                       'stroke="#F6F9F9" stroke-width="2"/>')
    content.append('<rect x="782" y="116" width="307" height="335" rx="14" fill="#123346"/>')
    for r, y in [(first, 155), (third, 321)]:
        text(809, y, f"TOP {r.share:.0%}   /   {r.impressions:,} IMPRESSIONS", 15, "#90E4D2", 700)
        text(809, y+50, f"{r.clicks} of {last.clicks} clicks", 30, "#FFFFFF", 700)
        text(809, y+85, f"{r.ctr:.2%} click rate", 20, "#E2ECF0")
        text(809, y+111, f"{r.lift:.2f}× the overall rate", 18, "#E2ECF0")
    line(809, 287, 1061, 287, "#456572")
    content.append("</g></svg>")
    return "\n".join(content) + "\n"


if __name__ == "__main__":
    chart = figure(load("results/deciles.csv"))
    Path("assets/click-ranking.svg").write_text(chart, encoding="utf-8")
