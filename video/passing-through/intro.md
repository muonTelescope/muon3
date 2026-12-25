# Just Passin' Through

A country music video in which the lonesome drifter is a muon.

**2:30** · {SHOTS} shots · sung · fully animated in 3D

**The song:** [song.mp3](song.mp3) · **Lyrics with timings:** [lyrics.srt](lyrics.srt)

## The idea

Every country song has a drifter who can't stay. This one really can't. It was born nine miles up, it has two millionths of a second to live, and it goes straight through everything that it loves.

**While it sings, the world stands still.** That isn't a trick. A muon falls from the top of the sky to the ground in about 50 microseconds, and in that time a raindrop moves less than half a millimeter. So the whole film happens in one frozen instant: rain hanging in the air, a pancake over its pan, a dog above a river. Only the Drifter moves. On the last "stay", time starts again.

It also makes the film much easier to animate. The town and its people are statues, so nearly all the movement is one character.

## Running jokes

- **The cat.** It is in every place in town, which is impossible, and it is always looking straight at the Drifter. Nobody else ever is.
- **Two clocks.** A small clock in the corner counts the world's microseconds. The Drifter's own pocket watch runs about 38 times slower. The gap between them is why it reaches the ground at all.
- **The hat.** It goes through things a moment after the Drifter does.
- **Manners.** It lifts its hat to everybody. Nobody sees, until the end, when somebody lifts his hat back.

## Look

The same 3D style as [One Real Thing](../one-real-thing/script.md): low-poly models, thick ink outlines, hard two-tone shading. The city becomes a small Georgia town at sunset, in gold light with long purple shadows. The Drifter is the only thing that glows, so it is always the brightest thing in the picture.

Keep it original. It's a tribute to country music in general, so don't copy a known singer's face, clothes or stage.

## Cast

- **The Drifter:** a muon. A skater made of yellow light, with a cowboy hat, bolo tie, guitar and pocket watch. Charming, polite, already leaving.
- **Sawaiz:** the fella out of Georgia. Splash coat, gold glasses, a cowboy hat for the occasion. Asleep for almost all of it.
- **The cat:** knows.
- **Static:** a heap of television snow, in a bad Drifter costume with the zipper showing. The fake that three tiles catch out.
- **The Stranger:** a proton in a black duster. In the film for five seconds.
- **The Spark and the two Ghosts:** what a muon leaves behind.
- **The others:** hundreds more muons in hats, who sing the harmony.

## Shots

Every shot starts on a word in the recording. The times are when that word is sung.

<!-- SHOTS -->
## What has to be built

| Already modeled for the earlier films | New for this one |
|---|---|
| Sawaiz, the yellow muon, Static and its zipped costume, the cat, the kitchen, rooftops, the tile stack, the circuit board, the phone, the pickup, the Earth, stars | cowboy hats, bolo tie, guitar, pocket watch; the Stranger, the Spark, the Ghosts; saloon doors, main street and its frozen people, bar, vault, doorstep, graveyard, layers of rock |

The Drifter needs a rig: a mouth for singing, two arms and the hat. Everybody else can be posed once.

## What's true

| In the film | Why | Kind |
|---|---|---|
| Born nine miles up | About 15 km, or 9.3 miles, is typical | textbook |
| Two millionths of a second | A muon's average life at rest is 2.2 µs | textbook |
| Should have died not half a mile from home | 2.2 µs at the speed of light is 660 m, or 0.41 miles | textbook |
| The fall takes 50 µs, and the watch shows 1.3 | 15 km at the speed of light, and a clock running 38 times slow at 4 GeV, ignoring energy lost in the air | textbook |
| The world stands still | In 50 µs a raindrop at 9 m/s falls 0.45 mm, and a truck at 100 km/h moves 1.4 mm | calculated |
| A dead star | Supernovae are the leading explanation for most cosmic rays, not a settled one | textbook |
| Three windows in a row, painted black | Three light-tight sPHENIX tiles, 75 mm apart, from the [Muon3 design](../../README.md) | design |
| All three light up blue | The plastic flashes blue, and the fiber inside turns it green | textbook |
| A spark and two small ghosts | A muon decays into an electron and two neutrinos | textbook |
| A million more behind me | About one a minute through each square centimeter is about a million a second over a football field | calculated |
| Count to one | More than one a second goes through a hand of about 100 cm² | textbook |

Muon3 hasn't been built yet, so the flash in the tiles is what the design should do, not something that has been seen.

## How the song was made

Lyrics written for this film. Sung by ElevenLabs Music (`eleven_music_v2_5`, 150 s), asked for as an outlaw country ballad with a weathered baritone, pedal steel, a train beat and a female harmony singer. No real singer was named or copied. Check that your ElevenLabs plan covers the way you want to publish it.

To change shots, edit `script.py` and run `python3 script.py`. It places them on the sung words in `words.json`.
