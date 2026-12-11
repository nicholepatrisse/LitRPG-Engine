"""Check canonical text, internal links, release permissions boundaries and package contents."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from pypdf import PdfReader

from build import ART_PACK, ART_REFERENCES, FEEDBACK_FORM, HANDBOOK, ITEMS, KIT, ROOT, VERSION
from starter_content import read_starters
from custom_campaign import read_custom_campaign
from campaign_packs import DIRECTION, ENGINE, GUIDE, MASTER, archive_name, install_readme, read_campaigns, source_files
import re
from filecmp import cmp

class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.blocks = {}
        self.buttons = []
        self.active = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids
            self.ids.add(attrs["id"])
        for attr in ("href", "src", "srcset"):
            if attr in attrs:
                self.links.append(attrs[attr])
        if tag == "pre" and "id" in attrs:
            self.active = attrs["id"]
            self.blocks[self.active] = ""
        if "data-copy" in attrs:
            self.buttons.append(attrs["data-copy"])

    def handle_data(self, text):
        if self.active:
            self.blocks[self.active] += text

    def handle_endtag(self, tag):
        if tag == "pre":
            self.active = None

def folded(text):
    return " ".join(text.split())

def verify_campaign_sources(campaigns, source_root):
    if not source_root.is_dir():
        raise ValueError(f"Campaign source directory missing: {source_root}")
    complete_folders = {
        guide.parent.name for guide in source_root.glob(f"*/{GUIDE}")
        if (guide.parent / DIRECTION).is_file()
    }
    packaged_folders = {campaign.title for campaign in campaigns}
    assert complete_folders == packaged_folders, (
        f"Campaigns missing from the release: {sorted(complete_folders - packaged_folders)}. "
        f"Campaigns missing from the source: {sorted(packaged_folders - complete_folders)}."
    )
    for campaign in campaigns:
        source_folder = source_root / campaign.title
        packaged = {path.name: path for path in source_files(campaign.folder)}
        authored = {path.name: path for path in source_files(source_folder)}
        assert packaged.keys() == authored.keys(), f"Campaign files differ: {campaign.title}"
        for name, source in authored.items():
            assert cmp(source, packaged[name], shallow=False), f"Release copy differs from {source}"

def verify(output, repo, campaign_source=None):
    downloads = output / "downloads"
    campaigns = list(read_campaigns())
    assert campaigns, "No release campaigns"
    assert len({campaign.key for campaign in campaigns}) == len(campaigns)
    if campaign_source is not None:
        verify_campaign_sources(campaigns, campaign_source)
        print("Verified release campaign sources against the authoring folders.")
    campaign_downloads = {archive_name(campaign) for campaign in campaigns}
    local_assets = {KIT, HANDBOOK, ART_PACK, *campaign_downloads, *(name for name, _ in ITEMS.values())}
    base = f"https://github.com/{repo}/releases/download/v{VERSION}/" if repo else ""
    docs = {name: Document(output / name) for name in ("index.html",)}
    assert FEEDBACK_FORM in docs["index.html"].links
    for name, doc in docs.items():
        for url in doc.links:
            ref = urlsplit(url)
            assert ref.hostname != "drive.google.com", url
            if ref.netloc:
                if base and url.startswith(base):
                    assert unquote(url.removeprefix(base)) in local_assets, url
                continue
            target = unquote(ref.path) or name
            assert (output / target).is_file(), url
            if ref.fragment:
                assert ref.fragment in docs[target].ids, url

    _, _, _, _, _, adjust = read_starters()
    setup, prompts = read_custom_campaign()
    instructions = (ROOT / "engine/Project-Instructions.txt").read_text().strip()
    expected = {f"example-{i}": prompt for i, (_, prompt) in enumerate(adjust)}
    expected.update({f"custom-prompt-{i}": prompt for i, (_, prompt) in enumerate(prompts)})
    expected["project-instructions"] = instructions
    assert docs["index.html"].blocks == expected
    assert sorted(docs["index.html"].buttons) == sorted(expected)

    pdf = PdfReader(downloads / HANDBOOK)
    assert len(pdf.pages) >= 3 + len(campaigns) + 6
    install_text = folded(pdf.pages[2].extract_text())
    for phrase in ("04_CAMPAIGN_GUIDE.md", "00_ART_DIRECTION.md", MASTER, "Start this campaign"):
        assert phrase in install_text, phrase
    for index, campaign in enumerate(campaigns, 3):
        page = pdf.pages[index]
        opening = folded(page.extract_text())
        assert len(page.images) == 1
        assert all(folded(s) in opening for s in (campaign.title, campaign.tagline, campaign.genre, campaign.setting))
        url = (base or "downloads/") + archive_name(campaign)
        assert url in docs["index.html"].links
        assert any(str(ref.get_object().get("/A", {}).get("/URI")) == base + archive_name(campaign)
                   for ref in page["/Annots"]), campaign.title
    after_campaigns = 3 + len(campaigns)
    custom_pages = folded(" ".join(page.extract_text() for page in pdf.pages[after_campaigns:after_campaigns + 4]))
    for title, _ in setup:
        assert folded(title) in custom_pages, title
    for title, prompt in prompts:
        assert folded(title) in custom_pages, title
        assert folded(prompt) in custom_pages, title
    for title, prompt in adjust:
        assert folded(prompt) in folded(pdf.pages[after_campaigns + 5].extract_text()), title
    appendix = folded(" ".join(page.extract_text() for page in pdf.pages[after_campaigns + 8:]))
    for paragraph in instructions.splitlines():
        if paragraph:
            assert folded(paragraph) in appendix
    for page in pdf.pages:
        for annotation in page.get("/Annots", []):
            link = annotation.get_object()
            if "/Dest" in link:
                assert 0 <= pdf.get_page_number(link["/Dest"][0].get_object()) < len(pdf.pages)
            elif "/A" in link:
                url = str(link["/A"]["/URI"])
                if url in {"https://chatgpt.com/", "https://learn.chatgpt.com/docs/projects", "https://creativecommons.org/licenses/by/4.0/", FEEDBACK_FORM}:
                    continue
                assert not base or url.startswith(base), url
                assert unquote(url.removeprefix(base)) in local_assets, url

    with ZipFile(downloads / ART_PACK) as art:
        assert art.testzip() is None
        assert set(art.namelist()) == {*ART_REFERENCES, "Art-Reference-Guide.md", "LICENSE"}
        for filename in ART_REFERENCES:
            assert art.read(filename) == (ROOT / "art" / filename).read_bytes(), filename
        assert art.read("Art-Reference-Guide.md") == (ROOT / "art/README.md").read_bytes()
        assert art.read("LICENSE") == (ROOT / "LICENSE").read_bytes()

    for campaign in campaigns:
        files = source_files(campaign.folder)
        names = {path.name for path in files}
        refs = set(re.findall(r"\]\(([^/)]+\.png)\)", (campaign.folder / DIRECTION).read_text()))
        assert len(refs) >= 6 and MASTER in refs and refs <= names
        with ZipFile(downloads / archive_name(campaign)) as archive:
            assert archive.testzip() is None
            files += [*(ROOT / "engine" / name for name in ENGINE), ROOT / "LICENSE"]
            prefix = f"{campaign.title}/"
            assert set(archive.namelist()) == {prefix + path.name for path in files} | {prefix + "INSTALL.md"}
            assert archive.read(prefix + "INSTALL.md").decode() == install_readme(campaign)
            for path in files:
                assert archive.read(prefix + path.name) == path.read_bytes(), path

    with ZipFile(downloads / KIT) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == (local_assets - campaign_downloads - {KIT}) | {"LICENSE"}
        for name in archive.namelist():
            source = ROOT / name if name == "LICENSE" else downloads / name
            assert archive.read(name) == source.read_bytes(), name
    for name, path in ITEMS.values():
        assert (downloads / name).read_bytes() == (ROOT / path).read_bytes(), name
    assert set(p.name for p in downloads.iterdir()) == local_assets
    print("Verified exact website copy blocks, selectable handbook text and links, and the release ZIP allowlist.")

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--repo")
    parser.add_argument("--campaign-source", type=Path, help="Compare release copies to the campaign authoring directory.")
    args = parser.parse_args()
    verify(args.output, args.repo, args.campaign_source)
