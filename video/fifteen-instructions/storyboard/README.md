# Fifteen Instructions: how the storyboard is made

Everything on screen is drawn by these scripts. The models, characters, tags and lettering are original.

| File | What it does |
|---|---|
| `script.py` | The whole script as data. Writes `../script.md` and `../recording.md` |
| `tex.py`, `screens.py`, `jet.py`, `panels1.py` | Paint the textures: faces, coat, buildings, Feynman diagrams, equations, lettering and the giant screens |
| `jet3d.py` | The Blender kit: cel shading, ink outlines, the host, the muon, Static, the city |
| `scenes.py` | One function for each frame, plus camera, sound and source notes for each panel |
| `go.py`, `ch3.sh`, `send.sh`, `all.sh` | Render the frames in Blender 5.1 on a Windows machine with an Nvidia card, reached over SSH as `chimera` |
| `hero.py`, `hero_tex.py` | The presenter: model, outfits, faces, and the materials for the muted city |
| `style2.py` | Swaps the presenter and the muted, sunlit city into every scene. Remove its import in `go.py` to get the first, neon look back |
| `hero.sh`, `hero_sheet.py` | Render the character sheets in `../characters/` |
| `layout.py` | Builds `../storyboard.pdf` with headless Chrome |
| `data/` | Board tracks, station map, pulse shapes and sensor results used in the pictures |

After changing a scene:

    python3 script.py; python3 tex.py; python3 hero_tex.py; python3 tex.py labels; bash send.sh
    bash all.sh 1,2,3 4,5,6        # cue numbers, one Blender for each group
    python3 layout.py

Needs `rsvg-convert`, ImageMagick, Google Chrome and the Avenir Next font (macOS).
