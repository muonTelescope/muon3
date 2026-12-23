# Fifteen Instructions

One presenter, one city, one enemy. A film about making a muon telescope board cheaper, one stupid mistake at a time.

**15:38** · 64 picture cues · 2,278 words · fully animated in 3D, cel-shaded, low-poly

**Storyboard:** [storyboard.pdf](storyboard.pdf) · **Recording sheet:** [recording.md](recording.md)

## The idea

Sawaiz replaces a sold-out $13.59 chip with fifteen lines of code, then can't stop. Every level makes one number on a scoreboard better. The enemy is Static, a creature made of television snow that fakes hits. Level by level it turns out that most of Static was Sawaiz's own mistakes. The last thing left is luck, and no circuit fixes that. A hundred cheap stations do, which is why the board had to be cheap.

The scoreboard's last row, MUONS CAUGHT, stays empty, because no board has been built yet.

## Look

- Everything is 3D: lanky low-poly people with oversized hands and skates, hard two-tone facets, early-2000s skating game energy. Thick ink on people and props only; the city is muted olive, cream and navy with real sun shadows. Characters, tags, logos and music are original, so nothing is taken from an existing game.
- The graffiti is physics. Walls carry real Feynman diagrams and equations; the storyboard explains each one.
- Code, curves and prices on the giant screens are the project's own, and are labeled simulated, quoted or example.
- Lab photographs and renders were used only as reference. None appear on screen.

## Voice

One voice, close to the microphone. Fast, dry and completely sincere: someone who has spent far too long on this and is a little proud of it. State the numbers flat. The jokes are in what the numbers mean, so never sell them. Words in *italics* take the weight. Pause at each new picture. In the boss level, slow right down.

**Say it like this:** **sPHENIX** ess-phoenix · **RP2040** (if you say it) R P twenty-forty · **FPGA, PIO** letter by letter, no gaps · **Static** is a name · **$13.59** thirteen fifty-nine · **µA** is always read as "millionths of an amp"

## Chapters

| Starts | Chapter | Panels |
|---|---|---|
| 0:00 | Drop in | 1 to 5 |
| 0:50 | The city | 6 to 12 |
| 2:31 | Level one: fire the chip | 13 to 21 |
| 5:04 | Level two: everything must go | 22 to 29 |
| 7:23 | Level three: the muon I invented | 30 to 34 |
| 8:30 | Level four: bad roads | 35 to 38 |
| 9:45 | Level five: where to draw the line | 39 to 41 |
| 10:44 | Boss: the detector that saw nothing | 42 to 47 |
| 12:02 | Bonus stage: everything else | 48 to 51 |
| 12:58 | Final level: stop optimizing | 52 to 59 |
| 14:36 | The empty slot | 60 to 64 |

## Drop in

*[0:00] **1.** Black. A spray can rattles. A hatch opens at the top of the sky and a skater made of yellow light drops through it. Fifteen kilometers below: a neon city.*

**S001** This is a muon. It's about to die. It has two millionths of a second to live, it's fifteen kilometers up, and it's coming for my roof.

*[0:13] **2.** Three glowing billboards, one above the other. The muon goes straight through all three. FLASH. FLASH. FLASH.*

**S002** To catch it, I need three flashes of light, one question, and an answer in about a hundred and twenty *billionths* of a second.

*[0:23] **3.** A chip as big as a skyscraper. A price tag slams on: $13.59. Then a second sticker, crooked: SOLD OUT.*

**S003** The chip I was going to use for that costs thirteen dollars and fifty-nine cents. It was also sold out.

*[0:31] **4.** Fifteen lines of real code spray themselves up the side of a tower, one per beat.*

**S004** So I replaced it with fifteen instructions.

*[0:35] **5.** Title: FIFTEEN INSTRUCTIONS, painted across three walls as the camera skates past.*

**S005** And then I kept going. This is what happens when you optimize a cosmic-ray detector until there's nothing left to take out. Some of it went very badly.

## The city

*[0:50] **6.** The host lands on a rooftop, coat flying, skates first. Behind him the sky goes up and up, marked off in kilometers.*

**S006** Quick physics. Space is full of fast particles. They hit the top of the air, they smash, and some of the pieces are muons. About one a minute goes through every square centimeter of everything. Your roof. Your phone. You.

