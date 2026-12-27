---
name: blender-3d
description: Layer-by-layer build plan for 3D scenes and 3D animations in Blender through BlenderMCP - blockout, displacement, scatter, materials, light, water, fog, particles, glow, motion, finish - with a check render after every step and tested Python building blocks. Use for any Blender still, render or 3D film, for making a 3D scene look realistic or finished, and as the look checklist for Three.js scenes. Also for German requests such as "bau mir eine 3D-Szene", "3D-Animation zu …", "mach die Szene realistischer".
---

# Blender 3D

"Make it realistic" is not an instruction. A finished-looking scene is a stack of layers, each with a name and a visible job. Build one **layer** at a time, render it, look at it, and only then start the next. A scene made in one go ends up as coloured blocks.

`scripts/kit3d.py` holds tested building blocks (Blender 5.1 and 5.3). `references/techniques.md` explains every technique: what it does, how to get it in Blender and in Three.js, start values, typical mistake. Read the entry before you use a technique for the first time in a project.

## Before the first layer

1. **Connection.** Call `get_addon_status` (or `get_scene_info` in older versions). No answer: ask the user to open Blender and start the server in the sidebar (`N` → BlenderMCP / MCP for Blender). A cloud session can't reach the user's Blender: then write the scene as one `.py` file the user runs in Blender.
2. **Save first.** If the open file contains work, save a copy before running any code. Each project gets its own folder with `steps/` and `out/`.
3. **Load the blocks** in `execute_blender_code`:

   ```python
   import sys, importlib; sys.path.insert(0, r"<folder of this skill>/scripts")
   import kit3d as k; importlib.reload(k)
   print(k.setup(engine="CYCLES", res=(1080, 1920), seconds=8))
   ```

   `device` in the answer should be `OPTIX` or `CUDA` on an NVIDIA card. `CPU` means the card isn't active in Preferences → System.
   For anything the blocks don't cover, write normal `bpy` code with the same helpers: `k.mesh`, `k.material` (returns material, node helper, Principled node), `k.drive` (animate a value by time), `k.join`, `k.export_glb`.
4. **Scene sheet.** Write it to `scene.md` and get one OK for all of it:

   ```text
   Subject: one hero, one sentence of story
   Look: photoreal | stylised (rounded shapes, clean colours) | low-poly | clay
   Shot: camera position, focal length, what is in front, middle and back
   Light: time of day, key colour against shadow colour, which lamps are lit
   Palette: 3-5 hex values, one of them the accent
   Motion: one camera move, what else moves
   Output: still or film, size, seconds, fps
   Layers skipped: … (and why)
   ```

The layers are the same for every look. Stylised scenes use rounder shapes, less noise and cleaner colours, but still get roughness, shadows, haze and tone mapping.

## Rules for the whole build

- **Gate after every layer.** `k.preview("05-detail", folder)` renders a small image and saves a `.blend` copy. Open the image and answer the layer's gate question honestly. Not passed: fix it now, at most three rounds, then name what is still weak. Compare with the image of the layer before; if you can't see a difference, the layer isn't done.
- **Shape before surface before light.** Later layers don't repair earlier ones. If the outline is boring at layer 3, go back to layer 3.
- **Small code steps.** One object group or one material per `execute_blender_code` call. Long calls time out and freeze Blender.
- **Real size.** One unit is one metre. Fog, shadows, depth of field and bevels only work at real scale.
- **Seeds everywhere**, so a change in one place doesn't reshuffle the rest.
- **Skip what the scene doesn't have.** No water, no water layer. Say which layers you skip.
- **Free first.** Poly Haven models, textures and HDRIs are CC0. Paid tools of the MCP server (`generate_3d`, `generate_image`, `generate_video`, `render_cloud`) only when the user asks for them.

## The layers

### 1. Camera and blockout

Boxes and cylinders for the big masses, plus the final camera (`k.camera`). 35 mm for scenes, 50-85 mm for objects, 24-28 mm for tight streets. Put something in the foreground, the hero in the middle, and something large and pale in the back.

