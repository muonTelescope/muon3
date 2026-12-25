"""Just Passin' Through: the whole music video as data.
`python3 script.py` reads words.json (when each word is sung) and writes script.md and lyrics.srt.
Each shot starts on a sung word, or a number of seconds after one, so the pictures follow the recording."""
import json, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LENGTH = 150.0
LYRICS = [
("Verse 1", ["I was born nine miles above you, on a cold and lonesome wind", "When a stranger from a dead star hit the sky and did it in",
  "Got two millionths of a second, not a dollar to my name", "And they only built me one road, and it falls just like the rain"]),
("Chorus", ["I'm just passin' through, darlin', passin' through", "Through your tin roof, through your pickup, through the palm of you",
  "You won't feel me, you won't miss me, ain't a thing that you can do", "Couldn't stay here if I wanted, I'm just passin' through"]),
("Verse 2", ["There's a fella out of Georgia, set three windows in a row", "Painted black so nothin' gets in, and he's waitin' on a glow",
  "One might fool him, two might fib some, but when all three light up blue", "He tips his hat at nothin', says, \"I reckon that was you\""]),
("Bridge", ["By rights I should've died not half a mile from home", "But the faster that you're runnin', the slower your clock goes",
  "So I made it to your doorstep with a heartbeat left to spare", "And I never got your name, and you never knew I was there"]),
("Last chorus", ["I'm just passin' through, darlin', passin' through", "Leave a spark and two small ghosts behind the day that I am through",
  "There's a million more behind me, and they're all in love with you", "But we never learned to stay, we're just passin' through"]),
("Outro", ["Hold your hand out, darlin'", "Count to one", "That was me", "Just passin' through"]),
]
# (lyric line number or None, word in that line or seconds, clock in the corner, picture, camera and light, note)
S = [
(0, 0.0, "", "Black. One star, far off. On the first guitar note it blows up, without a sound. A single pinprick comes out of it and heads straight for us.",
 "Locked off. The star is the only light.", "Exploding stars are the leading explanation for most cosmic rays, not a settled one."),
(0, 5.0, "", "The pinprick fills the frame: **the Stranger**, a proton in a long black duster, no face, only the hat. It passes a neon sign hung in empty space, and the sign flickers on: **JUST PASSIN' THROUGH**.",
 "Whip pan with the Stranger. The neon lights the dust.", ""),
("1", "I", "0.0 µs", "The top of the sky. A pair of saloon doors made of cloud. The Stranger kicks them open, hits an air molecule like a rack of pool balls, and is gone. Out of the smoke steps **the Drifter**: a skater made of yellow light, cowboy hat, bolo tie, guitar on its back. It looks down. Oh no.",
 "Low angle, wide. Smoke lit yellow from inside.", "The collision makes a pion, which turns into the muon almost at once. The film skips that step."),
("2", "When", "0.0 µs", "The same crash, in slow motion, as if told in a bar. Pool balls hang in the air, each one numbered with a particle's name. The Drifter's hat is still falling. It lands on its head on \"in\".",
 "One slow orbit around the frozen crash.", ""),
("3", "Got", "0.2 µs", "Already falling. The Drifter flips open a pocket watch. The dial has no hours, only **2.2 µs**, and the hand is moving. On \"not a dollar\" it turns out its pockets: one moth, made of light.",
 "Falling alongside, close. Wind in the hat brim.", "2.2 µs is a muon's average life at rest."),
("4", "And", "13 µs", "Wide. The whole sky, and one sign on a post in the middle of it: **ONE WAY**, pointing down. The Drifter shrugs and drops past an airliner. Nothing on it moves. A passenger's coffee stands in the air like brown glass. On \"rain\", every raindrop is hanging still.",
 "Pull back until the Drifter is a spark, then push through the hanging rain.", "**The big idea.** The fall takes 50 µs. In that time a raindrop moves less than half a millimeter, so the whole world is frozen and only the Drifter moves."),
("5", "I'm", "20 µs", "The band hits. So do the others: hundreds of muons in hats drop into frame on the beat, a falling chorus line, singing the harmony. Below them is a small town at sunset, perfectly still. Its sign says **STANDSTILL, GEORGIA**.",
 "Crane shot straight down. Hard gold light, long purple shadows.", "Muons arrive all the time, but not in a chorus line."),
("6", "Through/1", "49.9 µs", "Straight through a tin roof. In the kitchen, a pancake hangs in midair over a pan. The orange cat sits on the table. **The cat's eyes are on the Drifter.** Nothing else in town can see it.",
 "Shots 8, 9 and 10 are one unbroken fall. No cuts.", "Running joke: the cat is in every place, always looking straight at the Drifter."),
("6", "through/2", "49.9 µs", "Through the cab of a red pickup at full speed, frozen, with its dust standing behind it like a wall. The driver is mid-yodel. The Drifter leans in through the dashboard to join the note. The cat is in the passenger seat.",
 "Side on, like a postcard.", "At highway speed the truck moves 1.4 mm during the whole fall."),
("6", "through/3", "50 µs", "A girl has her hand out for the rain. The Drifter comes down through her palm, slowly, between the lines of it, and looks back up. The prettiest shot in the film.",
 "Macro. The hand is a landscape. Yellow light glows through the fingers.", "More than one muon a second goes through your hand."),
("7", "you/2", "50 µs", "Three quick frozen portraits, with the Drifter in each: a barber and a flying curl of hair, a dog hanging over a river, two people a finger's width from a kiss. It lifts its hat to every one of them.",
 "Three cuts in two seconds, one on each beat.", ""),
("7", "ain't", "50 µs", "Things that should stop it: a bank vault, a lead box, a sheriff holding out handcuffs. It drops through all three without slowing. The cuffs swing shut on nothing.",
 "Straight down through all three sets, cut open like a doll's house.", "A meter of lead would stop some muons, but not most."),
("8", "Couldn't", "50 µs", "A bar. A stool with a drink waiting. The Drifter really tries. It sits, and goes through the stool, the floor and the cellar, still holding out a hand for the glass.",
 "Fixed camera, dead center. Comedy timing.", ""),
("8", "END+0.4", "50 µs", "Steel guitar break. Over the frozen rooftops at dusk. On one roof far away, three black squares, one above the other, and a very small green light.",
 "Long glide toward the roof.", ""),
("9", "There's", "50 µs", "**Sawaiz** in a lawn chair, splash coat, gold glasses and a cowboy hat, frozen halfway through a yawn. Beside him are three black tiles in a stack, a small green board and a phone. The cat is on his lap.",
 "Slow push in. Porch light and the last of the sunset.", "The real design: three calorimeter tiles, one above the other, 75 mm apart."),
("10", "Painted", "50 µs", "Inside a tile. Pitch dark, mirror walls. A green fiber lies coiled like a lariat on a hook. One tiny sensor sits at the end of it with its eyes wide open.",
 "The only light is a match that the sensor is holding. It blows it out on \"in\".", "Real tiles are wrapped to keep light out, and a looped fiber carries the flash to the sensor."),
("11", "One", "50 µs", "**Static**, a heap of television snow in a bad yellow Drifter costume, zipper showing. It jumps on the top tile: flash. It stretches for the second and does the splits: flash. It can't reach the third. It grins anyway.",
 "Vaudeville. Hard spotlight, painted shadow.", "Sensors flash by themselves all the time. Two can agree by accident. Three almost never do."),
("11", "all", "50 µs", "The Drifter drops through the stack. One flash of blue on each word: \"**all**\", \"**three**\", \"**light**\". The fibers light up green from end to end. Static is blown out of its costume.",
 "Straight down the middle of the stack. The picture goes white on \"blue\".", "The plastic flashes blue. The fibers turn it green."),
("12", "He", "LATER", "A faded picture postcard of a moment that hasn't happened yet: Sawaiz, awake, looking up at an empty sky and tipping his hat. The Drifter walks around inside it, trying to stand where he is looking.",
 "Sepia, scratched, with a white border. The only shot in which people can move.", "Set-up for shot 30."),
("13", "By", "2.2 µs", "Quiet. A little graveyard in the clouds, 660 meters down from where it was born. One stone: **HERE LIES A MUON. 2.2 µs. NICE TRY.** The Drifter takes off its hat to itself, and keeps falling.",
 "Half the lights go out. Blue and silver.", "At the speed of light, 2.2 µs gets you 660 m, about 0.41 miles."),
("14", "But", "", "Two clocks side by side. The town clock's hands spin like a fan. The pocket watch barely ticks. The Drifter looks from one to the other, and starts to smile.",
 "Split screen, with a painted line down the middle.", "Moving clocks run slow. A typical muon's runs about 38 times slow, so the 50 µs fall costs it only 1.3 µs."),
("15", "So", "50 µs", "A front door with a porch light on. Two boots hover an inch above a mat that says WELCOME. The watch says **1.3 µs**. It has made it, with time to spare.",
 "Low, from the mat. Warm light on cold blue.", "1.3 of its 2.2 µs. About half of muons like this get this far, ignoring the energy they lose in the air."),
("16", "And", "50 µs", "Through the window, a frozen family dinner. One empty chair. The Drifter puts a hand on the glass, and the hand goes through. The girl from shot 10 is at the table. She is looking the other way. The cat isn't.",
 "Outside looking in. No reflection in the glass.", ""),
("17", "I'm", "50.0 µs", "The band slams back in, and the porch drops away. Down through the mat, the cellar, tree roots, a buried guitar and a dinosaur in a hat. The others are all around it, dancing on the way down.",
 "One long shot straight down through painted layers of rock.", ""),
("17", "darlin'", "51 µs", "A few meters down, the Drifter slows, and stops. For the first time in its life, it stands still. It sits on a rock, lays the guitar down and looks around, pleased. The hand on the watch reaches **2.2 µs**.",
 "The camera stops falling too. Everything is still while the band plays on.", "In rock, a typical muon stops within about ten meters. Then it decays."),
("18", "Leave", "", "It opens its hands and is gone in a puff of yellow. Out jumps **the Spark**, small, blue and quick as a squirrel.",
 "Close. The blue light bounces off the rocks.", "A muon turns into an electron and two neutrinos."),
("18", "ghosts", "", "And two small **Ghosts**, bedsheets with little cowboy hats. They wave, turn, and sail straight through the middle of the Earth, out the other side, and off among the stars. Nothing will ever stop them.",
 "Cutaway Earth, like a school poster.", "Neutrinos really do go through the whole planet, nearly every time."),
("19", "There's", "", "The whole Earth from space, with golden rain falling on every side of it. Closer: a football field under lights, with muons in hats coming down like confetti.",
 "Pull out to the planet, then dive to the field.", "About a million muons a second land on a football field."),
("20", "But", "51 µs, then 1 second", "Standstill again. On \"**stay**\", time starts. The rain lands. The pancake lands. The dog hits the river. The two people finally kiss. The pickup roars out of frame, still yodeling.",
 "The cut from still to moving is the biggest moment in the film. Every set comes back for one second.", ""),
("20", "END+0.3", "", "On the roof, a small green light blinks. Sawaiz finishes his yawn. He looks at the board. He looks at the sky. There is nothing there. He tips his hat to it.",
 "The postcard from shot 19, now real and in color. Nobody stands where he is looking.", "The board has a hit light for each tile."),
("21", "Hold", "", "Black. A single white line draws an open hand.", "Nothing moves.", "The viewer's own hand is the last set in the film."),
("22", "Count", "", "The hand. Nothing happens.", "Hold. Don't fill it.", ""),
("23", "That", "", "One small yellow dot falls through the palm.", "It takes six frames.", "On average, more than one a second."),
("24", "Just", "", "The dot is gone. A tiny cowboy hat drifts down after it, late. On the last guitar note the cat is sitting there, looking at *you*. The hat falls on its head, and goes straight through.",
 "Cut to black as the note dies.", ""),
]
lines = [l for _, L in LYRICS for l in L]
nrm = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("in'", "ing"))
def align():
    """Match the sung words to the lyrics and give each lyric word a start and end."""
    import difflib
    W = json.load(open('words.json')); A = [(i, w) for i, l in enumerate(lines) for w in l.split()]
    a, b = [nrm(w) for _, w in A], [nrm(w[0]) for w in W]; T = [None] * len(A)
    for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if o == 'equal' or (o == 'replace' and j - i == l - k):
            for q in range(j - i): T[i + q] = W[k + q][1:3]
        elif o == 'replace':
            t0, t1 = W[k][1], W[l - 1][2]
            for q in range(j - i): T[i + q] = [t0 + (t1 - t0) * q / (j - i), t0 + (t1 - t0) * (q + 1) / (j - i)]
    miss = [A[i][1] + f' (line {A[i][0] + 1})' for i, t in enumerate(T) if t is None]
    return A, T, miss
