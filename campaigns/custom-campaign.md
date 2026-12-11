# Create your own campaign

## Start with the two base files

1. Create a local folder and a ChatGPT Project named for your campaign.
2. Paste the contents of `Project-Instructions.txt` into Project instructions. Upload `02_PLAY_RULES.md` and `03_CAMPAIGN_STATE.md` as the two required Project Sources.
3. In a new Project chat, send **New game** for original pitches or paste the premise prompt below. Add **Quick Start** to begin with a compact character setup.

## Install your own campaign guide and artwork

1. Use the guide prompt to turn your premise into `04_CAMPAIGN_GUIDE.md`. Review its opening and setting before saving it in your campaign folder.
2. Use the art direction prompt to create `00_ART_DIRECTION.md`. Use the next two prompts to make the master image and any reference sheets you need. If you prefer text-only play, you can begin with the guide alone.
3. In Project Sources, add your guide, art direction, and any finished PNGs individually alongside the two base files. If an image is inaccessible to the image tool, attach it in the play chat. Update the art direction’s reference index as you add images.
4. In a new Project chat, send **Start this campaign**. Keep approved references and exported checkpoints in the local campaign folder.

## Premise prompt

```text
Initialize a new independent campaign using the LitRPG Engine.

Campaign title: [Name or let the engine decide]

Premise: [Describe the world and what makes it extraordinary.]

Protagonist origins: [Contemporary Earth, native inhabitant, transported outsider, or another origin.]

Adventure focus: [Combat, exploration, treasure hunting, politics, mystery, romance, commerce, creature bonds, survival, or any combination.]

Tone: [Heroic, darkly humorous, romantic, theatrical, cozy, dangerous, mysterious, or another tone.]

System personality: [Describe its voice, humor, motives and attitude toward participants.]

Difficulty: [Preferred challenge, lasting consequences and mortality.]

Relationships: [Preferred emphasis on companions, friendship, rivalry and optional romance.]

Progression: [Preferred abundance of loot, achievements, abilities and advancement.]

Art direction: [Use the default painterly fantasy aesthetic or describe an alternative.]

Opening direction: [Suggest a starting situation or let the engine surprise you.]

Generate the world dynamically. Preserve player agency, independent NPCs, consistent mechanics and meaningful consequences.

Do not predetermine the protagonist’s class, relationships, destiny or eventual storyline.

Use the standard character creation process.

Begin with character creation.
```

## Campaign guide prompt

```text
Write a complete Markdown document named 04_CAMPAIGN_GUIDE.md for an original LitRPG Engine campaign.

My premise, setting and tone: [describe your world, what the hero can do, and any boundaries or must-haves]. Ask about choices that would substantially change the premise. Use reasonable defaults for the rest.

Include the title, tagline, genre, setting, whether characters can see the game System, and an opening situation with a meaningful first decision. Describe everyday life, key locations, factions with independent goals, protagonist hooks, and opportunities for exploration, progression and relationships. Give the director room to adapt the opening to the player’s character.

Separate shared world canon from events and characters that belong to one playthrough. Leave the protagonist’s actions and commitments to the player. Use 02_PLAY_RULES.md and 03_CAMPAIGN_STATE.md for all mechanics and persistence. Refer to 00_ART_DIRECTION.md if it exists. Return the guide ready to save.
```

## Art direction prompt

```text
Using my attached 04_CAMPAIGN_GUIDE.md, write 00_ART_DIRECTION.md. My visual preferences or references: [describe or attach them]. Default to the studio’s Western painterly visual novel style with broad opaque gouache shapes, matte surfaces, expressive semi-realistic adults, controlled edges and atmospheric depth.

Define the campaign’s visual identity, palette and lighting, character and wardrobe treatment, locations and materials, and continuity rules. Write a short mandatory style-lock paragraph to include verbatim in every image prompt. Define the subject and framing for 01_MASTER_STYLE.png, 02_CHARACTER_STUDIES.png, 03_WORLD_AND_DAILY_LIFE.png, 04_SIGNATURE_SCENES.png, 05_ADVENTURE_AND_DANGER.png and 06_QUIET_MOMENTS.png. Mark references as planned until I approve them. Explain how to attach the master for rendering, a relevant sheet for subject guidance, and an approved character portrait for likeness. Return Markdown ready to save.
```

## Master painting prompt

```text
Create the primary campaign style reference from the attached 04_CAMPAIGN_GUIDE.md and 00_ART_DIRECTION.md. Use the brief for 01_MASTER_STYLE.png and apply the mandatory style-lock paragraph verbatim. Paint one wide scene with a distinctive place, expressive adults in setting-specific clothing, and a clear interaction. Show the campaign’s palette, light, brushwork, materials and depth. Leave out lettering, borders, panels and UI. Save the approved image as 01_MASTER_STYLE.png.
```

## Reference sheet prompt

```text
Make one reference sheet at a time. Target filename: [02_CHARACTER_STUDIES.png, 03_WORLD_AND_DAILY_LIFE.png, 04_SIGNATURE_SCENES.png, 05_ADVENTURE_AND_DANGER.png or 06_QUIET_MOMENTS.png].

Use the attached 01_MASTER_STYLE.png as an actual visual input for brushwork, color and lighting. Follow the target brief and mandatory style lock in the attached 00_ART_DIRECTION.md. For character studies, show distinct adult faces, silhouettes, expressions and setting-specific outfits. For an environment or scene sheet, show four distinct examples of the target subject in a readable 2×2 grid. Leave out text and UI. Save the approved result under the target filename and repeat for any other sheets needed.
```
