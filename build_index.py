"""Rebuild index.html and README.md from games.json.

To add a game: put its HTML file here, add an entry to games.json, run `python3 build_index.py`.
Stops with an error if a listed file is missing, or a game file isn't listed.
"""
import datetime
import html
import json
import pathlib
import re

here = pathlib.Path(__file__).parent
groups = json.loads((here / "games.json").read_text())["groups"]
now = datetime.datetime.now(datetime.timezone.utc)
stamp, build = now.strftime("%Y-%m-%dT%H:%M:%SZ"), now.strftime("ARCD-%Y%m%d-%H%MZ")

listed = {g["file"] for gr in groups for g in gr["games"] if "file" in g}
present = {p.name for p in here.glob("*.html")} - {"index.html"}
if listed != present:
    raise SystemExit(f"Missing files: {sorted(listed - present)}. Not in games.json: {sorted(present - listed)}")


def game_build(name):
    found = re.search(r"(?:ARCD|CLIP)-\d{8}-\d{4}Z", (here / name).read_text())
    if not found:
        raise SystemExit(f"No build id in {name}")
    return found[0]


cards, rows = [], []
for gr in groups:
    cards.append(f"<h2>{html.escape(gr['name'])}</h2>\n<ul>")
    for g in gr["games"]:
        link, tag = g.get("file") or g["url"], game_build(g["file"]) if "file" in g else "online"
        cards.append(f'<li><a href="{html.escape(link)}"><b>{html.escape(g["name"])}</b><span>{html.escape(g["about"])}</span><small>{tag}</small></a></li>')
        rows.append(f"| [{g['name']}]({link}) | {g['about']} | {tag} |")
    cards.append("</ul>")

count = len(rows)
(here / "index.html").write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Learning games</title>
<!-- BUILD: {build} | SHIPPED: {stamp} -->
<meta name="build-id" content="{build}">
<meta name="shipped-utc" content="{stamp}">
<style>
:root{{color-scheme:light dark;--bg:#f3f1ef;--card:#fcfbfa;--ink:#141110;--ink2:#55504c;--line:#e3ddd8;--acc:#0b6a62}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14110f;--card:#1c1917;--ink:#f0ece9;--ink2:#c6beb8;--line:#302a27;--acc:#5cc9bb}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:960px;margin:0 auto;padding:24px 16px 40px}}
h1{{font-size:28px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px}}
p{{color:var(--ink2);margin:0}}
ul{{list-style:none;margin:0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(270px,1fr))}}
a{{display:flex;flex-direction:column;gap:4px;height:100%;padding:14px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:inherit;text-decoration:none}}
a:hover,a:focus-visible{{border-color:var(--acc);outline:none}}
b{{color:var(--acc)}}
span{{font-size:14px}}
small{{margin-top:auto;color:var(--ink2);font:11px ui-monospace,monospace}}
footer{{margin-top:32px;color:var(--ink2);font:11px ui-monospace,monospace}}
</style>
</head>
<body>
<main>
<h1>Learning games</h1>
<p>{count} games. Each is a single file that plays offline and saves in your browser, except where noted.</p>
{chr(10).join(cards)}
<footer>{build} · {stamp}</footer>
</main>
</body>
</html>
""")
(here / "README.md").write_text(f"""# Learning games

Generated (UTC): {stamp}

Each game is one HTML file that plays offline. Open `index.html` for the menu, and keep it in the same folder as the games.

To add a game, put its file here, add it to `games.json`, and run `python3 build_index.py`.

| Game | About | Build |
|---|---|---|
{chr(10).join(rows)}
""")
print(build, stamp, count, "games")
