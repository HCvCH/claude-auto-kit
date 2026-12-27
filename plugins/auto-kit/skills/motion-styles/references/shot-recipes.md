# Shot recipes

30 short shots that each make one point. A style from the catalog says how a video looks; a recipe says what happens in one shot. Use one as a hook, as a single scene in a longer video, or as a loop of 3-6 seconds.

## The pattern behind all 30

1. **One message.** One number, one phrase or one object. If the shot needs a second sentence, it is two shots.
2. **Start in motion.** The first frame already shows the subject and something moving. No empty stage, no fade from black.
3. **Build, payoff, hold.** Build 50-60 % of the time, payoff 10-15 %, then hold still for at least 1 second so it can be read. The payoff is one clear change: colour flips, a stamp lands, a flag goes up, the last digit locks.
4. **The number is an actor.** Digits roll upwards with motion blur, column by column, and lock from left to right. The end value lands on the same frame as the visual payoff.
5. **Real surface, real light.** Paper has fibre and a shadow, metal has a highlight that travels, a screen has a reflection.
6. **The camera does a little.** A push-in of 3-8 % or a slow turn during the build, and nothing during the hold.
7. **Invented names and data.** Fictional brands, and "demo data" on screen when numbers look like real statistics.

Frame-exact rules: everything is a function of the frame number, random values come from a fixed seed, digits use tabular figures. Curves and springs from `motion-easing`, sounds from `sound-effects`.

**With the design rules in Phase 8a of `project-pipeline`:** a picked recipe may use the one thing it can't work without (labels in a teardown, the phone screen in a notification stack, the glow of a hologram). Everything else in 8a still applies. Bring labels in one at a time, and leave captions out while labels are on screen.

## Find a recipe

| You want to show | Recipes |
|---|---|
| Growth, a big number | Stat chart, Contour climb, Money stack, Notification stack, Day counter |
| How something is built | Teardown, Blueprint draw, Agent swarm |
| A way, reach, delivery | Map route, Globe arcs, Iso flow |
| News, a claim, a quote | Headline, Split-flap, Type slam, Swiss grid |
| Then and now, hidden effort | Before / after, Iceberg, Receipt |
| A product or website | Turntable, Laptop reveal, UI assembly, Hologram, Particle logo |
| Mood, story, humour | Ink wash, Neon silhouette, Deep time, Ink doodle, Desk collapse |
| An explanation with a chart or notes | Paper desk, Git city |

## Space and maps

### Map route
- **Frame:** tilted white city block model, soft shadows, one river, start dot and end pin.
- **Build:** the line grows along the streets with a constant speed, buildings next to it rise slightly as it passes, the camera follows from behind.
- **Payoff:** the pin drops and bounces once, the place name appears.
- **Tech:** Three.js with instanced boxes and a tube along a curve, revealed by draw range. Real places: GeoJSON.
- **Watch out:** the line has to follow streets, not cut through houses.

### Globe arcs
- **Frame:** the globe fills the lower two thirds, land as faint dots, one home city with a label.
- **Build:** arcs shoot out one after another, higher the further they go; each landing gives a small pulse; the counter rises by one per landing.
- **Payoff:** last arc and final count on the same frame, then all arcs stay and carry small moving lights.
- **Tech:** Three.js, great-circle curves lifted off the surface, 15-30 arcs, coordinates from JSON.
- **Watch out:** at most six city labels, and none on the far side of the globe.

### Iso flow
- **Frame:** an isometric tile with 3 stations on a plain light ground, long soft shadow.
- **Build:** a vehicle or packet travels the path, the path colours in behind it, each station gets its number pin when reached.
- **Payoff:** last station flips to a check mark, the shadow of the pin settles.
- **Tech:** Three.js with an orthographic camera, or SVG on an isometric grid.
- **Watch out:** 3-4 stations. With more, let the tile scroll.

### Contour climb
- **Frame:** a sand-coloured hill from above with contour lines, a ruler with a scale at the edge.
- **Build:** the camera tilts from top view to side view while the hill grows; the marker on the ruler follows the peak.
- **Payoff:** a small overshoot past the goal, back to the goal, a flag pops up on the summit.
- **Tech:** Three.js height field; contour lines in the shader from the height, equal steps, thickness held constant on screen.
- **Watch out:** the marker and the peak must sit at the same height on screen in every frame.

