# LitRPG Engine

An illustrated sandbox RPG that runs inside ChatGPT Projects. Create a character, explore an original world, and choose any plausible action. The game engine, handbook, and web portal are packaged here for the **v0.3.0 Community Playtest**.

## Install and play

Choose a campaign ZIP in the portal. Extract it into its own folder and follow its `INSTALL.md`. Each archive includes the engine, campaign guide, art direction, and matching visual references. Create a separate ChatGPT Project for each campaign, add its files to Project Sources, and send **Start this campaign** in a new chat. For your own setting, paste the Project instructions, upload the two base files, and send **New game**. The custom campaign setup includes prompts to write your own campaign guide and art direction and create matching reference art. [Custom campaign setup](campaigns/custom-campaign.md)

## Build a local review copy

Run these commands from this repository's root with Python 3.11 or newer.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python tools/build.py --output dist/v0.3.0
python tools/verify.py --output dist/v0.3.0 --campaign-source ../campaigns
python -m http.server 8765 --bind 127.0.0.1 --directory dist/v0.3.0
```

The optional `--campaign-source` check compares the release copies byte for byte with the authoring folders. Use it when the sibling `campaigns/` directory is available.

Open http://127.0.0.1:8765. The generated portal and player downloads are in `dist/v0.3.0/`. The local PDF's relative resource links address files alongside it. The GitHub build renders absolute links to that version's release assets for readers who download the PDF independently.

## Source layout

- `engine/` contains the three required installation texts.
- `campaigns/` contains the standalone campaign sources and the shared custom campaign template and adjustments.
- `art/` contains shared art references for original worlds and the studio illustrations used across the release.
- `handbook/` contains the PDF source. It reads the canonical campaign collection, instructions, and artwork.
- `website/` contains the static portal and feedback link.
- `tools/` builds and verifies both outputs. Only the build uses Python.
- `feedback/` contains downloadable feedback and technical issue templates.

## Release after approval

1. Review the release as packaged. The original project material is licensed under [CC BY 4.0](LICENSE). See [credits and scope](RIGHTS.md).
2. Push this clean repository to the approved GitHub owner and repository, then configure Pages to use **GitHub Actions** and enable Issues. Keep the repository and release unpublished until authorized.
3. Create and push a fresh tag matching `VERSION`, such as `v0.1.0`. Run **Prepare release draft** for that tag. Review the draft's PDFs, ZIP, and companion files before publishing the release in GitHub.
4. Once the release is public, run **Deploy GitHub Pages** for the same tag. The site links to immutable-by-practice versioned release URLs. Check the deployed site and downloads while signed out.

The preparation workflow refuses a tag with an existing release and does not overwrite uploaded assets. For an update, bump `VERSION`, update the changelog, and use a fresh tag. Keep earlier GitHub Releases and their artifacts available. A later release leaves existing campaign state in the player's ChatGPT checkpoint. [GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [GitHub Releases guide](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)

Use GitHub Issues for reproducible technical problems with excerpts stripped of personal details. The website links to a Google Form for playtest feedback.
