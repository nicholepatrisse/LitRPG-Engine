"""Campaign metadata and the files shared by the portal, handbook, and downloads."""
from pathlib import Path
from collections import namedtuple
import re

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
GUIDE = "04_CAMPAIGN_GUIDE.md"
DIRECTION = "00_ART_DIRECTION.md"
MASTER = "01_MASTER_STYLE.png"
CANON = "05_WORLD_CANON.md"
SETTING_BLURBS = {"The Midnight Mile": "Contemporary America and its hidden supernatural roadside world"}
ENGINE = ("Project-Instructions.txt", "02_PLAY_RULES.md", "03_CAMPAIGN_STATE.md")
Campaign = namedtuple("Campaign", "key title tagline setting genre folder")

def read_campaigns():
    for folder in sorted((ROOT / "campaigns/packs").iterdir()):
        if not folder.is_dir():
            continue
        guide = (folder / GUIDE).read_text()
        title, tagline, *_ = (line for line in guide.splitlines() if line.strip())
        assert tagline.startswith("*") and tagline.endswith("*"), folder
        title = title.removeprefix("# ")
        assert title == folder.name
        key = re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")
        setting_line = re.search(r"^\*\*Setting:\*\* (.+)$", guide, re.M)
        setting = setting_line[1].strip() if setting_line else SETTING_BLURBS[title]
        genre = re.search(r"^\*\*Genre:\*\* (.+)$", guide, re.M)[1].strip()
        yield Campaign(key, title, tagline.strip("*"), setting, genre, folder)

def archive_name(campaign):
    return f"{campaign.key}-v{VERSION}.zip"

def source_files(folder):
    documents = [folder / GUIDE, folder / DIRECTION]
    canon = folder / CANON
    if canon.is_file():
        documents.append(canon)
    return [*documents, *sorted(folder.glob("*.png"))]

def install_readme(campaign):
    return f"""# Install {campaign.title}

This folder contains the LitRPG Engine v{VERSION}, the campaign guide, art direction,
and visual references. Keep this folder for this campaign and save its checkpoints here.

1. Create a new ChatGPT Project named {campaign.title}.
2. Paste the full contents of `Project-Instructions.txt` into Project instructions.
3. Upload `02_PLAY_RULES.md`, `03_CAMPAIGN_STATE.md`, `{GUIDE}`, and
   `{DIRECTION}` individually to Project Sources.
4. Before illustration, add `{MASTER}` and the relevant PNGs from the
   [reference index]({DIRECTION}#reference-index). Start with `02_CHARACTER_STUDIES.png`
   for portraits. If the image tool cannot use a Project copy, attach the needed
   images in chat. You can begin in text.
5. Open a new chat inside the Project and send **Start this campaign**.
   Add **Quick Start** to skip the detailed character creator.

For another campaign, extract its ZIP beside this folder and create a separate Project.
For a saved game, attach its complete checkpoint and request the saved campaign,
branch, and revision.

Original LitRPG Engine material is licensed under CC BY 4.0. See `LICENSE`.
"""
