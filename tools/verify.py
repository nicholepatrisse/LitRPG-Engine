"""Check canonical text, internal links, release permissions boundaries and package contents."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from pypdf import PdfReader

from build import ART_PACK, ART_REFERENCES, FEEDBACK_FORM, HANDBOOK, ITEMS, KIT, ROOT, VERSION
from starter_content import read_starters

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

def verify(output, repo):
    downloads = output / "downloads"
    local_assets = {KIT, HANDBOOK, ART_PACK, *(name for name, _ in ITEMS.values())}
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

    _, campaigns, _, template, _, adjust = read_starters()
    instructions = (ROOT / "engine/Project-Instructions.txt").read_text().strip()
    expected = {f"prompt-{key}": prompt for key, _, _, _, prompt in campaigns}
    expected.update({f"example-{i}": prompt for i, (_, prompt) in enumerate(adjust)})
    expected.update({"custom-campaign": template, "project-instructions": instructions})
    assert docs["index.html"].blocks == expected
    assert sorted(docs["index.html"].buttons) == sorted(expected)

    pdf = PdfReader(downloads / HANDBOOK)
    assert len(pdf.pages) == 20
    for index, (_, title, tagline, intro, prompt) in enumerate(campaigns):
        opening, copy = pdf.pages[3 + 2*index:5 + 2*index]
        assert len(opening.images) == 1
        assert all(folded(s) in folded(opening.extract_text()) for s in (title, tagline, *intro))
        assert folded(prompt) in folded(copy.extract_text()), title
    assert folded(template) in folded(pdf.pages[13].extract_text())
    for title, prompt in adjust:
        assert folded(prompt) in folded(pdf.pages[15].extract_text()), title
    appendix = folded(" ".join(page.extract_text() for page in pdf.pages[18:]))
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

    with ZipFile(downloads / KIT) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == (local_assets - {KIT}) | {"LICENSE"}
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
    args = parser.parse_args()
    verify(args.output, args.repo)
