"""One Real Thing: the whole script as data. `python3 script.py` writes script.md and recording.md.
Each cue: (extra silent seconds, stamp in the corner, picture, spoken lines)."""
import re
RATE = 168
F = [
("The cat video", [
(6, '', 'Vertical phone footage, shaky, at night. A kitchen. A cat sits on the table. A blazing golden streak drops through the ceiling, through the cat, through the table and into the floor. The cat does not react. Caption: **COSMIC RAY GOES THROUGH MY CAT!! (REAL) (NOT CLICKBAIT)**', []),
(3, '', 'Freeze. A pink roller skate kicks through the side of the phone frame. Sawaiz climbs in after it, coat first, and straightens his glasses.',
 ["No.", "Hello. I'm Sawaiz. I'm made of triangles, and I'm here to ruin this for you."]),
(1, 'FAKE', 'He skates around the frozen shot with a spray can, ringing each mistake in yellow. The cat stares ahead.',
 ["Look at the light. That streak's bright enough to bleach a cat, and the wall behind it doesn't get any brighter. Look for the shadow. There isn't one. And look at the cat. She hasn't blinked since Tuesday."]),
(2, 'FAKE', 'He flips the light switch. The streak goes out. He flips it again. The kitchen drops to bare wireframe. The cat goes last, reluctantly.',
 ["So the streak's fake. The kitchen's fake. The cat's fake, and she knows it."]),
(3, 'FAKE', 'He finds a loose end of his own black outline and pulls. It unravels like a sweater. His colors go, then his shading. What is left is a gray dummy with a mustache.',
 ["And, in the interest of fairness... so am I."]),
(1, '', 'He snaps back to full color. Only the caption still hangs in the empty space. He shakes the can and lines up a big red FAKE.',
 ["Which leaves the caption. It says that wreckage from outer space is falling through your roof, through your cat, and through *you*. Right now. You can't see it, you can't feel it, and nobody thought to mention it. That's the most made-up thing I've ever heard. This'll take thirty seconds."]),
(5, '', 'Title, sprayed across the wireframe: **ONE REAL THING**. In the bottom corner a small counter switches on. THROUGH YOUR HAND: 100. He notices it.',
 ["Ignore that number."]),
]),
("The man in the balloon", [
(1, 'REENACTED', 'A painted theater set of 1912. Cardboard rocks. An instrument on a stand, its needle quivering. He boxes it in lead. The needle keeps quivering.',
 ["Nineteen twelve. Scientists have a little instrument that detects radiation, and there's something wrong with it. You can shut it in a lead box, and it still never quite reads zero. So the sensible explanation is that it's coming out of the ground. It's rocks. It's always rocks."]),
(1, 'REENACTED', 'The set splits open. A balloon the size of a building rises through it. In the basket: a small paper-cutout man in a very good hat.',
 ["So a man called Victor Hess does what any decent skeptic would do. He gets away from the rocks. In a basket. Under a very large bag of hydrogen."]),
(2, 'REENACTED', 'The painted sky scrolls past like a treadmill. A height counter spins to 5,350 m. The needles do not fall. They swing up.',
 ["More than five kilometers up, where there's hardly any air to breathe. And the radiation doesn't go away. It more than *doubles*. Whatever this is, it isn't coming from below."]),
(1, 'REENACTED', 'A stagehand walks a cardboard Moon halfway across a cardboard Sun. The needle does not care.',
 ["So, it's the Sun, then. Except that he'd already checked. He'd gone up in April, during an eclipse. The Moon covered half the Sun, and the needles didn't even notice."]),
(3, 'REENACTED', 'Push into the basket. Three instruments, side by side. An elbow. One of them topples, in slow motion.',
 ["But this is my favorite bit. Look in the basket. He didn't take one instrument. He took *three*. And just before the top, somebody knocked one of them loose. It's in the paper. \"An unskilful manipulation.\"", "And it didn't matter. Because the other two still agreed."]),
(3, '', 'The set falls flat with a bang. On the brick wall behind it he sprays: **RULE ONE: BRING THREE WITNESSES**. The caption drifts back in. He looks at the red can, and puts it away.',
 ["One instrument telling you something impossible is a broken instrument. Two that agree is a Nobel Prize.", "This is going worse than I'd planned."]),
]),
("It should be dead", [
(1, 'NOT TO SCALE', 'Space. A star explodes, politely. One tiny particle crosses the galaxy, hits the top of the air, and breaks like a rack of pool balls. The pieces fall as skaters made of yellow light.',
 ["Here's what the caption's claiming. Something out there, probably exploding stars, fires tiny particles across the galaxy. They hit the top of our air, they smash, and it rains wreckage. And the piece that mostly makes it down to you is called a muon."]),
(2, '', 'One yellow skater, holding an hourglass. He measures her fall with a tape measure. It runs out almost at once. He raises the FAKE stamp in triumph.',
 ["And *that's* where I've got them. A muon only lives for about two millionths of a second. Even at the speed of light, that's six hundred and sixty meters. And she starts *fifteen kilometers* up. She can't get here. She's dead before she's properly started. Case closed."]),
(2, '', 'The stamp stops in midair. The sand in her hourglass has nearly stopped too. Around her, the whole city runs at normal speed. She waves at him, very slowly.',
 ["Except that she's going so fast that, from where we're standing, her clock runs about forty times slow. So the thing that should've died up there lands down here. No trick. That's relativity. And it's landing on your *house*."]),
(3, '', 'He holds one big, low-poly hand flat. Yellow skaters flick through it, one or two a second. He looks under it. Nothing.',
 ["About one a minute, through every square centimeter of everything. For a hand, that's more than one a second. They don't stop. As far as a muon's concerned, you're a light mist."]),
(2, 'PROBABLY MY FAULT', 'A skater clips his head. It turns into a pink checkerboard. His arms snap straight out. He slides off to the left, frozen, then pops back in upside down.',
 ["Mostly. Now and then, a cosmic ray hits a computer in exactly the wrong place, and flips a one to a zero."]),
(3, 'UNPROVEN', 'Still upside down. A ballot box in Belgium. The count jumps by 4,096. He brings up the REAL stamp, hesitates, and swaps it for one that says **UNPROVEN**.',
 ["In two thousand and three, a candidate in Belgium got four thousand and ninety-six extra votes. That's exactly one flipped bit. People *love* to say that a cosmic ray did it. Maybe. But nobody caught it in the act, and *suspected* isn't *proven*. I've got a stamp for that, too."]),
]),
("Catch one", [
(4, '', 'A rooftop at sunset. He swings a butterfly net at a falling muon. It goes through the net, the coat, him, the skates and the roof.',
 ["So let's catch one in the act.", "Not like that."]),
(1, 'SIMULATED', 'He unwraps a dark tile like a chocolate bar. A muon crosses it. A flash of blue. A looping green fiber inside lights up from end to end.',
 ["This is a tile of special plastic. When a muon goes through, it flashes: thirteen thousand specks of light, gone in a few billionths of a second. A fiber catches a few of them, and carries them to a sensor three millimeters wide. It sees about thirty-six."]),
(2, '', 'The sensor, tiny, on a huge stage under a spotlight. It shrieks at nothing. Something steps out of the curtain in a yellow muon costume. The zipper is showing.',
 ["Which is plenty. The trouble is, this sensor's a nervous wreck. In the pitch dark, with nothing there, it goes off by itself. About a million times a second. Meet Static. Static's everything that looks like a signal, and isn't."]),
(2, 'REAL?', 'One tile flashes. He whips out the REAL stamp and hits it. Static takes a bow. The zipper catches the light. He peels the stamp off again.',
 ["So. One flash. Was that a muon? It could've been. It could also have been *that*, in a onesie. One witness isn't evidence. One witness is a man in a pub."]),
(3, 'SIMULATED', 'Three tiles slide into a stack. A real muon drops through: FLASH FLASH FLASH. Static jumps on one, then sprints for the next. Far too late. It tries the splits.',
 ["So what would Victor do? *Three* tiles, one above the other. A muon goes straight through, so they all flash together. Static can set off one. But to look like a muon, it's got to be in two places at once, inside about a tenth of a millionth of a second."]),
(2, '', 'The balloon basket and the stack of tiles, side by side. Three instruments, three tiles. The outlines match. On the brick wall, RULE ONE lights up again.',
 ["It's the same trick as the balloon, more than a hundred years later. Don't trust the amazing thing. Make it convince strangers who haven't talked to each other."]),
]),
("Build one", [
(1, 'NOT TO SCALE', 'A colossal ring of dark tiles, like a stadium. A CLOSING DOWN banner. He skates the inside of it with a shopping cart.',
 ["Now, that's some very good plastic. Luckily, a particle collider in New York has just finished with some. An experiment there, called sPHENIX, was built with more than six thousand of these tiles. We'd like to give them a second job."]),
(1, 'RENDER', 'The circuit board drops into his palm. He says "enhance" with his hands. The picture zooms to one chip, where a bouncer watches three doors.',
 ["Three tiles plug into this. It's smaller than a credit card, and it's there to answer one question: who flashed, and was it at the same time? The chip that does it costs less than a dollar. A tiny part of it watches three doors, all day, for ever, and never looks at its phone."]),
(2, 'RENDER', 'A drawer opens. Dead batteries, a mystery key, and an old phone with a cracked screen. It lights up, thrilled to be needed.',
 ["Which is handy, because it needs one. A screen, a clock and the internet. Yes. *That* one. With the crack. The one that you told yourself you'd sell."]),
(1, 'QUOTED', 'Two price tags swing in: **$12 each for 100**. **$33 each for 5**. Small print: factory quote, before shipping and tax.',
 ["Twelve dollars a board, if you order a hundred. Thirty-three, if you only order five. That's a real quote, from a real factory."]),
]),
("Debunk yourself", [
(2, '', 'He turns the yellow spray can around and looks into the nozzle. A police lineup: the board, the phone, the cat, and himself, all against the height chart.',
 ["Now. I love this project. Which makes me the least reliable person in this video, and I'm sharing it with a cat made of triangles. So I went after it as if it belonged to somebody I don't like."]),
(1, 'FAKE', 'One enormous muon hits the tile. The counter rings twice. He looks at the second ring.',
 ["In the simulator, one big muon got counted *twice*. I'd built a machine that detects cosmic rays, and also makes up extra ones. Fake."]),
(2, 'FAKE', 'A beautiful control panel. Every light is green. MUONS: 0. Static reclines on it, one finger on a button.',
 ["Then, one tired old sensor could jam the switch on. Every light's green, and it counts... nothing. For ever. The calmest detector in the world, because it was unconscious. Also fake."]),
(2, 'FAKE', 'The board rotates past on a turntable. He lets it go by. He stops. He rewinds it. Six parts light up red.',
 ["And six parts were going on back to front. Every automatic check had passed. Do you know how I found it? I looked at a picture, and something was *off*."]),
(2, 'FIXED', 'He and the cat exchange a look. Behind them, seventeen FIXED stamps land across the wall like machine-gun fire.',
 ["Seventeen problems, all caught before anybody had soldered anything. And they're all published, so that you can enjoy them, too."]),
]),
("Why bother", [
(2, 'REENACTED', 'The Great Pyramid, sliced like a cake. Muons rain through it. Slightly more get through one patch in the middle. A long, dark shape appears.',
 ["So what's it for? Well, muons go through stone. Point some detectors at the Great Pyramid, and you can see where it *isn't*. In twenty seventeen, that turned up a hidden space at least thirty meters long. And do you know how they convinced everybody?", "Three different kinds of detector."]),
(1, 'EXAMPLE', 'The Sun throws a tantrum. A wave of magnetic scribble sweeps toward Earth and knocks some of the yellow rain aside. The rain thins, only a little.',
 ["But we're after the weather. *Space* weather. When the Sun throws a tantrum, it hurls out a magnetic storm that can upset satellites, radios and power grids. And that storm sweeps some of the cosmic rays aside. So the rain gets thinner. Only by a few percent. But you can *count* that."]),
(2, 'EXAMPLE', 'One station on one roof. Its line on the chart jitters like a seismograph. He squints. He turns the chart upside down. Static whistles innocently.',
 ["If you've got enough witnesses. Because one counter's jumpy. Muons are like raindrops, so you never get the same number twice. A small dip just hides in the luck."]),
(3, 'EXAMPLE', 'Roofs light up around the globe: one, twenty-four, a hundred. The jittery line pulls tight into a clean dip. Static shrinks to the size of a cat.',
 ["Georgia State University already runs twenty-four of these stations, in eleven countries. And every one that joins makes the luck smaller. *That's* why it matters that it's twelve dollars. It was never about one cheap detector. It's about being able to afford a hundred witnesses."]),
]),
("The verdict", [
(1, '', 'Every set from the film stands in one warehouse: kitchen, balloon, pyramid, Sun. He skates down the row, stamping. FAKE. FAKE. FAKE. The storm chart gets **EXAMPLE**.',
 ["So. The verdict. The streak: fake. The cat: fake. Me: fake. That lovely storm? I made it up. It said so in the corner."]),
(3, 'NOT YET', 'Last in the row: the detector. A plaque under it. **MUONS CAUGHT:** and a blank. He holds the red can over it, then the green one. Neither.',
 ["And my detector? *Unproven*. Nobody's switched one on yet. The first five boards are still waiting to be made. So if I ever tell you that it works, before it's counted a single muon... you know which can to use."]),
(3, 'REAL', 'Only the caption from the cat video is left. He reads it once more. He sighs. He sprays, in green, letter by letter: **REAL**.',
 ["Which leaves one ridiculous caption, on one ridiculous video. Out of space. Through your roof. Through your cat. Through you.", "I hate this."]),
(3, '', 'He reaches off screen and pulls a cable. The warehouse goes. The city goes. The ink goes. For a moment there is only a pair of gold glasses. Then they go.',
 ["I can't show you one. Anything that I show you is a drawing. So let's turn the drawing off."]),
(12, '', 'Black. No picture, no music, no stamp. Real silence.',
 ["Hold out your hand.", "There's one.", "There's another."]),
(4, '', 'Still black. The little counter comes back, alone. THROUGH YOUR HAND: about 1,000.',
 ["About a thousand of them have gone through it since this video started. And not one of them was animated."]),
]),
("After the credits", [
(8, 'FAKE', 'The kitchen, at night. The cat, exactly as before. A long pause. She blinks. She looks straight at us, reaches behind her neck, and finds the zipper.', []),
]),
]
words = lambda t: len(re.findall(r"[A-Za-z0-9$][\w'’.,$-]*", t.replace('*', '')))
mmss = lambda t: f'{int(round(t)) // 60}:{int(round(t)) % 60:02}'
FACTS = [
('One muon a minute through each square centimeter; about a thousand through your hand', 'Textbook rate at sea level. Assumes a flat hand of about 100 cm² for ten minutes. The counter shows that average, starting from the first second', 'textbook'),
('1912; three instruments; 5,350 m; one knocked loose just before the top', '[Hess\'s paper in English](https://arxiv.org/pdf/1808.02927), 7th flight, 7 August 1912. The quote is his, in translation. The paper doesn\'t say who did it', 'published'),
('The radiation more than doubled', 'Same paper: 20 to 24 ions higher at the top, against about 16 and 12 on the ground', 'published'),
('Half the Sun covered; hydrogen balloon', 'Same paper: 1st flight, 17 April 1912, last reading at about 50 % coverage. Hydrogen is stated for the August balloon', 'published'),
('Nobel Prize', 'Hess shared the 1936 prize in physics ([APS](https://www.aps.org/apsnews/2010/04/hess-balloon-flight-cosmic-rays)). "Two that agree is a Nobel Prize" is a joke, not how it was awarded', 'published'),
('Probably exploding stars; mostly muons', 'Muons are the most common charged particles at sea level. Supernovae are the leading explanation for most cosmic rays, not a settled one, so keep the "probably"', 'textbook'),
('Two millionths of a second, 660 m, 15 km, forty times slow', '2.2 µs × the speed of light; 38 times slower at 4 GeV, ignoring energy lost in the air', 'textbook'),
('4,096 extra votes in Belgium, never proven', 'Schaerbeek, 18 May 2003. The inquiry blamed a flipped bit; the cosmic ray is presumed ([overview](https://en.wikipedia.org/wiki/Electronic_voting_in_Belgium))', 'published'),
('13,000 specks of light, about 36 seen', 'Geant4 light model of the sPHENIX tiles. Detected light is 32 to 38, depending on the tile', 'simulated'),
('A million false flashes a second', 'Typical size for this type of sensor. Your tiles haven\'t been measured. These are nearly all far smaller than a muon\'s flash', 'assumption'),
('Two places at once, a tenth of a millionth of a second', 'Coincidence window of 120 ns in `hw/firmware/coinc.pio`. Any neighboring pair counts', 'source code'),
('More than six thousand tiles; last collisions in February 2026', '6,144 tiles, [README](../../README.md#5-tiles-and-frame); [Brookhaven](https://www.bnl.gov/newsroom/news.php?a=222794), 6 February 2026', 'published'),
('Smaller than a credit card; chip under a dollar', '79 × 46 mm against 86 × 54 mm; RP2040 at $0.76 to $0.85', 'design'),
('$12 for 100, $33 for 5', 'JLCPCB, 22 December 2026, $12.22 and $33.06 each, before shipping and tax. The 100-board price is for black boards just before the last small part changes', 'quote'),
('Double counting, the stuck sensor, six parts back to front, seventeen problems', 'The table of problems and fixes in the [README](../../README.md#6-simulations)', 'record'),
('Hidden space at least 30 m long, three kinds of detector', '[ScanPyramids, Nature 2017](https://arxiv.org/abs/1711.01576)', 'published'),
('Solar storms cut the count by a few percent', 'Forbush decreases, standard cosmic-ray physics. The chart in the film is invented and labeled EXAMPLE', 'textbook'),
('24 stations in 11 countries', '[cosmic.gsu.edu](https://cosmic.gsu.edu/), December 2026. Recheck before release', 'published'),
('Five boards waiting to be made', 'True on 23 December 2026. **Update this line before you record**', 'check'),
]
SAY = '**sPHENIX** ess-phoenix · **Muon** MEW-on · **Hess** rhymes with "yes" · **Static** is a name, and it is "it", never "he" · **$33** thirty-three, no "dollars" the second time'
VOICE = ("One voice, close to the microphone. You are completely sure of yourself, and the universe keeps proving you wrong. Quick and dry when you're debunking, "
 "a little hurt each time that something turns out to be true. Never wink at a joke. Words in *italics* take the weight. After \"let's turn the drawing off\", "
 "drop the character: quieter, slower, just you.")