## Numbers and data

### Stat chart
- **Frame:** the number large on top, one line chart below, one accent colour.
- **Build:** the line crawls flat for the first two thirds, a label marks the event, then it shoots up; the number rolls with it.
- **Payoff:** the number turns to the accent colour, the line touches the edge of the chart.
- **Tech:** Remotion + SVG path from JSON data; the number is read from the current point of the line, not animated separately.
- **Watch out:** keep the axis honest. No cut axis that makes a small rise look huge.

### Money stack
- **Frame:** a pallet or table, white ground, one real shadow.
- **Build:** bundles fall one by one and land with a dry thud, slightly rotated; the sum rises per bundle in fixed steps.
- **Payoff:** last bundle, the sum changes colour, a little dust.
- **Tech:** Three.js with a physics engine and fixed seed, or baked drops with a heavy spring.
- **Watch out:** size true to life is the whole point of the shot, so calculate the volume. Plain paper blocks with a band, no copies of real banknotes.

### Notification stack
- **Frame:** a phone lock screen fills the picture, plain gradient, invented app icon.
- **Build:** messages push in from below faster and faster and move the older ones up, blurred in flight; a counter pill in the middle adds up.
- **Payoff:** the flood stops at once, everything sharp, the counter stands on a round number.
- **Tech:** DOM in Remotion; intervals shrink from about 12 to 2 frames.
- **Watch out:** the counter must equal the sum of the visible messages. Don't present invented sales as real ones.

### Day counter
- **Frame:** wall calendar page on light paper, "DAY 1" large above it.
- **Build:** red ticks are drawn day by day, first slow, then rapid; the day number rolls along.
- **Payoff:** the last day isn't ticked but stamped: the stamp comes in large, hits, lifts off, the page shakes by a few pixels.
- **Tech:** SVG ticks with 3-4 hand-drawn variants, stamp as an image or simple 3D object.
- **Watch out:** ticks that all look the same give it away as a template.

### Git city
- **Frame:** a grid of blocks as a night city, one block per day, height = number of commits or posts.
- **Build:** the towers grow in a wave from one corner, the camera circles by 30-45 degrees, windows light up afterwards.
- **Payoff:** the highest tower gets its light last.
- **Tech:** Three.js `InstancedMesh`, real data from `git log` or JSON.
- **Watch out:** scale the height with a square root, or one record day flattens everything else.

## Things and mechanics

### Teardown
- **Frame:** the object in the middle, dark ground, hard rim light.
- **Build:** the parts lift off along one axis from top to bottom with equal gaps, each with a slight delay; then thin lines run to the labels, one after another.
- **Payoff:** all parts float still, or snap back together with a click.
- **Tech:** Three.js with the parts as separate meshes, or `blender-3d` for a photoreal look.
- **Watch out:** 4-6 parts, labels all on one side, order technically correct.

### Turntable
- **Frame:** a dark product on a round plate, almost invisible at first.
- **Build:** one strip of light travels along the outline and reveals the shape; the product turns by 20-40 degrees; 2-3 features appear with a line.
- **Payoff:** the light closes the outline, the name fades in above.
- **Tech:** Three.js with a narrow area light on a path, or `blender-3d`.
- **Watch out:** the light must move, not just the object. Black on black needs a fine rim.

### Laptop reveal
- **Frame:** laptop from the side on a neutral ground, the website already on the screen.
- **Build:** the lid opens the last bit, the camera flies into the screen in one move.
- **Payoff:** the screen fills the picture without a jump and the page comes alive: headline, button, one moving detail.
- **Tech:** Three.js with the page as a texture. For the last frames cross over to the real DOM page at identical size and position.
- **Watch out:** the texture needs at least the resolution of the video, or the hand-over is visible. Neutral device without a logo.

### Hologram
- **Frame:** projector ring on the floor, light cone, object as cyan lines above it.
- **Build:** short flicker, the object builds up line by line from below, turns slowly, scan brackets lock on to one part.
- **Payoff:** a label with one value appears at the locked part, the flicker stops.
- **Tech:** Three.js edges + additive blending + bloom, scan lines in the shader.
- **Watch out:** a few bright edges and dim surfaces. Everything equally bright turns to mush.