**Gate:** does the picture read in grey, at thumbnail size, with the hero found in one second?

### 2. Form

Replace the blocks with real shapes. Landscape: `k.terrain` with a height function from `k.fbm` (soft) and `k.ridge` (sharp). Rocks: `k.rock`. Buildings and props: modelled parts, not one box with a texture. Outlines are geometry: a bump map never changes a silhouette.

**Gate:** is the outline irregular and believable, with no flat box edges or smooth hills left?

### 3. Scatter and nature

Build a few sources, then instance them: `k.conifer`, `k.tree` (fractal branching), `k.tuft`, `k.fern`, `k.rock` into a source collection, `k.source(...)` to hide it, `k.scatter(...)` to place it. Poisson-disk spacing keeps plants from overlapping, `slope` keeps them off cliffs, `patch` makes natural clumps. Detailed trees near the camera, `lod=1` cones far away, with the change hidden behind a ridge or haze. Limit `area` to what the camera sees.

**Gate:** no floating, no overlaps, no visible grid, no hard line between detailed and simple trees?

### 4. Hero detail

A second modelling pass on everything within a few metres of the camera: plain rails become twisted rope with knots, planks get chips and gaps, windows get frames, roofs get single tiles. `k.bevel` on every hard edge. Add two or three story props (a boat, a cat, a mug) that show someone lives here.

**Gate:** crop the image to the hero. Does it still look good at double size?

### 5. Base colour

One flat colour per surface from the palette, no texture yet. Check the values: hero against background needs a clear light-dark difference.

**Gate:** does the colour scheme work without any texture?

### 6. Texture

`k.mat_surface` for wood, metal, plaster and stone (use `stretch` for grain), `k.mat_terrain` for ground. Mix materials by logic: moss and snow on flat, upward-facing spots, wet dark rock near the water, dirt in corners. Bump or normal maps for cracks, joints and weave. Photo textures from Poly Haven where the camera gets very close; 1k-2k is enough unless it fills the frame.

**Gate:** no plain colour left near the camera, no visible repetition, texture size right for the object?

### 7. Surface response

How each surface takes light. Roughness first: dry stone 0.7-0.9, wet stone 0.05-0.2, painted wood 0.4-0.6, chrome 0.05-0.15, and always as a map with variation. Then edge wear (`wear`), metal, glass, and light passing through leaves, petals, fabric, wax, skin or ice. A bump map without a roughness map looks like wet plastic, so judge layers 6 and 7 only once both are in.

**Gate:** can you tell the materials apart by their highlights alone?

### 8. Light

The biggest single jump in quality, so give it the most attempts. `k.sky(elevation, rotation, ...)` sets sky and a matching sun. A low sun (5-15°) from the side or behind gives long soft shadows, rim light and glowing leaves; noon light looks flat. Warm key against cool shadow, or the reverse. Then practical lamps in the scene, and a rim light where a dark hero sits on a dark ground. Render at least three setups small, put them side by side, pick one.

**Gate:** do objects sit on the ground, is there one clear light direction, is the hero the brightest or most contrasting spot?

### 9. Water

Four parts, all needed: a reflecting surface with animated waves (`k.mat_water`), flow along the fall or river (`k.mat_flow`), foam where water meets rock (`foam=0.3`), spray and mist where it hits (layer 11). Shallow clear water also gets `k.add_caustics` on the ground.

**Gate:** are the reflections broken up by waves, and is there no hard line where water touches land?

### 10. Air

`haze` in `k.finish` for distance: far things get paler and bluer, or take the colour of the sunset. `k.fog_box` only for ground mist and light shafts, as a small box, because real volume is slow and noisy. Light shafts need a dark background, a gap for the light (leaves, a window) and thin fog.

**Gate:** can you see at least three depth planes?

### 11. Particles and weather

`k.particles` for rain, snow, spray, dust, embers, falling leaves, fireflies. Rain also needs a wet ground, ripples and splashes, or it looks pasted on.

**Gate:** do the particles support the story without covering the hero?

### 12. Glow

