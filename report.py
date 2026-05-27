"""
Генератор HTML-отчётов в стиле OBSERVER.
"""

from datetime import datetime
from html import escape


CSS = """
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  margin: 0; padding: 0;
  background: #121212; color: #eaeaea;
  font-size: 15px; line-height: 1.55;
}
.container {
  max-width: 880px; margin: 24px auto; padding: 24px;
  background: #1e1e1e; border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.4);
}
h1.observer-title { color: #90caf9; margin: 0 0 4px 0; font-size: 22px; }
.observer-sub { color: #9aa0a6; font-size: 13px; margin-bottom: 18px; }
hr.observer-divider {
  border: none; border-top: 1px solid #2a2a2a; margin: 18px 0 22px 0;
}
section.report-card {
  background: #181818; border: 1px solid #262626; border-radius: 10px;
  padding: 16px 18px; margin: 14px 0;
}
section.report-card h2, section.report-card h3 {
  color: #90caf9; margin: 0 0 10px 0; font-size: 17px;
}
.k-subcount { color: #777; font-weight: 400; font-size: 0.85em; margin-left: 4px; }
dl.report-details { margin: 0; }
dl.report-details dt { color: #9aa0a6; font-size: 13px; margin-top: 8px; }
dl.report-details dd { margin: 2px 0 0 0; color: #eaeaea; word-break: break-all; }
table { width: 100%; border-collapse: collapse; margin-top: 6px; }
th, td { padding: 8px 10px; text-align: left; border-bottom: 1px solid #262626; }
th { color: #90caf9; font-weight: 600; background: #1c1c1c; }
td a { color: #80d8ff; word-break: break-all; }
.report-card a { color: #80d8ff; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.tags span {
  padding: 3px 10px; background: #242424; border-radius: 6px;
  color: #eaeaea; font-size: 13px;
}
.badge-danger { background: #3a1a1a; border-color: #7f2f2f; }
.badge-ok { background: #1a3a1a; border-color: #2f7f2f; }
.code-block {
  background: #141414; border: 1px solid #2a2a2a; border-radius: 6px;
  padding: 10px 14px; font-family: monospace; font-size: 13px;
  color: #a8d8a8; word-break: break-all; white-space: pre-wrap;
}
ul.plain-list { list-style: none; padding: 0; margin: 0; }
ul.plain-list li { padding: 5px 0; border-bottom: 1px dashed #2a2a2a; color: #eaeaea; }
ul.plain-list li:last-child { border-bottom: none; }
.map-btn {
  display: inline-block; margin-top: 8px; padding: 6px 14px;
  background: #1a2a3a; border: 1px solid #3a5a7a; border-radius: 6px;
  color: #80d8ff; text-decoration: none; font-size: 13px;
}
.map-btn:hover { background: #2a3a4a; }
@media (max-width: 600px) {
  .container { margin: 0; border-radius: 0; padding: 16px; }
}
"""


def _render_section(s: dict) -> str:
    sid = escape(s.get("id", ""))
    title = escape(s.get("title", ""))
    stype = s.get("type", "text")
    badge_class = f" badge-{s['badge']}" if s.get("badge") else ""

    html = f'<section class="report-card{badge_class}" id="{sid}">\n'
    html += f'<h2>{title}'
    if s.get("count"):
        html += f'<small class="k-subcount">({s["count"]})</small>'
    html += '</h2>\n<div class="report-card__body">\n'

    if stype == "details":
        html += '<dl class="report-details">\n'
        for key, val in s.get("items", []):
            html += f'<dt>{escape(str(key))}</dt>\n'
            val_str = str(val)
            if val_str.startswith("http"):
                html += f'<dd><a href="{escape(val_str)}" target="_blank">{escape(val_str)}</a></dd>\n'
            else:
                html += f'<dd>{escape(val_str)}</dd>\n'
        html += '</dl>\n'

    elif stype == "table":
        headers = s.get("headers", [])
        rows = s.get("rows", [])
        html += '<table>\n<thead><tr>'
        for h in headers:
            html += f'<th>{escape(h)}</th>'
        html += '</tr></thead>\n<tbody>\n'
        for row in rows:
            html += '<tr>'
            for i, cell in enumerate(row):
                cell_str = str(cell)
                if cell_str.startswith("http"):
                    html += f'<td><a href="{escape(cell_str)}" target="_blank">{escape(cell_str)}</a></td>'
                else:
                    html += f'<td>{escape(cell_str)}</td>'
            html += '</tr>\n'
        html += '</tbody>\n</table>\n'

    elif stype == "list":
        html += '<ul class="plain-list">\n'
        for item in s.get("items", []):
            html += f'<li>{escape(str(item))}</li>\n'
        html += '</ul>\n'

    elif stype == "tags":
        html += '<div class="tags">\n'
        for item in s.get("items", []):
            html += f'<span>{escape(str(item))}</span>\n'
        html += '</div>\n'

    elif stype == "links":
        html += '<ul class="plain-list">\n'
        for name, url in s.get("items", []):
            html += f'<li><b>{escape(name)}:</b> <a href="{escape(url)}" target="_blank">{escape(url)}</a></li>\n'
        html += '</ul>\n'

    elif stype == "code":
        html += f'<div class="code-block">{escape(s.get("content",""))}</div>\n'

    elif stype == "map_link":
        lat, lon = s.get("lat"), s.get("lon")
        label = escape(s.get("label", ""))
        osm = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}&zoom=12"
        gmaps = f"https://maps.google.com/?q={lat},{lon}"
        html += f'<p>{label}</p>\n'
        html += f'<a class="map-btn" href="{osm}" target="_blank">📍 OpenStreetMap</a> '
        html += f'<a class="map-btn" href="{gmaps}" target="_blank">🗺 Google Maps</a>\n'

    else:  # text
        html += f'<p>{escape(str(s.get("content", "")))}</p>\n'

    html += '</div>\n</section>\n'
    return html


TYPE_ICONS = {
    "phone":    "📞",
    "domain":   "🌐",
    "ip":       "🔍",
    "email":    "📧",
    "username": "👤",
}


def generate_html_report(query: str, query_type: str, sections: dict) -> str:
    icon = TYPE_ICONS.get(query_type, "👁")
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    q = escape(query)

    body = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>OBSERVER — {q}</title>
<style>{CSS}</style>
</head>
<body>
<div class="container">
  <h1 class="observer-title">👁 OBSERVER — результат анализа</h1>
  <div class="observer-sub">
    {icon} Запрос: <b>{q}</b> &nbsp;·&nbsp; {escape(now)}
  </div>
  <hr class="observer-divider">
"""

    for section in sections.get("sections", []):
        body += _render_section(section)

    body += "\n</div>\n</body>\n</html>"
    return body