*[1:05] **7.** A stopwatch on the falling muon, almost frozen. The city clock beside it spins.*

**S007** And it shouldn't even get here. Two millionths of a second only buys you six hundred and sixty meters. But it's going so fast that its clock runs about forty times slow. That's relativity. It's the only bug in this film that I didn't have to fix.

*[1:23] **8.** The Sun throws a tantrum. A wave of magnetic scribble sweeps the rain of skaters aside. The rain thins, only slightly.*

**S008** The rain isn't constant, either. When the Sun throws out a storm, the magnetic field that comes with it pushes some of those particles away, and the count drops by a few percent. So a muon counter is a space-weather station. You just have to leave it running, and it has to be *honest*.

*[1:44] **9.** A wall-sized map of the world. Twenty-odd green tags. The rest is bare concrete.*

**S009** Georgia State University runs a network of them. Twenty-four stations, in eleven countries. That's really good. It's also a lot of empty wall.

*[1:53] **10.** Something crawls out of a dead billboard: a creature made of television snow, all elbows and teeth. It sits on the bare part of the map.*

**S010** And this is Static. Static is everything that looks like a signal and isn't. Noisy sensors. Noisy circuits. The weather. Pure luck. It lives wherever nobody's listening.

*[2:05] **11.** The host drags a ridiculous board on to the roof. It is longer than he can hold. Tag: $24.08.*

**S011** This was my board at the end of September. It's thirty-four centimeters long. I worked it out at twenty-four dollars each, if you buy a hundred. And that number is the whole game. Every dollar on it is a wall that somebody can't afford to paint.

*[2:23] **12.** The scoreboard drops in on chains: PRICE, FAKE HITS, REAL HITS.*

**S012** So, three rules. The price goes down. The fakes go down. And it still has to catch *that*.

## Level one: fire the chip

*[2:31] **13.** Level card. Then three billboards on a wall, lighting in different combinations.*

**S013** The job. Three tiles, stacked up. When a real muon comes through, two or three of them light up together. When it's noise, it's usually only one. So all I need to know is: who lit up, and was it at the same time?

*[2:48] **14.** The skyscraper chip again. Its shop window is empty. A tumbleweed of solder.*

**S014** The normal answer is an FPGA, a chip that you can rewire into anything. The parts site had zero of mine. And you can't optimize zero.

*[2:59] **15.** A small chip on a corner, eighty-five cents. It is juggling a phone, a barometer and a clock. Bolted to its side: eight tiny engines, idling.*

**S015** So, this is an RP2040. Eighty-five cents. Its processor's no good for this. It's busy, and busy means late. But bolted on to the side of it are eight tiny machines that most people use to blink a light. Each one can do one simple instruction every eight nanoseconds. And nothing ever interrupts them, because they don't know anybody.

*[3:21] **16.** Program one, five lines, on a shutter. A messy hump of a pulse goes in on the left. A clean flag pops up on the right.*

**S016** Program one is five instructions. Wait for the tile to fire. Put up a flag. Keep it up for a hundred and sixty nanoseconds. Take it down. Wait for the tile to calm down. Run three copies, one for each tile. Now a hit isn't a messy pulse any more. It's a flag, and every flag's the same length.

*[3:44] **17.** Program two, ten lines, on a bigger shutter. A lookout on a roof scans three flagpoles, over and over.*

**S017** Program two is ten. Look at the three flags. Nothing? Look again. That loop's four ticks long, and it'll run until the heat death of the building.

*[3:54] **18.** One flag goes up. The lookout does nothing. A bar fills: nine ticks. Then he looks again.*

**S018** And the moment that one flag goes up, it does... nothing. For nine ticks. That's an actual instruction. It's called NOP, it does nothing, and it's the most important line in the program. It's how long I give the other tiles to turn up. *Then* it looks again, and it writes down who's there.

*[4:16] **19.** Three circles sprayed on a wall overlap. Seven areas fill with seven colors.*

**S019** Three flags. Seven possible answers. It drops the answer straight into memory, and the processor doesn't find out until it's got a minute.

*[4:25] **20.** Two real curves race from the same start. The tall one crosses the line at once. The short one wanders over it much later.*

