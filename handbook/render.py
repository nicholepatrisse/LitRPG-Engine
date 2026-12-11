from pathlib import Path
import argparse
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from PIL import Image, ImageOps
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from starter_content import read_starters
from campaign_packs import MASTER, archive_name, read_campaigns
from build import CAMPAIGN_SPLASHES, FEATURED_CAMPAIGN_KEY, STUDIO_ART
from custom_campaign import DOWNLOAD, read_custom_campaign

_, _, _, _, adjust_intro, adjustments = read_starters()
custom_steps, custom_prompts = read_custom_campaign()
campaigns = list(read_campaigns())
featured_campaign = next(campaign for campaign in campaigns if campaign.key == FEATURED_CAMPAIGN_KEY)

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--download-base", default="")
parser.add_argument("--version", required=True)
options = parser.parse_args()
out = options.output
plates = {
    **STUDIO_ART,
    **{campaign.key: campaign.folder / MASTER for campaign in campaigns},
    **CAMPAIGN_SPLASHES,
    'master': featured_campaign.folder / MASTER,
}
scratch = TemporaryDirectory(prefix="litrpg-handbook-")
work = Path(scratch.name)
W,H=540,750
left,right=37,503
width=right-left
paper='#f6f0e8'
ink='#231d35'
rust='#73415d'
gold='#ffc88c'
c=canvas.Canvas(str(out),pagesize=(W,H))
c.setTitle('LitRPG Engine — Player Handbook')
c.setAuthor('LitRPG Engine')
c.setSubject(f'Community Playtest v{options.version}')
def color(s): return HexColor(s)
def draw(text,x,y,font='Helvetica',size=10,fill=ink):
    c.setFillColor(color(fill));c.setFont(font,size);c.drawString(x,y,text)
def rule(y,stroke='#aa819b'):
    c.setStrokeColor(color(stroke));c.setLineWidth(.6);c.line(left,y,right,y)
def p(text,y,style='body',x=left,w=width):
    fonts={'body':('Helvetica',11,16,ink),'small':('Helvetica',9.9,14,ink),'intro':('Times-Roman',15,19,ink),'heading':('Times-Bold',16,19,rust),'prompt':('Helvetica',10,12.6,ink),'appendix':('Helvetica',9.6,13.1,ink)}
    f,s,l,fc=fonts[style]
    pg=Paragraph(text,ParagraphStyle(style,fontName=f,fontSize=s,leading=l,textColor=color(fc)))
    _,h=pg.wrap(w,900)
    assert y-h >= 47,(c.getPageNumber(),text,y-h)
    pg.drawOn(c,x,y-h)
    return y-h
def art(name,y,h,w=width,x=left):
    original = plates[name]
    target=work/f'{name}-{w}-{h}.jpg'
    with Image.open(original) as image:
        fitted = ImageOps.fit(image.convert('RGB'), (round(w*3), round(h*3)),
                              Image.Resampling.LANCZOS, centering=(.5, .26))
        fitted.save(target, quality=90, optimize=True)
    c.drawImage(str(target),x,y-h,width=w,height=h)
    return y-h
def href(filename):
    return escape(options.download_base + quote(filename))
def link(text,url):
    return f'<link href="{url}" color="#603e77"><u>{text}</u></link>'
def section(key,title,chapter):
    c.bookmarkPage(key)
    c.addOutlineEntry(title,key)
    c.setFillColor(color(paper));c.rect(0,0,W,H,stroke=0,fill=1)
    draw(f'LITRPG ENGINE  /  COMMUNITY PLAYTEST v{options.version}',left,718,'Helvetica-Bold',8,rust)
    rule(708)
    draw(chapter.upper(),left,683,'Helvetica-Bold',9,rust)
    draw(title,left,642,'Times-Bold',34)
    rule(39)
    draw('CONTENTS',left,23,'Helvetica-Bold',8,rust)
    c.linkRect('', 'contents', (left,19,left+60,34),relative=0,thickness=0)
    c.setFillColor(color(rust));c.setFont('Helvetica',9);c.drawRightString(right,23,str(c.getPageNumber()))
    return 620
def block(title,body,y,style='body'):
    y=p(title,y,'heading')-4
    return p(body,y,style)-11
def end(): c.showPage()

c.bookmarkPage('cover');c.addOutlineEntry('Cover','cover')
c.setFillColor(color('#1b182a'));c.rect(0,0,W,H,stroke=0,fill=1)
art('start',492,330,W,0)
draw(f'COMMUNITY PLAYTEST  /  v{options.version}',left,694,'Helvetica-Bold',10,gold)
draw('LitRPG Engine',left,611,'Times-Bold',61,'#fff3df')
draw('Player Handbook',left,548,'Times-Italic',43,gold)
draw('An illustrated sandbox RPG for ChatGPT Projects',left,116,'Times-Roman',17,'#fff3df')
draw('LitRPG Engine project / CC BY 4.0',left,99,'Helvetica',8,gold)
c.linkURL('https://creativecommons.org/licenses/by/4.0/',(left,97,left+143,108),relative=0,thickness=0)
c.setStrokeColor(color(gold));c.line(left,91,right,91)
draw('OPEN THE HANDBOOK  ›',left,61,'Helvetica-Bold',10,gold)
c.linkRect('','contents',(left,54,left+166,77),relative=0,thickness=0)
end()

