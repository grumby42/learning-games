"""Rebuild index.html and README.md from games.json.

To add a game: put its HTML file here, two 400 x 300 gameplay pictures in thumbs/ (NAME_light.webp and
NAME_dark.webp), add an entry to games.json, run `python3 build_index.py`.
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


def save_key(name):
    """The name each game saves under in the browser, so the menu can read its scores."""
    found = re.search(r'\bKEY ?= ?"([\w.]+)"', (here / name).read_text())
    if not found:
        raise SystemExit(f"No save key in {name}")
    return found[1]


def game_build(name):
    found = re.search(r"(?:ARCD|CLIP)-\d{8}-\d{4}Z", (here / name).read_text())
    if not found:
        raise SystemExit(f"No build id in {name}")
    return found[0]


data = [
    {k: g[k] for k in ("file", "name", "skills", "missions")} | {"key": save_key(g["file"])}
    for gr in groups for g in gr["games"] if "file" in g
]
# menu.js is written into the page, so the menu stays a single file
script = f'const BUILD = "{build}", GAMES = {json.dumps(data, ensure_ascii=False)};\n'.replace("</", "<\\/") + (here / "menu.js").read_text()
cards, rows = [], []


def thumb(g):
    """A small gameplay picture, one for light screens and one for dark."""
    name = pathlib.Path(g["file"]).stem if "file" in g else g["name"].lower()
    for mode in ("light", "dark"):
        if not (here / "thumbs" / f"{name}_{mode}.webp").exists():
            raise SystemExit(f"No picture thumbs/{name}_{mode}.webp")
    return f'<picture><source srcset="thumbs/{name}_dark.webp" media="(prefers-color-scheme:dark)"><img src="thumbs/{name}_light.webp" alt="" width="400" height="300" loading="lazy" decoding="async"></picture>'


for gr in groups:
    cards.append(f"<h2>{html.escape(gr['name'])}</h2>\n<ul>")
    for g in gr["games"]:
        link, tag = g.get("file") or g["url"], game_build(g["file"]) if "file" in g else "online"
        cards.append(f'<li><a href="{html.escape(link)}"{' data-f="' + html.escape(g["file"]) + '"' if "file" in g else ""}>{thumb(g)}<b>{html.escape(g["name"])}</b><span>{html.escape(g["about"])}</span><em class="pr"></em><small>{tag}</small></a></li>')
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
ul{{list-style:none;margin:0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}}
a{{display:flex;flex-direction:column;gap:4px;height:100%;padding:14px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:inherit;text-decoration:none}}
li a{{display:grid;grid-template-columns:120px 1fr;grid-template-rows:auto auto auto 1fr;gap:3px 12px;padding:12px}}
li picture{{grid-row:1/5}}
li img{{display:block;width:120px;height:90px;object-fit:cover;border:1px solid var(--line);border-radius:8px;background:var(--bg)}}
li b,li span,li em,li small{{grid-column:2;min-width:0}}
li small{{align-self:end}}
a:hover,a:focus-visible{{border-color:var(--acc);outline:none}}
b{{color:var(--acc)}}
span{{font-size:14px}}
small{{margin-top:auto;color:var(--ink2);font:11px ui-monospace,monospace}}
.pr{{font-style:normal;font-size:13px;color:var(--ink2)}}
a.on{{border-left:4px solid var(--acc)}}
#panel{{margin-top:18px;padding:16px;border:1px solid var(--line);border-radius:12px;background:var(--card)}}
#panel h2{{margin:0 0 10px}}
h3{{font-size:15px;margin:18px 0 6px}}
summary{{cursor:pointer;min-height:44px;padding:12px 0;font-weight:600;font-size:15px}}
details{{margin-top:8px}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:8px}}
.tile{{background:var(--bg);border-radius:10px;padding:10px;display:flex;flex-direction:column}}
.tile small{{font:12px system-ui,sans-serif;margin:0}}
.tile strong{{font-size:20px}}
.say{{margin-top:10px}}
.sk{{display:grid;grid-template-columns:1fr auto;gap:3px 10px;padding:8px 0;border-top:1px solid var(--line)}}
.sk b{{color:inherit;font-size:14px}}
.sk em{{font-style:normal;font-size:13px;color:var(--ink2)}}
.sk span,.sk .bar{{grid-column:1/-1}}
.sk span{{font-size:13px;color:var(--ink2)}}
.bar{{height:7px;border-radius:4px;background:var(--bg);overflow:hidden}}
.bar i{{display:block;height:100%;background:var(--acc)}}
.nx{{height:auto;margin-top:8px}}
.fine,#bMsg,#confT{{font-size:13px;margin-top:10px}}
.btns{{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}}
.btns button,.btns label{{min-height:44px;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:none;color:inherit;font:14px system-ui,sans-serif;cursor:pointer}}
.btns label:focus-within,.btns button:focus-visible{{outline:2px solid var(--acc)}}
#inp{{position:absolute;opacity:0;width:1px;height:1px}}
footer{{margin-top:32px;color:var(--ink2);font:11px ui-monospace,monospace}}
</style>
</head>
<body>
<main>
<h1>Learning games</h1>
<p>{count} games. Each is a single file that plays offline and saves in your browser, except where noted.</p>
<section id="panel"><h2>How you're doing</h2><div id="prog"></div></section>
{chr(10).join(cards)}
<h2>Keep your progress safe</h2>
<p>Everything is saved in this browser only. Clearing site data erases it, so save a backup file now and then. You can also use one to move to another phone or computer.</p>
<div class="btns"><button type="button" id="out">Save a backup</button><label>Restore a backup<input type="file" id="inp" accept="application/json,.json"></label></div>
<p id="bMsg" aria-live="polite"></p>
<div id="conf" hidden><p id="confT"></p><div class="btns"><button type="button" id="yes">Restore</button><button type="button" id="no">Cancel</button></div></div>
<footer>{build} · {stamp}</footer>
</main>
<script>
{script}</script>
</body>
</html>
""")
(here / "README.md").write_text(f"""# Learning games

Generated (UTC): {stamp}

Each game is one HTML file that plays offline. Open `index.html` for the menu, and keep it in the same folder as the games and the `thumbs` folder.

To add a game, put its file here and two gameplay pictures in `thumbs/`, add it to `games.json` with its missions and skills, and run `python3 build_index.py`.

| Game | About | Build |
|---|---|---|
{chr(10).join(rows)}
""")
print(build, stamp, count, "games")