**S020** Now, you'll want to tell me that I could make that window shorter. I can. It's one number. But look at this. Same muon, two tiles. This tile got lots of light, and this one got hardly any. And the dim one crosses the line about a hundred nanoseconds late. So if I tighten the window, I'm not throwing away noise. I'm throwing away *muons*.

*[4:50] **21.** The scoreboard flips: $13.59 to $0.85. The first wall in the district bursts into color.*

**S021** Three thousand hits a second, on every tile, and it still catches ninety-nine point nine percent of them. In simulation. Remember those two words. They're going to come back, and they're going to hurt.

## Level two: everything must go

*[5:04] **22.** Level card. A shop floor of parts under strip lights. The host skates through it with a shopping cart, throwing things out.*

**S022** Level two. Delete everything that somebody else has already built better.

*[5:09] **23.** A radio module, screaming in circles. The host unplugs it. An old phone with a cracked screen slides in and does a thumbs-up.*

**S023** The radio. Four dollars ten. And we've had trouble with Wi-Fi and Bluetooth before, because it turns out that it's hard to listen for a whisper next to something that shouts for a living. So there's no radio at all. There's an old phone. It's got Wi-Fi, a mobile connection, a clock and a screen, and it's been sitting in a drawer since you cracked it.

*[5:34] **24.** Two voltage chips on pedestals. A single pin beside them flickers on and off, faster and faster, until it blurs into a flat line.*

**S024** Two chips to make steady voltages. Three dollars six. Gone. Instead, it's a pin that switches on and off very fast, and a filter that's too slow to notice. What's left of the flicker is less than a hundredth of a photon.

*[5:51] **25.** A golden chip on a velvet cushion, $6.09. A scruffy one kicks the cushion away: $0.15.*

**S025** The high voltage. The sensors want about seventy volts. In the big plan, that was a six-dollar chip, the kind that's actually made for this. This one's fifteen cents, and it ripples by up to sixty millivolts. Sounds terrible. But then there's a filter, and by the time it gets to the sensor, that's a *thousandth* of a photon. I'd nearly paid six dollars for silence that nobody could hear.

*[6:17] **26.** The enormous board on a chopping block. Slam. What is left fits in his palm.*

**S026** And the board itself. You pay for a board by the area, like a pizza. A hundred and thirty-five square centimeters. Now it's thirty-six.

*[6:27] **27.** Three pairs of spray-painted bars: parts, board, assembly. The first two crash down. The third one goes up.*

**S027** So, the damage. Parts, sixteen fifty-eight down to eight ninety-one. The board, six nineteen down to ninety-one cents. And assembly went *up*, because the first number was my guess, and the second one's a real quote.

*[6:41] **28.** Big number: $24.08 to $12.22. A small asterisk skates in, waving.*

**S028** Twenty-four dollars, down to twelve twenty-two. And in fairness, the old one read four tiles, and this one reads three. So per tile, it's six dollars down to four. I'd rather tell you that than have you find it.

*[6:56] **29.** Two identical boards. Under one, a pile of five. Under the other, a tower of a hundred. The tags read $33 and $12.*

**S029** But here's what really surprised me. The factory charges about a dollar fifty-five for every different *kind* of part that it loads. Once per order. If you make five boards, that's thirty-one cents each, every kind. If you make a hundred, it's a cent and a half. Same board. Thirty-three dollars, or twelve. The best optimization on the whole bill isn't on the board. It's *how many*. Hold on to that.

## Level three: the muon I invented

*[7:23] **30.** Level card. Inside a tile: a blue burst of light. A green ring around it glows. One tiny sensor at the end of it goes snap, snap, snap.*

**S030** Level three. This is where I start being wrong. A muon crosses a tile, and it makes about thirteen thousand photons. A fiber catches some of them. And in the end, about thirty-six of them set off the sensor.

*[7:38] **31.** Thirty-six identical bricks pour into a hopper. A curve rises out of the other side.*

**S031** Every one of those gives you the same tiny packet of charge, and the amplifier turns each packet into about five thousandths of a volt. Thirty-six packets, a hundred and eighty thousandths. Lovely. It's basically a ruler.

*[7:53] **32.** A monster muon hits. The pulse goes up, comes down, and trips over the line a second time. Two bells ring.*