### Particle logo
- **Frame:** a slowly turning cloud or spiral of fine points on a near-black ground.
- **Build:** the points speed up, tip over and fly to their places in the word or logo, each on a slightly curved path.
- **Payoff:** they lock in, the colour changes from grey to the accent, a slight breathing remains.
- **Tech:** target points sampled from the text drawn on a hidden canvas; Three.js `Points`, 10-30 thousand, start and target per point with a seeded delay.
- **Watch out:** short words with bold letters. Thin fonts stay unreadable.

## Paper, ink and drawing

### Headline
- **Frame:** newspaper page, slightly tilted, on a dark table with a soft light edge.
- **Build:** headline and photo are there from the start, the body text types itself, the camera moves in.
- **Payoff:** a marker is drawn over the key sentence, left to right, a bit uneven.
- **Tech:** DOM with columns, CSS perspective, paper texture; marker as an SVG shape in multiply mode.
- **Watch out:** invented paper name and a visible note that it is made up, so it can't pass for a real news report.

### Paper desk
- **Frame:** cutting mat from above, a taped-on sheet with one chart, a note next to it.
- **Build:** the papers slide in and settle at slightly different angles, the curve is already printed.
- **Payoff:** a red pen circles the decisive spot and writes two or three words next to it.
- **Tech:** DOM or SVG with real shadow offsets; circle and writing as a drawn stroke with changing width.
- **Watch out:** the circle must overshoot its own start a little, as a hand would.

### Receipt
- **Frame:** a printer slot at the top, warm dark ground, narrow paper.
- **Build:** the receipt comes out in jerks, line by line with small pauses, items first.
- **Payoff:** the total is printed last and underlined in red, the paper is torn off and hangs a little crooked.
- **Tech:** DOM with a mono font, clip mask at the slot, movement in steps instead of a smooth curve.
- **Watch out:** the sum must be right. Invented shop name.

### Blueprint draw
- **Frame:** strong blue ground with a fine grid, white lines.
- **Build:** the outline draws itself in the order a person would use: ground line, walls, roof, openings.
- **Payoff:** the lights go on behind the windows in warm yellow, then dimensions and notes appear.
- **Tech:** SVG with `stroke-dashoffset`, one path per part, equal drawing speed, so longer lines take longer.
- **Watch out:** all lines starting at once kills the effect.

### Ink wash
- **Frame:** warm rice paper, mountains in 3 depths of grey, much empty space, one red sun.
- **Build:** the washes bleed in from the ridge downwards, far layers first, the dark brush line of the front ridge follows.
- **Payoff:** a vertical line of text and a small red seal, then a few birds or a boat drift slowly.
- **Tech:** Canvas with noise-displaced shapes in multiply mode, brush line with changing width.
- **Watch out:** at most one accent colour, and nothing moves fast.

### Ink doodle
- **Frame:** thick wobbly ink lines, flat single-colour ground, a sign with the topic.
- **Build:** a stick figure does one exaggerated job and it escalates: paper balls fly, the pile grows.
- **Payoff:** the figure throws its arms up, the mistake is crossed out in red.
- **Tech:** SVG, lines redrawn every 3-4 frames with slightly different points; figures at 12 fps.
- **Watch out:** the joke must work without sound.

### Desk collapse
- **Frame:** brown pencil sketch on beige paper, a figure at a desk between two growing piles.
- **Build:** more things land on top, the piles sway.
- **Payoff:** one cup too many, everything tips over and buries the desk, the figure keeps its straight face.
- **Tech:** matter.js with sketch images on the bodies, fixed seed, recorded frame by frame.
- **Watch out:** a pause of about half a second before the collapse makes the joke.

## Type and graphic design

### Split-flap
- **Frame:** a departure board fills the picture, amber letters on dark slats.
- **Build:** the lines settle from top to bottom, each letter flips through 4-8 wrong ones first.
- **Payoff:** the last line flips to green.
- **Tech:** two halves per letter with CSS 3D or Canvas, delay per column, one click sound per flip group.
- **Watch out:** fixed number of columns, also for the empty lines.

