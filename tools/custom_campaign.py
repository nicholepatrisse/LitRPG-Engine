"""Load the custom campaign instructions and copyable prompts from the player download."""
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "campaigns/custom-campaign.md"
DOWNLOAD = "Custom-Campaign-Setup.md"

def read_custom_campaign():
    sections = re.split(r"^## (.+)$", SOURCE.read_text(), flags=re.M)[1:]
    entries = dict(zip(sections[::2], (body.strip() for body in sections[1::2])))
    setup = []
    prompts = []
    for title, body in entries.items():
        if body.startswith("```text\n"):
            prompts.append((title, body.removeprefix("```text\n").removesuffix("\n```")))
        else:
            setup.append((title, body))
    return setup, prompts