def groups():
    G, CH, t, k = [], [], 0, 0
    for c, q in F:
        CH.append((c, t, len(G) + 1))
        for x, stamp, cue, ls in q:
            L = []
            for l in ls: k += 1; L.append((f'V{k:02}', l))
            G.append(dict(ch=c, n=len(G) + 1, t=t, d=x + sum(map(words, ls)) * 60 / RATE, x=x, stamp=stamp, cue=cue, lines=L)); t += x + sum(map(words, ls)) * 60 / RATE
    return G, CH, t
def write():
    G, CH, T = groups(); n = sum(words(l) for g in G for _, l in g['lines']); first = {a: c for c, _, a in CH}
    o = ['# One Real Thing', '', 'Sawaiz sets out to debunk a ridiculous cat video. Everything in it is fake except the caption, and he hates that.', '',
     f'**{mmss(T)}** · {len(G)} shots · {n:,} words · one voice · fully animated in 3D', '', '**To record:** [recording.md](recording.md)', '',
     '**For YouTube:** "Everything in This Video Is Fake (Except One Thing)". Thumbnail: the cat and the streak, stamped FAKE in red, with a green REAL on the caption.', '',
     '## The idea', '',
     "A visual-effects debunker takes apart a fake cosmic-ray video, then his own set, then himself. The one thing that he can't knock down is the claim. Every time he tries, the evidence comes in threes: three instruments in a balloon in 1912, "
     "three kinds of detector at the Great Pyramid, three tiles in this project. That's also how the detector works, so the joke explains the machine.", '',
     "Then he turns the same doubt on his own project, and gives it an honest **unproven**. The film ends on a black screen, because the only real thing in it is what's going through the viewer's hand.", '',
     '## Running jokes', '',
     '- **The stamp.** The top corner always says what you\'re looking at: FAKE, SIMULATED, EXAMPLE, QUOTED, UNPROVEN. It is also the film\'s fact-check. A plain green REAL appears once, near the end.',
     "- **The counter.** THROUGH YOUR HAND switches on at the title, already at 100, and climbs by about 100 a minute. Nobody explains it until the last line.",
     '- **RULE ONE: BRING THREE WITNESSES.** Painted once, then lit up again in the background each time that it comes true.',
     "- **The effects.** Every chapter gives away its own trick: wireframe, painted flats, a treadmill sky, a cable that turns the world off.",
     '- **Static.** The creature made of television snow, always in disguise, always with the zipper showing.', '',
     '## Look', '',
     "The finished 3D Sawaiz: splash coat, gold glasses, pink skates, thick ink outlines and hard two-tone shading, in the muted city with Feynman-diagram graffiti. The debunker format is a nod to the genre. The character, lines, stamps and sign-off are our own, "
     "so don't add another show's catchphrases, makeup or music.", '',
     '## Voice', '', VOICE, '', '**Say it like this:** ' + SAY, '', '## Chapters', '', '| Starts | Chapter | Shots |', '|---|---|---|']
    for i, (c, t, a) in enumerate(CH):
        b = CH[i + 1][2] - 1 if i + 1 < len(CH) else len(G); o.append(f'| {mmss(t)} | {c} | {a}' + (f' to {b} |' if b > a else ' |'))
    for g in G:
        if g['n'] in first: o += ['', '## ' + first[g['n']]]
        o += ['', f"> **{g['n']}.** [{mmss(g['t'])}]" + (f" `{g['stamp']}`" if g['stamp'] else '') + ' ' + g['cue']]
        for i, l in g['lines']: o += ['', f'**{i}** {l}']
    o += ['', '## What has to be made', '',
     '| Already modeled | New |', '|---|---|',
     '| Sawaiz with faces and poses, the yellow muon skater, Static, the city, the circuit board, tiles and stack, the phone, the station map, the Sun | the cat, the kitchen, the 1912 stage set, balloon and basket, the pyramid slice, the collider ring, the warehouse, stamps and counter |',
     '| | effects: outline that unravels, wireframe reveals, checkerboard glitch, Static\'s costumes |', '',
     '## Where the facts come from', '', 'Muon3 has not been built, so nothing here is a measurement of it.', '', '| In the film | Source | Kind |', '|---|---|---|'] + [f'| {a} | {b} | {c} |' for a, b, c in FACTS]
    open('script.md', 'w').write('\n'.join(o) + '\n')
    r = ['# Recording sheet: Sawaiz', '', f"{sum(len(g['lines']) for g in G)} lines, in order. Say the line number before each take. [Full script](script.md)", '', VOICE, '', '**Say it like this:** ' + SAY, '',
     '**Record one minute of silence** in the same room, for the black screen near the end.']
    for g in G:
        if g['n'] in first: r += ['', '## ' + first[g['n']]]
        if g['lines']: r += ['', '*' + g['cue'].replace('**', '') + '*'] + [x for i, l in g['lines'] for x in ('', f'**{i}** {l}')]
    open('recording.md', 'w').write('\n'.join(r) + '\n')
    print(mmss(T), len(G), 'shots', n, 'words'); [print(mmss(t), c) for c, t, _ in CH]
    print('counter', [(g['n'], round(100 * g['t'] / 60)) for g in G if g['n'] in (7, len(G) - 1)])
if __name__ == '__main__': write()