**S032** So then I hit it with something big. And above about a hundred and thirty photons, the pulse crossed the line *twice*. One muon went in, and two came out. I'd built a machine that detects cosmic rays, and also makes them.

*[8:10] **33.** Two labels peel off and two new ones slap on: 33k to 39k, 2.7p to 4.7p.*

**S033** The fix is two numbers. Thirty-three became thirty-nine. Two point seven became four point seven. One resistor value, one capacitor value. Now it's clean from one photon all the way up to three hundred.

*[8:23] **34.** Static on the roof edge, laughing, one size bigger. For a second it is wearing his glasses.*

**S034** And that's the thing about Static. I kept thinking that it came from *outside*.

## Level four: bad roads

*[8:30] **35.** Level card. The camera flies up. The city is the circuit board: real tracks as streets, chips as blocks, signals as traffic.*

**S035** Level four. If you squint, a circuit board's a city. The tracks are roads, and the signals are traffic. And there's one road that goes past all three tiles. It's the test line. I use it to poke every amplifier and check that it's alive.

*[8:48] **36.** Trucks thunder along the road next to it. The test road shakes. All three tiles light up at once.*

**S036** In one version, I'd run it right beside the busy roads. So every time the processor did anything, the traffic shook the test line, and the test line shook all three tiles. At the *same time*. By nearly three photons. That's not over the line. But it's a push in the wrong direction, and it's always *together*. Do you know what looks like something hitting all three tiles at the same time?

*[9:16] **37.** He picks the road up like a ribbon and lays it across the far side of town. Silence. Dust settles.*

**S037** So I moved the road. Two point eight photons became one hundredth. It cost nothing. That's my favorite kind of optimization. The only thing you need for it is to have been stupid first.

*[9:29] **38.** One channel, perfect, as a stencil. Spray. Spray. Spray. Three identical blocks.*

**S038** Then I drew one channel properly, once, and stamped it three times. And a script checks that they match, every single time I build it. If they're wrong, they'll be wrong in exactly the same way. And you can subtract that.

## Level five: where to draw the line

*[9:45] **39.** Level card. A crowd in the street. Someone claps for no reason. Then someone else.*

**S039** Level five. Even in the dark, these sensors go off by themselves. A *healthy* one does it a million times a second. But nearly always, it's one photon at a time.

*[9:57] **40.** Real simulated curves on a wall: fakes per second falling like a cliff as the line moves up.*

**S040** So you draw a line, and you ignore everything under it. And moving that line is absurdly powerful. Every photon you add cuts the fakes at least in half, and usually by a lot more. I'd started at five. A tired sensor walks straight through five. At ten, a healthy one goes quiet, and I still keep ninety-nine percent of the triples on the smallest tile.

*[10:22] **41.** Two robots in lab coats argue. One holds up a 7. The other holds up a 19. The host points at 19, miserable.*

**S041** Then I tried a really *exhausted* sensor. Twenty million a second. One program said I'd get seven fake pairs a minute. The other one said nineteen. I don't know which one's right. So I believe the one that I like less, and for a tile like that, the line goes up to twelve.

## Boss: the detector that saw nothing

*[10:44] **42.** The music stops. The city is dark. A tile hangs in the middle, stained and scratched, humming.*

**S042** Okay. The boss. These tiles aren't new. They were built for a particle collider. And sensors that have had a hard life start to *leak*. Just a trickle, all the time.

*[10:57] **43.** The signal drawn as a skater on a rail. The rail tilts up, slowly, until it is above the line. It stays there.*

**S043** The trickle pushed my signal up. And at about one point three millionths of an amp, it pushed it up over the line. And held it there.

*[11:08] **44.** The lookout from level one waits for a flag to go up. It is already up. It has always been up. Dust gathers on him.*

**S044** Now go back to my beautiful five instructions. What's the first one? *Wait for the tile to fire.* Well, it's firing. It's always firing. So it never *starts* firing. No flag. No question. No count.

*[11:24] **45.** A perfect dashboard. Every light green. Muons: 0. Static reclines on top of it, one finger on a button.*