`k.mat_glow` for the visible lamp, window or screen, and always `k.lamp` next to it: a glowing material plus bloom doesn't light the wall behind it, only a real light does. Match their colours. Keep the glow strength low enough that the lamp keeps some structure.

**Gate:** does the light fall on nearby surfaces and show up in reflections?

### 13. Motion (films)

One camera move per shot, slow, eased at both ends (`k.key(cam, "location", {1: …, 240: …})`). Then secondary motion: waves, flow, particles, leaves, a flickering lamp. Curves and timing from `motion-easing`, shot planning from "Cinematic 3D in code" in `motion-styles`.

**Gate:** check a strip of 8 frames. Nothing pops, slides through the ground or jumps at the loop point?

### 14. Finish

`k.finish(...)`: haze → bloom → vignette → grain, then the view transform as the very last step. `AgX` is the safe default, `ACES 2.0` gives more contrast and saturation. Bloom only on things that really glow (threshold 1.0). Subtle: if you notice the vignette or grain, halve it.

**Gate:** put the first and last preview side by side. Highlights keep detail, blacks aren't crushed, nothing looks like a filter?

### 15. Final check and render

1. Test render: one frame at full size, plus frames from the start, middle and end of a film. Look at 100 % for fireflies, noise, flicker, holes and floating parts.
2. Tell the user the estimated render time (seconds per frame × frames) before a film render and wait for the OK.
3. Render a film as a PNG sequence, never straight to a video file, so a crash costs one frame. From a terminal, with Blender closed:

   ```text
   blender -b scene.blend -o //out/frames/f_#### -F PNG -x 1 -a
   ```

4. Join frames, sound and captions with `ffmpeg-media` and `sound-effects`; text and captions in Remotion.

**Variants are cheap now:** the same scene as golden hour, night or fog is one new `k.sky` call, switched-on lamps and a changed `haze_color`. Offer it once.

## How far to go

| Task | Layers |
|---|---|
| Single object or product shot | 1, 2, 4-8, 14, 15 with a plain studio ground and three area lights or an HDRI |
| Scene, still | all except 13 |
| Scene, film | all |
| Improve an existing scene | render it, run through all gates, start at the first one that fails |
| Three.js scene in the browser | same order with the Three.js column in `references/techniques.md`; the gates stay the same |

## 8 GB graphics memory

- Close or unload ComfyUI and VoiceStudio first (`local-media-tools`, section 5).
- Out of memory: textures to 1k-2k, fewer source trees, smaller scatter `area`, `use_persistent_data = False`. Instances cost almost nothing, separate copies do.
- 128-256 samples with denoising are enough for most films. Many small lamps and volumes need more.
- EEVEE (`k.setup(engine="BLENDER_EEVEE")`) renders much faster and suits stylised films. The Bevel and Ambient Occlusion tricks (`wear`, `foam`) and `add_caustics` are only tested in Cycles; check them before relying on them.

## Optional tools

| Need | Tool | Note |
|---|---|---|
| Mesh from a photo | TripoSG (MIT, from 8 GB VRAM) or TripoSR (MIT, about 6 GB) | good for props in the middle distance; clean up and re-texture. TripoSG's bundled background remover is non-commercial, so cut the photo out with another tool |
| Mesh from a photo, Hunyuan3D | not in the EU, UK or South Korea | its licence excludes these regions, results included |
| Skeleton for a character | Rigify (built in), or UniRig (MIT, at least 8 GB VRAM) | |
| Place from photos | MapAnything, only the `map-anything-apache` weights | the default weights are non-commercial; gives a rough scan, use it as a blockout |
| Deeper Blender skills (rigging, retopology, export checks) | plugin `EL4CTEO/blender-skills` (MIT, Blender 5.2+) | suggest it if a task goes beyond this plan, install only after a yes |

Known characters, brands and logos stay out of anything that gets published.

---
Written for this repo; no third-party text copied. Technique names are generic graphics terms.
License: CC-BY-NC-SA-4.0 — © HCvCH, https://github.com/HCvCH/claude-auto-kit (see NOTICE.md)
