# One Real Thing: how the storyboard is made

Everything on screen is drawn by these scripts. The models, characters, tags and lettering are original.

| File | What it does |
|---|---|
| `../script.py` | The whole script as data. Writes `../script.md` and `../recording.md` |
| `tx.py` | Paints this film's textures: signs, stamps, theater sky, charts |
| `props.py` | Cat, kitchen, theater, balloon, instruments, rubber stamps, warehouse |
| `scenes.py` | One function for each frame, plus camera, sound and notes for each shot |
| `kit.py`, `jet3d.py`, `hero.py`, `jet.py`, `style2.py` | Copied from [Fifteen Instructions](../../fifteen-instructions/storyboard/README.md): shading, outlines, the host, the city. Its painted textures and `data/` files are needed in `tex/` and `data/` too |
| `send.sh`, `all.sh`, `go.py` | Render the frames in Blender 5.1 on a Windows machine with an Nvidia card, reached over SSH as `chimera` |
| `layout.py` | Adds the corner stamp and the counter, then prints `../storyboard.pdf` with headless Chrome |

After changing a scene:

    python3 tx.py labels; bash send.sh      # only if lettering or textures changed
    bash all.sh 1,2,3 4,5,6                 # shot numbers, one Blender for each group
    python3 layout.py

Needs `rsvg-convert`, ImageMagick, Google Chrome and the Avenir Next font (macOS).