**S045** Every light's green. Voltage, good. Temperature, good. Muons, zero. That isn't a noisy detector. It's a detector that's completely calm, and completely blind. Static didn't have to fake a single thing. It just leaned on the button.

*[11:39] **46.** A gate drops on to the rail. The slow push stops dead at it. A pulse leaps straight over.*

**S046** The fix is two parts. A capacitor and a resistor. A jump gets through, and a push doesn't. That's it. It was dying at one point three, and now it's still counting at thirty.

*[11:52] **47.** He writes a sticky note and slaps it on his own forehead: CHECK IF STUCK.*

**S047** And now the firmware checks whether a line's been stuck on, and it complains. Not because I don't trust the hardware. I don't trust *me*.

## Bonus stage: everything else

*[12:02] **48.** Speed run. A counter spins up. Wall after wall, each with a mistake painted on it.*

**S048** Quick ones. The weather moves the count about as much as the Sun does, so you have to measure the air pressure. I ran the whole firmware on a pretend chip, and it turned out that the pressure sensor had never been read. Not once. One leftover error, and it just quietly gave up.

*[12:23] **49.** A conga line of six little parts, all marching the wrong way.*

**S049** The drawing program counts the legs of a diode from one end. The factory counts from the other. So six parts were going on backward, on every board. Every automatic check had passed. I found it by looking at a picture.

*[12:39] **50.** The board turns black. He admires it. A cash register rings: +$56. The board turns green.*

**S050** I made it black, because black looks better. On an order of five, black costs fifty-six dollars. The first five are green.

*[12:48] **51.** The counter stops at 17. He turns to camera. Behind him, seventeen walls, all signed by him.*

**S051** There are seventeen of these in the notes. Seventeen, before anybody's built anything. And I'd love to tell you that's all of them.

## Final level: stop optimizing

*[12:58] **52.** One small station on one roof, glowing. Static fills the whole sky behind it.*

**S052** So. Twelve dollars. Quiet. Honest. A hundred and fifty-eight muons a minute. And Static's still here. It's got one move left, and it's the only one that I can't fix with a better circuit.

*[13:13] **53.** Rain on a tin roof. Bars go up, one an hour, never quite level.*

**S053** Luck. Muons are rain. You don't get the same number of drops every hour. If you count N of them, you're off by about the square root of N. So I get nine and a half thousand an hour, and that wobbles by about a hundred. One percent. And the storm that I'm looking for is only a few.

*[13:35] **54.** Two curves painted up a stairwell. One climbs. The other flattens out. He skates up the flat one and runs out of speed.*

**S054** And I can't optimize that. To halve the wobble, you need *four times* the muons. A better amplifier does nothing. Better code does nothing. That curve doesn't care how clever I am.

*[13:48] **55.** He stops. He looks at the number on the scoreboard. He looks at the bare wall. The spray can stops rattling.*

**S055** But it never said that they all have to come from the same roof.

*[13:56] **56.** Stamp. Stamp. Stamp. The little board multiplies down the street like a stencil, roof after roof lighting up.*

**S056** That's why it had to be cheap. It was never about *one* of them being cheap. It's so that there can be a hundred.

*[14:06] **57.** A colossal ring of tiles rises behind the city, and comes apart into flocks of three.*

**S057** The tiles are from sPHENIX, in New York. It was built with six thousand, one hundred and forty-four of them, and it's finished taking data. Three to a station. If we got every single one, that's about two thousand stations.

*[14:21] **58.** The same storm, four times: one station, four, twenty-four, a hundred. The scribble tightens into a clean dip. Label: "an example, not data".*

**S058** So here's a storm. One station. You'd never know. Four. Twenty-four... And a hundred. *There* it is.

*[14:30] **59.** Static shrinks, and shrinks, until it is the size of a cat. It sits on his shoulder. He lets it.*

**S059** You never get rid of Static. You just outnumber it.

## The empty slot

*[14:36] **60.** The scoreboard, final. Each line slams in with its before and after.*

**S060** Final score. The chip, thirteen fifty-nine to eighty-five cents. The board, twenty-four dollars to twelve. Three fake photons from a bad road, down to a hundredth. And fifteen instructions.

*[14:48] **61.** One line left on the board. MUONS CAUGHT. The space next to it is empty.*

