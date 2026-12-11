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
from custom_campaign import DOWNLOAD, SOURCE, read_custom_campaign
from campaign_packs import ENGINE, MASTER, archive_name, install_readme, read_campaigns, source_files

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
FEEDBACK_FORM = (ROOT / "feedback/form-url.txt").read_text().strip()
SITE = ROOT / "website"
ART = ROOT / "art"
ITEMS = {
    "custom_setup": (DOWNLOAD, SOURCE.relative_to(ROOT)),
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
STUDIO = ART / "studio"
STUDIO_ART = {
    "start": STUDIO / "portal-crossroads.png",
    "player": STUDIO / "improvised-gate.png",
    "install": ROOT / "campaigns/packs/The Grand Circuit/01_MASTER_STYLE.png",
    "customize": ROOT / "campaigns/packs/The Midnight Exchange/01_MASTER_STYLE.png",
}

FEATURED_CAMPAIGN_KEY = "the-wonderwood-expedition"
CAMPAIGN_SPLASHES = {
    key: STUDIO / "campaign-splashes" / f"{key}.png"
    for key in ("the-last-broadcast", "the-midnight-exchange", "the-midnight-mile")
}

def inline_html(text):
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(text))
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

def section_copy(download_base):
    _, _, _, _, adjust_intro, adjustments = read_starters()
    cards = []
    for campaign in read_campaigns():
        url = download_base + quote(archive_name(campaign))
        cards.append(f"""<article class="campaign-card">
<img src="assets/{campaign.key}.webp" width="900" height="506" loading="lazy" alt="">
<div class="campaign-body"><h3>{escape(campaign.title)}</h3><p class="campaign-tagline">{escape(campaign.tagline)}</p>
<p>{escape(campaign.genre)}.</p><p class="campaign-setting">{escape(campaign.setting)}.</p>
<div class="actions"><a class="button gold" href="{url}" download aria-label="Download {escape(campaign.title)} (ZIP)">Download campaign ZIP <span aria-hidden="true">↓</span></a></div></div></article>""")
    starters = f"""<div class="section-heading"><h2 id="campaigns-title">Campaign library</h2><p>Every ZIP includes the engine, campaign guide, art direction, and matching reference images. Extract it into its own folder to start.</p></div>
<div class="campaign-grid">{''.join(cards)}</div>
<p class="aside-note"><a class="text-link" href="#custom-campaign-setup">Create your own campaign ↗</a></p>"""
    setup, prompts = read_custom_campaign()
    steps = "".join(
        f"<article><h3>{escape(title)}</h3><ol>"
        + "".join(f"<li>{inline_html(step)}</li>" for step in re.split(r"(?:^|\n)\d+\. ", body)[1:])
        + "</ol></article>" for title, body in setup
    )
    prompt_blocks = "".join(
        f'<details class="copy-panel"><summary>{escape(title)}</summary>'
        f'<pre id="custom-prompt-{i}" tabindex="0">{escape(prompt)}</pre>'
        f'<button type="button" class="button dark" data-copy="custom-prompt-{i}">Copy {escape(title.lower())}</button></details>'
        for i, (title, prompt) in enumerate(prompts)
    )
    custom_html = f"""<div class="section-heading"><h2 id="custom-campaign-title">Create your own campaign</h2>
<p><a class="text-link" href="downloads/{DOWNLOAD}" download>Download setup and prompts (Markdown) ↓</a></p></div>
<div class="custom-setup-grid">{steps}</div>
{prompt_blocks}"""
    examples = "".join(
        f'<article><h3>{escape(title)}</h3><pre id="example-{i}" tabindex="0">{escape(prompt)}</pre>'
        f'<button type="button" class="button glass" data-copy="example-{i}">Copy prompt</button></article>'
        for i, (title, prompt) in enumerate(adjustments)
    )
    adjustments_html = f"""<div class="section-heading"><p class="eyebrow">Campaign preferences</p><h2 id="customize-title">{escape(adjust_intro[0])}</h2><p>{escape(adjust_intro[1])}</p><p>{escape(adjust_intro[2])}</p></div>
<div class="preferences-grid">{examples}</div>"""
    return starters, custom_html, adjustments_html

def render_image(source, target, size=None, max_width=960):
    with Image.open(source) as original:
        image = original.convert("RGB")
        if size:
            image = ImageOps.fit(image, size, Image.Resampling.LANCZOS, centering=(.62,.34))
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
    for key, source in STUDIO_ART.items():
        render_image(source, assets / f"{key}.webp", max_width=1600 if key == "start" else 960)
    campaigns = list(read_campaigns())
    for campaign in campaigns:
        splash = CAMPAIGN_SPLASHES.get(campaign.key, campaign.folder / MASTER)
        render_image(splash, assets / f"{campaign.key}.webp", size=(900, 506))
    render_image(STUDIO_ART["start"], assets / "start-small.webp", size=(640, 780))
    featured = next(campaign for campaign in campaigns if campaign.key == FEATURED_CAMPAIGN_KEY)
    render_image(featured.folder / MASTER, assets / "featured-style.webp", max_width=1100)

    github = f"https://github.com/{repo}" if repo else ""
    release_base = f"{github}/releases/download/v{VERSION}/" if repo else ""
    starters, custom_campaign, adjustments = section_copy(release_base or "downloads/")
    values = {key: f"downloads/{filename}" for key, (filename, _) in ITEMS.items()}
    values.update(
        version=VERSION, campaign_count=str(len(campaigns)), starters=starters, custom_campaign=custom_campaign, adjustments=adjustments, feedback_form=escape(FEEDBACK_FORM, quote=True),
        project_text=escape((ROOT / "engine/Project-Instructions.txt").read_text().strip()),
        style=(release_base or "downloads/") + quote(ART_PACK),
        featured_campaign=(release_base or "downloads/") + quote(archive_name(featured)),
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
    for campaign in read_campaigns():
        with ZipFile(downloads / archive_name(campaign), "w", ZIP_DEFLATED) as archive:
            folder = campaign.title
            archive.writestr(f"{folder}/INSTALL.md", install_readme(campaign))
            for source in [*source_files(campaign.folder), *(ROOT / "engine" / name for name in ENGINE), ROOT / "LICENSE"]:
                archive.write(source, f"{folder}/{source.name}")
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