sections = [
    ('install', 'Quick-start installation'),
    *((campaign.key, campaign.title) for campaign in campaigns),
    ('template', 'Create your own campaign'),
    ('play', 'Play the scene'),
    ('customize', 'Adjust Your Adventure'),
    ('art', 'Illustrating the adventure'),
    ('support', 'Save, restore, and recover'),
    ('appendix', 'Project Instructions appendix'),
]
y=section('contents','Welcome to the engine','Start here')
y=p('Create an original hero and explore a living world. In the LitRPG Engine, ChatGPT directs the campaign, adjudicates your actions, and portrays characters with plans of their own.',y,'intro')-12
y=p('Choose from the numbered options or tell the director exactly what you attempt. Classes and supernatural abilities emerge through play. Loot and achievements recognize discoveries, clever tactics, and memorable failures. Relationships, optional romance, and downtime can develop between expeditions.',y)-20
draw('CONTENTS',left,y-8,'Helvetica-Bold',10,rust);y-=24
for num,(key,title) in enumerate(sections, 3):
    if num > 4 + len(campaigns):
        num += 3
    c.setFillColor(color('#eee0e6'));c.rect(left,y-25,width,23,stroke=0,fill=1)
    draw(title,left+10,y-18,'Times-Bold',14)
    c.setFont('Helvetica-Bold',10);c.setFillColor(color(rust));c.drawRightString(right-10,y-17,str(num))
    c.linkRect('',key,(left,y-25,right,y-2),relative=0,thickness=0)
    y-=24
end()

y=section('install','Quick-start installation','Setup')
y=art('install',y,174,w=232,x=(W-232)/2)-12
y=block('1. Extract a campaign into its own folder','Download a campaign ZIP from this handbook and keep the extracted files together. For an original game, use the '+link('Engine Kit ZIP',href(f'LitRPG-Engine-v{options.version}-Complete-Kit.zip'))+' instead.',y)
y=block('2. Create a ChatGPT Project','Name the Project for the campaign. Paste the full text of '+link('Project-Instructions.txt',href('Project-Instructions.txt'))+' into <b>Project instructions</b> and save.',y)
y=block('3. Add the documents to Project Sources','Upload <b>02_PLAY_RULES.md</b>, <b>03_CAMPAIGN_STATE.md</b>, <b>04_CAMPAIGN_GUIDE.md</b>, and <b>00_ART_DIRECTION.md</b> individually. For an original game, start with the two shared engine files.',y)
y=block('4. Add the campaign art','Upload <b>01_MASTER_STYLE.png</b> and the relevant reference sheets. Start with <b>02_CHARACTER_STUDIES.png</b> for portraits. If the image tool needs a chat attachment, attach the same PNGs in chat. You can begin in text.',y)
y=block('5. Open a new Project chat','Send <b>Start this campaign</b>, or add <b>Quick Start</b> to get into play faster. For an original world, send <b>New game</b>. Keep checkpoints in the campaign folder.',y)
p(link('Open ChatGPT','https://chatgpt.com/')+' &nbsp; / &nbsp; '+link('ChatGPT Projects guide','https://learn.chatgpt.com/docs/projects'),y,'small')
end()

for campaign in campaigns:
    y=section(campaign.key,campaign.title,'Campaign library')
    height = width * 9 / 16 if campaign.key in CAMPAIGN_SPLASHES else 310
    y=art(campaign.key,y,height)-20
    y=p(escape(campaign.tagline),y,'heading')-10
    y=p(escape(campaign.genre)+'.',y,'intro')-8
    y=p(escape(campaign.setting)+'.',y,'body')-18
    y=p(link('Download '+escape(campaign.title)+' (ZIP)',href(archive_name(campaign))),y,'heading')-10
    p('Includes the engine, campaign guide, art direction, and reference images. Extract the ZIP into its own folder and follow INSTALL.md.',y)
    end()

y=section('template','Create your own campaign','Custom setup')
for title, body in custom_steps:
    y=p(escape(title),y,'heading')-5
    for step in body.splitlines():
        step = re.sub(r"`([^`]+)`|\*\*(.+?)\*\*", lambda m: m[1] or m[2], step)
        y=p(escape(step),y,'small')-5
    y-=7
p(link('Download all setup instructions and prompts',href(DOWNLOAD)),y,'small')
end()

title, premise = custom_prompts[0]
y=section('custom-premise',title,'Custom campaign prompts')
for paragraph in premise.split('\n\n'):
    y=p(escape(paragraph),y,'prompt')-4
end()

for key, title, prompts in (
    ('custom-docs', 'Write your campaign documents', custom_prompts[1:3]),
    ('custom-art', 'Generate your campaign art', custom_prompts[3:]),
):
    y=section(key,title,'Custom campaign prompts')
    for label, prompt in prompts:
        y=p(escape(label),y,'heading')-6
        for paragraph in prompt.split('\n\n'):
            y=p(escape(paragraph),y,'body')-8
        y-=16
    p(link('Download copyable Markdown prompts',href(DOWNLOAD)),y,'small')
    end()