**S061** And one blank. Because nobody's ever switched it on. Five boards are at the factory, being checked. Every number I've told you is a simulation, or a quote, or a guess, and I've tried to say which.

*[15:04] **62.** Goggles down. Soldering iron lit. A very small green board on a very large bench.*

**S062** So the next bug isn't in the simulator. It's going to be on my desk. It's going to be something stupid. And it's going to take me a week.

*[15:16] **63.** Dawn. Three dark tiles on the roof. High above, a hatch opens. A yellow skater drops. Cut to black before it lands.*

**S063** Anyway. Here comes one now.

*[15:20] **64.** Credits as fresh paint. The camera skates past wall after wall, each tagged with the name of a real station. Static, cat-sized, chases the spray can.*

## Where the numbers come from

Muon3 has not been built, so nothing here is a measurement of it.

| In the film | Source | Kind |
|---|---|---|
| FPGA at $13.59, none in stock | JLCPCB listing for the iCE40 part, seen 22 December 2026. Stock changes daily | listing |
| RP2040, $0.85 | Unit price at 100 boards, same day | listing |
| Five plus ten instructions, 160 ns flag, about 120 ns window | hw/firmware/coinc.pio at an 8 ns clock | source code |
| 99.9 % at 3,000 hits a second per tile | Counting model of the two programs | simulated |
| 34 ns and 126 ns | ngspice, 36 and 10 photons, line at 10 | simulated |
| $24.08, 337 × 40 mm, 155 parts, 45 kinds, four channels | Rev D design notes, 30 September 2026, before shipping | estimate |
| ESP32 $4.10, two converters $3.06, MAX1932 $6.09, MC34063 about $0.15 | Rev D cost list and design notes | listing |
| $12.22, 79 × 46 mm, 190 parts, 54 kinds, three channels | JLCPCB quote for 100 black boards in panels, before shipping and tax. Taken before the last small part changes | quote |
| About $1.55 for each kind of part, per order | Loading fees in the same quotes | quote |
| $33 each for five | JLCPCB, five green lead-free boards, $165.31, before shipping and tax | quote |
| Black adds $56 on five | $220.91 against $165.31, JLCPCB. The two quotes are a few part changes apart | quote |
| PWM ripple below 0.01 photon; bias ripple 40 to 60 mV, 0.001 photon at the sensor | ngspice | simulated |
| 13,000 photons made, about 36 detected; 4.9 mV per photon | Geant4 light transport and ngspice | simulated |
| Double counting above about 130 photons, clean to 300 after 39k and 4.7p | ngspice | simulated |
| Test line: 2.8 photons down to 0.01 | Trace coupling on the real layout, before and after the reroute | simulated |
| A million dark pulses a second for a healthy sensor | Typical order of magnitude for this sensor type; the tiles at hand are not measured yet | assumption |
| Fakes fall at least by half for each photon the line moves up; 7 or 19 false pairs a minute | SimSiPM and an earlier model, 20 million dark counts a second | simulated |
| 99 % of triples kept at ten photons on the smallest tile | Geant4 with light and threshold model | simulated |
| Stuck above about 1.3 µA; counts at 30 µA after the fix | ngspice, before and after the coupling parts | simulated |
| Pressure sensor never read | Found by the firmware emulator, 121 checks, since fixed | test |
| Six parts backward | Two diodes and four LEDs in the JLCPCB placement file, found in the preview, since fixed | found by eye |
| Seventeen faults | Rows in the README fault table | count |
| 158 muons a minute, 9,480 an hour, wobble 97 | Geant4, smallest tile shape; 97 is √9,480 | simulated |
| 15 km, 2.2 µs, one a minute through a fingertip-sized square; 660 m at light speed | Textbook muon physics. 38 times slower at 4 GeV, energy loss in the air ignored | textbook |
| 6,144 tiles, finished taking data | sPHENIX inner calorimeter; Brookhaven newsroom, February 2026 | published |
| 24 stations in 11 countries | cosmic.gsu.edu, December 2026 | published |
| Air pressure moves the count about as much as the Sun does | Both are a few percent; standard cosmic-ray correction | textbook |
| The 3 % storm | Invented, with real counting statistics | example |
| Five boards at the factory, being checked | Files sent 22 December 2026. Update this line before recording | check |
