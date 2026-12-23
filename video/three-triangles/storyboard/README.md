# Storyboard generator

Draws every panel and prints `../storyboard.pdf`. Needs `rsvg-convert`, ImageMagick and Google Chrome.

```bash
python3 char.py && python3 build.py panels1,panels2 && python3 layout.py
```

| File | What it does |
|---|---|
| `pc.py` | The paper-cutout characters, vehicles, scenery, globe and math helpers |
| `panels1.py`, `panels2.py` | Panels 1 to 50 and 51 to 117: pictures, movement, sound and source |
| `render_story.py` | Blender scenes behind the 3D frames in `r3d/`, run on Chimera |
| `layout.py` | Puts pictures, dialogue and timing on the pages |
| `data/lines.json` | The script as numbered lines. Regenerate it if `../script.md` changes |
| `data/Muon000_Muon002.csv` | Hourly station counts, 2022, [Zenodo 8193451](https://zenodo.org/records/8193451), CC BY 4.0 |
| `ph/` | Lab photographs. Ignored by git: they need permission before being published |

To redraw only some panels: `python3 build.py panels2 62,102`.
