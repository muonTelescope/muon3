# Builder's video

`muon3_station_guide.mp4` is a two-minute narrated tour of the station for builders and engineers, with captions burned in and in
`muon3_station_guide.srt`. Everything shown is a render or a simulation. No station has been built yet.

- `script.txt`: the narration, one paragraph per scene. The voice is "Max" from ElevenLabs (model eleven_v4), with one outdated price cut out.
- `shots.py`: renders the animated shots in Blender, from the same models as the README images. Needs a GPU, about 45 minutes on an RTX 3070.
- `make_video.py`: cuts the shots to the narration and adds titles and captions. Needs Python with Pillow, and ffmpeg.

```bash
blender -b --factory-startup --python shots.py -- CASE_DIR BOARD_GLB SHOTS_DIR 1 20 none DATA_DIR hero,assemble,photons,muons,board,bias,open,phone
python3 make_video.py SHOTS_DIR narration.mp3 narration_words.json muon3_station_guide.mp4
```

`narration_words.json` holds the time of every spoken word, from the free recogniser faster-whisper.
