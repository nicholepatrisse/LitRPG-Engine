"""Build a reviewable static portal and a complete, versioned release."""
from argparse import ArgumentParser
from html import escape
from pathlib import Path
import re
from shutil import copyfile
import subprocess
import sys
from urllib.parse import quote
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image, ImageOps

from starter_content import read_starters

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
FEEDBACK_FORM = (ROOT / "feedback/form-url.txt").read_text().strip()
SITE = ROOT / "website"
ART = ROOT / "art"
ITEMS = {
    "rules": ("02_PLAY_RULES.md", "engine/02_PLAY_RULES.md"),
    "state": ("03_CAMPAIGN_STATE.md", "engine/03_CAMPAIGN_STATE.md"),
    "instructions": ("Project-Instructions.txt", "engine/Project-Instructions.txt"),
    "art_guide": ("Art-Reference-Guide.md", "art/README.md"),
    "feedback": ("Playtest-Feedback.md", "feedback/Feedback Form.md"),
    "issue_guide": ("Report-a-Gameplay-Issue.md", "feedback/Reporting a Gameplay Issue.md"),
    "changelog": ("CHANGELOG.md", "CHANGELOG.md"),
}
KIT = f"LitRPG-Engine-v{VERSION}-Complete-Kit.zip"
ART_PACK = f"LitRPG-Engine-v{VERSION}-Art-References.zip"
ART_REFERENCES = (
    "STYLE_BIOME.png", "STYLE_COMBAT.png", "STYLE_CREATURES.png",
    "STYLE_DUNGEON.png", "STYLE_FEMALE_PORTRAIT.png", "STYLE_INTIMACY.png",
    "STYLE_MALE_PORTRAIT.png", "STYLE_MASTER.png", "STYLE_SAFE_ROOM.png",
)
HANDBOOK = f"LitRPG-Engine-v{VERSION}-Player-Handbook.pdf"
CAMPAIGN_ART = {
    "foreclosed": "A bus driver meets an interdimensional claims adjuster holding a treasure chest",
    "grand": "An adventurer offers a sealed invitation at a candlelit canal restaurant",
    "drowned": "Two sailors discover a golden diadem held by a submerged marble hand",
    "wild": "A frontier explorer meets the gaze of an enormous antlered creature",
    "midnight": "A bidder raises a paddle as an auctioneer presents a glowing emerald relic",
}

def section_copy():
    front, campaigns, template_intro, template, adjust_intro, adjustments = read_starters()
    cards = []
    for key, title, tagline, intro, prompt in campaigns:
        description = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in intro)
        cards.append(f"""<article class="campaign-card">
<img src="assets/{key}.webp" width="900" height="506" loading="lazy" alt="{escape(CAMPAIGN_ART[key])}">
<div class="campaign-body"><h3>{escape(title)}</h3><p class="eyebrow">{escape(tagline)}</p>{description}
<div class="actions"><button class="button gold" type="button" data-copy="prompt-{key}">Copy campaign prompt</button></div>
<details class="copy-panel"><summary>Read or select the complete prompt</summary><pre id="prompt-{key}" tabindex="0">{escape(prompt)}</pre></details></div></article>""")
    starters = f"""<div class="section-heading"><p class="eyebrow">Starter campaigns</p><h2 id="campaigns-title">Starter Adventures</h2><p>{escape(front[1])}</p><p>{escape(front[2])}</p></div>
<div class="campaign-grid">{''.join(cards)}</div>
<div class="template-line"><div><h3>{escape(template_intro[0])}</h3><p>{escape(template_intro[1])}</p></div><button type="button" class="button glass" data-copy="custom-campaign">Copy campaign template</button></div>
<details class="copy-panel"><summary>Read or select the campaign template</summary><pre id="custom-campaign" tabindex="0">{escape(template)}</pre></details>"""
    examples = "".join(
        f'<article><h3>{escape(title)}</h3><pre id="example-{i}" tabindex="0">{escape(prompt)}</pre>'
        f'<button type="button" class="button glass" data-copy="example-{i}">Copy prompt</button></article>'
        for i, (title, prompt) in enumerate(adjustments)
    )
    adjustments_html = f"""<div class="section-heading"><p class="eyebrow">Campaign preferences</p><h2 id="customize-title">{escape(adjust_intro[0])}</h2><p>{escape(adjust_intro[1])}</p><p>{escape(adjust_intro[2])}</p></div>
<div class="preferences-grid">{examples}</div>"""
    return starters, adjustments_html