y=section('play','Play the scene','Gameplay')
y=art('player',y,176)-12
y=block('Choose a number or act in your own words','Try “I wedge the gate open with my shield and tell the crew to take the side passage.” You can write dialogue, combine compatible actions, or give parallel orders.',y)
y=block('Make the character yours','Detailed Creator covers formative experiences, hobbies, aptitudes, style, and portrait approval. Quick Start opens immediately. Custom Concept grounds your description in the setting and lets you refine details before play.',y)
y=block('Read the danger and look for opportunities','Watch enemy intent, positions, resources, and time. Use terrain, retreat, negotiate, or try a novel tactic. Quests and independent events continue around you. Delegate routine work to a capable ally and return when a decision matters.',y)
y=block('Grow through play','Discover classes, powers, and upgrades through decisions and milestones. Equip useful gear, open earned loot boxes, and look for surprising uses for what you find. The campaign’s System may comment on accomplishments, warnings, and unlocks.',y)
p('Type <b>Character</b>, <b>Map</b>, <b>Inventory</b>, <b>Abilities</b>, <b>Party</b>, or <b>Journal</b> to inspect the campaign. Ask to linger for a conversation or move on when ready.',y,'small')
end()

y=section('customize',adjust_intro[0],'Preferences')
y=p(escape(' '.join(adjust_intro[1:])),y,'intro')-13
for title, prompt in adjustments:
    y=p(escape(title),y,'heading')-3
    y=p(escape(prompt),y,'prompt')-7
end()

y=section('art','Illustrating the adventure','Visual direction')
y=art('master',y,245)-8
y=p(escape(featured_campaign.title)+' master painting.',y,'small')-10
y=block('Use the campaign’s master painting','Follow <b>00_ART_DIRECTION.md</b> in your campaign folder. Use <b>01_MASTER_STYLE.png</b> for the painted treatment and select a matching reference sheet from the campaign’s index. For an original game, use the '+link('shared Art References ZIP',href(f'LitRPG-Engine-v{options.version}-Art-References.zip'))+'.',y)
y=block('Approve your hero’s portrait','Settle appearance and signature outfit in character creation. The creator needs the style master as a visual input to render a reference-matched draft. If it is inaccessible, attach the PNG in chat or continue in text. Approve a specific result and keep that portrait with its own campaign. Preview extra variants by request.',y)
y=block('Request the current scene','Type <b>Illustrate this scene</b> to generate art of the pending scene. If a reference is inaccessible, attach it directly or authorize written guidance. For a one-off look, try “Illustrate her in a silver evening gown.” The request takes precedence for that image, with the approved likeness and the campaign’s recorded clothes preserved.',y)
p(link('Download the art reference guide',href('Art-Reference-Guide.md'))+'.',y,'small')
end()

y=section('support','Save, restore, and recover','Continuity and feedback')
y=block('Save and restore a campaign','Type <b>Save campaign</b> and keep the full checkpoint. Attach it in a fresh Project chat and type <b>Load campaign [name], branch [branch], revision [revision]</b>. Confirm the pending decision, clock, resources, and roll before acting. Keep each campaign in its own Project and local folder.',y)
y=block('Recover a missing menu or incorrect result','Try “Show the same pending decision and numbered choices. Do not advance time.” For bookkeeping, try “Pause. Compare my resources and rewards to the last verified checkpoint and later receipts. Correct the discrepancy before resolving my action.” Restore a known-good checkpoint if several values are uncertain.',y)
y=block('Know the limits','Long chats can lose exact state. Buttons, images, and reference access vary by model and interface. Keep written identity details and actual portrait files. For updates, install the new kit in a separate Project and confirm the restored scene before committing.',y)
feedback_form = (root / "feedback/form-url.txt").read_text().strip()
y=block('Send playtest feedback','Submit the short '+link('Google feedback form',feedback_form)+'. For reproducible issues, use the '+link('gameplay issue template',href('Report-a-Gameplay-Issue.md'))+'. Favorite moments are just as welcome as bug reports.',y)
p(link(f'Community Playtest v{options.version} release notes',href('CHANGELOG.md'))+'.',y,'small')
end()
instructions=(root/'engine/Project-Instructions.txt').read_text().strip()
y=section('appendix','Project Instructions','Installation appendix')
y=p('Copy the full text across this appendix into your Project instructions. '+link('Download the standalone TXT',href('Project-Instructions.txt'))+' for convenient copying.',y,'small')-14
continuation = 0
for paragraph in instructions.split('\n'):
    if not paragraph:
        y-=7
        continue
    pg=Paragraph(escape(paragraph),ParagraphStyle('size',fontName='Helvetica',fontSize=9.6,leading=13.1))
    _,h=pg.wrap(width,900)
    if y-h < 49:
        end()
        continuation += 1
        y=section(f'appendix-{continuation}','Project Instructions','Installation appendix / continued')
    y=p(escape(paragraph),y,'appendix')-3
end()
c.save()