def times():
    A, T, miss = align(); L = [[(w, t) for (i, w), t in zip(A, T) if i == n and t] for n in range(len(lines))]; out, idx = [], []
    for q in L:   # after a rest, the first word's start is often heard too early
        if len(q) > 1: q[0] = (q[0][0], [max(q[0][1][0], q[1][1][0] - .45), q[0][1][1]])
    for ln, at, *_ in S:
        if ln == 0: out.append(at); idx.append(None); continue
        q = L[int(ln) - 1]
        if at.startswith('END'): out.append(q[-1][1][1] + float(at[3:])); idx.append(None); continue
        w, n = (at.split('/') + ['1'])[:2]; k = [k for k, (x, t) in enumerate(q) if nrm(x) == nrm(w)][int(n) - 1]
        out.append(q[k][1][0]); idx.append(k)
    return out, L, miss, idx
def ts(t, srt=False):
    if srt: return '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
    return '%d:%04.1f' % (t // 60, t % 60)
if __name__ == '__main__':
    T, L, miss, K = times(); E = T[1:] + [LENGTH]
    if miss: print('not heard:', miss)
    assert all(b > a for a, b in zip(T, E)), [(i + 1, a, b) for i, (a, b) in enumerate(zip(T, E)) if b <= a]
    q = [(l[0][1][0], l[-1][1][1], t) for l, t in zip(L, lines)]
    open('lyrics.srt', 'w').write('\n'.join(f'{i + 1}\n{ts(a, 1)} --> {ts(min(b + .5, q[i + 1][0] - .05) if i + 1 < len(q) else b + .5, 1)}\n{t}\n' for i, (a, b, t) in enumerate(q)))
    head, tail = open('intro.md').read().split('<!-- SHOTS -->\n'); o = [head.replace('{SHOTS}', str(len(S)))]
    starts = []; k = 1
    for name, l in LYRICS: starts.append((k, name)); k += len(l)
    cur = None
    for i, ((ln, at, clock, pic, camn, note), a, b) in enumerate(zip(S, T, E)):
        name = 'Intro' if ln == 0 else [nm for s, nm in starts if int(ln) >= s][-1]
        if name != cur: o.append(f'### {name}\n\n'); cur = name
        o.append(f'**{i + 1}** · {ts(a)} · {b - a:.1f} s' + (f' · clock: {clock}' if clock else '') + '  \n')
        if ln:
            flat = [(n, k, w) for n, q2 in enumerate(L) for k, (w, t) in enumerate(q2)]   # every sung word belongs to one shot
            pos = lambda m: next(p for p, (n, k, w) in enumerate(flat) if n == int(S[m][0]) - 1 and k == K[m])
            nxt = next((pos(m) for m in range(i + 1, len(S)) if K[m] is not None), None)
            here = [('/ ' if k == 0 and p else '') + w for p, (n, k, w) in enumerate(flat[pos(i):nxt])] if K[i] is not None else []
            if here: o.append('♪ *' + ' '.join(here) + '*\n\n')
            else: o.append('♪ (instrumental)\n\n')
        else: o.append('♪ (instrumental)\n\n')
        o.append(pic + '\n\n- **Camera:** ' + camn + '\n' + (f'- **Note:** {note}\n' if note else '') + '\n')
    open('script.md', 'w').write(''.join(o) + tail)
    for i, (a, b) in enumerate(zip(T, E)): print(i + 1, round(a, 2), round(b - a, 1), S[i][1])
