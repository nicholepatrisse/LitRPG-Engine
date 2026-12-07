"""Shared source for the authored starter prompts in the PDF and portal."""
from pathlib import Path

ART = ("foreclosed", "grand", "drowned", "wild", "midnight")
SOURCE = Path(__file__).resolve().parents[1] / "campaigns" / "starter-adventures.txt"

def read_starters():
    front, *worlds, template, adjustments = [
        block.strip().split("\n\n")
        for block in SOURCE.read_text().split("\n⸻\n")
    ]
    assert len(worlds) == len(ART)
    campaigns = []
    for key, block in zip(ART, worlds):
        title, tagline, *body = block
        divider = body.index("Campaign prompt")
        campaigns.append((key, title.split(" — ", 1)[1], tagline,
                          body[:divider], "\n\n".join(body[divider + 1:])))
    assert len(adjustments[3:]) == 18
    return front, campaigns, template[:2], "\n\n".join(template[2:]), adjustments[:3], list(zip(adjustments[3::2], adjustments[4::2]))