def render_image(source, target, size=None, max_width=960):
    with Image.open(source) as original:
        image = original.convert("RGB")
        if size:
            image = ImageOps.fit(image, size, Image.Resampling.LANCZOS, centering=(.56,.5))
        else:
            image.thumbnail((max_width, max_width), Image.Resampling.LANCZOS)
        image.save(target, quality=85, method=6)

def build(output, repo):
    output.mkdir(parents=True, exist_ok=True)
    downloads = output / "downloads"
    downloads.mkdir(exist_ok=True)
    assets = output / "assets"
    assets.mkdir(exist_ok=True)
    for filename, source in ITEMS.values():
        copyfile(ROOT / source, downloads / filename)
    for name in ("style.css", "portal.js", "assets/mark.svg"):
        copyfile(SITE / name, output / name)
    for key in ("start", "install", "customize"):
        render_image(ART / f"{key}.png", assets / f"{key}.webp", max_width=1600 if key == "start" else 960)
    render_image(ART / "handbook" / "player.png", assets / "player.webp")
    for key in CAMPAIGN_ART:
        render_image(ART / "handbook" / f"{key}.png", assets / f"{key}.webp")
    render_image(ART / "start.png", assets / "start-small.webp", size=(640,780))
    render_image(ART / "STYLE_MASTER.png", assets / "master.webp", max_width=1100)

    github = f"https://github.com/{repo}" if repo else ""
    release_base = f"{github}/releases/download/v{VERSION}/" if repo else ""
    starters, adjustments = section_copy()
    values = {key: f"downloads/{filename}" for key, (filename, _) in ITEMS.items()}
    values.update(
        version=VERSION, starters=starters, adjustments=adjustments, feedback_form=escape(FEEDBACK_FORM, quote=True),
        project_text=escape((ROOT / "engine/Project-Instructions.txt").read_text().strip()),
        style=(release_base or "downloads/") + quote(ART_PACK),
        kit=(release_base or "downloads/") + quote(KIT),
        handbook=(release_base or "downloads/") + quote(HANDBOOK),
        issues_link=(
            f'<p class="issue-link"><a href="{github}/issues/new/choose">Report a technical bug on GitHub ↗</a></p>'
            if github else '<p class="issue-link"><a href="downloads/Report-a-Gameplay-Issue.md" download>Download a technical issue template ↓</a></p>'
        ),
        repository_link=f'<a href="{github}">GitHub repository ↗</a>' if github else "",
    )
    for page in ("index",):
        template = (SITE / f"{page}.template.html").read_text()
        html = re.sub(r"\{\{([a-z_]+)\}\}", lambda m: values[m.group(1)], template)
        if "{{" in html:
            raise ValueError(f"Unresolved template marker in {page}")
        (output / f"{page}.html").write_text(html)
    (output / ".nojekyll").touch()

    subprocess.run([
        sys.executable, str(ROOT / "handbook" / "render.py"), "--output",
        str(downloads / HANDBOOK), "--version", VERSION, "--download-base", release_base,
    ], check=True)
    with ZipFile(downloads / ART_PACK, "w", ZIP_DEFLATED) as archive:
        for filename in ART_REFERENCES:
            archive.write(ART / filename, filename)
        archive.write(ART / "README.md", "Art-Reference-Guide.md")
        archive.write(ROOT / "LICENSE", "LICENSE")
    with ZipFile(downloads / KIT, "w", ZIP_DEFLATED) as archive:
        for name in [*(filename for filename, _ in ITEMS.values()), HANDBOOK, ART_PACK]:
            archive.write(downloads / name, name)
        archive.write(ROOT / "LICENSE", "LICENSE")

def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=ROOT / "dist")
    cli.add_argument("--repo", help="GitHub owner/repository. Omit for an offline review build.")
    args = cli.parse_args()
    if args.repo and not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo):
        cli.error("--repo must be owner/repository")
    if not re.fullmatch(r"\d+\.\d+\.\d+", VERSION):
        cli.error("VERSION must contain a stable numeric version")
    build(args.output.resolve(), args.repo)

if __name__ == "__main__":
    main()