### Type slam
- **Frame:** one or two words, as large as the picture.
- **Build:** a quiet word in normal size, behind it the loud one already looms, blurred.
- **Payoff:** the loud word slams in, stretched over the full height, then the ground colour fills up from below and turns the contrast around.
- **Tech:** SVG text as paths, scaled on one axis only; 4-6 frames for the slam, a shake of 2-3 frames.
- **Watch out:** heavy condensed font, not a normal one pulled apart. Colour flips fewer than three times per second.

### Swiss grid
- **Frame:** off-white, thin grid, tight black grotesque, one red.
- **Build:** red fields jump along the grid lines from cell to cell and push the words into a new order.
- **Payoff:** the words stand in the right order and make the sentence, the last red field shrinks to a dot.
- **Tech:** SVG, positions only on whole grid cells, short moves with a hard ease-out and motion blur.
- **Watch out:** a field and a word must never be half in a cell at rest.

### UI assembly
- **Frame:** the empty wireframe of an app or website, only panels, no text.
- **Build:** panels slide into place, then single letters fall or fly in and sort themselves into words.
- **Payoff:** a soft light goes on behind the page, buttons get their colour, the cursor blinks.
- **Tech:** DOM, text split into letters with a seeded scatter position and a spring to the target.
- **Watch out:** scatter only the headline and buttons. Use the project's own colours, not the usual purple gradient.

## Mood and story

### Before / after
- **Frame:** the same page or picture twice, one above the other, same crop, a divider with a handle.
- **Build:** the divider first moves back a little, then sweeps across the picture and uncovers the new version.
- **Payoff:** the old version is gone, the new one moves for the first time (button, hover, detail).
- **Tech:** two layers and one clip mask driven by a single value.
- **Watch out:** a fair comparison with the same content on both sides. Label both sides until the sweep starts.

### Iceberg
- **Frame:** a small tip above the water with the visible result, dark blue depth below.
- **Build:** the camera sinks or pulls back, the huge lower part comes into view, labels light up on the way down.
- **Payoff:** the whole iceberg in one picture, the tip suddenly tiny.
- **Tech:** Three.js low-poly body with fog under water, or two illustrated layers with a mask at the water line.
- **Watch out:** 3-4 labels, from harmless to painful.

### Agent swarm
- **Frame:** a loose grid of points, one in the middle, thin connections.
- **Build:** the middle sends out tasks, points turn from white to a green check in a random order.
- **Payoff:** all points are pulled to the centre and become the finished thing: page, picture, file.
- **Tech:** Canvas or Three.js; the points keep their identity and land on real positions in the result.
- **Watch out:** 15-25 points. Labels only while they work, not during the collapse.

### Deep time
- **Frame:** a black hole, a planet or a galaxy, very large and calm, a small number in the corner.
- **Build:** the disc rotates slowly, a star comes too close and is pulled into a bright thread; the number counts in millions of years.
- **Payoff:** the thread has merged with the disc, the number stops, silence.
- **Tech:** fragment shader (bent light around a dark centre, noise streaks in the disc) or stacked rings with additive blending.
- **Watch out:** say on screen when it is an illustration and not a simulation.

### Neon silhouette
- **Frame:** a dark figure in front of a window, city and evening sky in violet, one warm lamp.
- **Build:** almost nothing: lights in the city go on, dust in the lamp beam, a clock runs.
- **Payoff:** the clock jumps to the decisive time, the lamp flickers or the eyes light up.
- **Tech:** SVG or Canvas layers with slight parallax, light beam in screen mode.
- **Watch out:** the figure needs a clear outline against the brightest part of the sky.

## Turn a recipe into a prompt

```text
Recipe: Contour climb (shot-recipes.md)
Message: first 10,000 plays
Data: 0 -> 10,000 in 14 steps, data.json
Length: 4 s, 9:16, 30 fps - build 2.4 s, payoff 0.4 s, hold 1.2 s
Look: sand and rust red, soft side light
Sound: rising wind, one flap of the flag at the payoff
```

Several recipes in one video: keep font, accent colour and light the same in all of them, cut on the motion, and don't use two number recipes in a row.

---
Written for this repo; own wording and own timings. The recipe names are generic design terms.
License: CC-BY-NC-SA-4.0 — © HCvCH, https://github.com/HCvCH/claude-auto-kit (see NOTICE.md)
