# Techniques

One entry per technique, in the order of the layers in `SKILL.md`. "Blender" names the `kit3d` function or the node to use. "Three.js" is the counterpart for browser scenes; class names change between versions, so check them against the docs of the installed version.

**What Cycles does by itself:** soft shadows, ambient occlusion, bounce light and reflections. Don't add a second, fake version on top. EEVEE and Three.js need them switched on or set up.

## Form (layers 1-4)

| Technique | Job | Blender | Three.js | Start values | Typical mistake |
|---|---|---|---|---|---|
| Displacement | smooth shapes become cliffs, dunes, mountains with a real outline | `k.terrain` + `k.fbm`, `k.ridge`; for objects a Displace modifier on a dense mesh | displace vertices once on the CPU, or `displacementMap` on a dense plane | big shape first, then 15-20 % of its height as detail | one noise size only, which gives even bumps instead of a landscape |
| Fractal tree | trunk splits into branches, branches into twigs | `k.tree(depth=4)` | generate once, then instance | 3-4 children, each 60-80 % as long as its parent | all trees from one seed; use 3-5 sources |
| Alpha mask (leaf cards) | leaves, needles, ferns cut out of simple planes | `k.mat_leaf(shape="leaf" / "needles" / "fern")` | `alphaTest` (not `transparent`), double-sided | V-shaped card pairs, slightly bent | flat cards that vanish edge-on; black specks from too few transparent bounces (`k.setup` sets 64) |
| Instancing | a few sources, thousands of copies | `k.source` + `k.scatter` | `InstancedMesh` | 3-5 sources per plant, size 0.7-1.2, random turn | real copies, which fill the memory |
| Poisson-disk sampling | random but evenly spaced, nothing overlaps | `k.scatter(distance=…)` | Poisson points on the CPU, then instance | distance = crown or tuft width | pure random, which gives clumps and holes in the wrong places |
| Level of detail | near trees detailed, far trees simple | `k.conifer(lod=1)`, separate `area` per ring | `LOD` or separate instance groups | switch where a tree is under about 80 px high | the change is visible as a line; hide it with haze or a ridge, and match the colours |
| Bevel | edges catch a highlight | `k.bevel` | bevel in the model | 0.5-2 cm on furniture and doors, 2-5 cm on masonry | razor-sharp edges, the quickest sign of CGI |

## Surface (layers 5-7)

| Technique | Job | Blender | Three.js | Start values | Typical mistake |
|---|---|---|---|---|---|
| Procedural noise / texture | flat colour becomes sand, stains, moss, grain, without image files | `k.mat_surface`, `N.noise`; multiply the base colour by noise | `onBeforeCompile` or node materials; or bake to a texture | world scale about 4, plus a second layer 5-7 times finer | one scale; the same pattern on every object |
| Normal / bump mapping | cracks, joints, weave, wood grain | `N.bump` (height), Normal Map node for image maps | `normalMap`, `bumpMap` | strength 0.3-0.6, distance in real metres | used to fake big shapes; too strong; judged before roughness exists |
| Texture splatting | two or more materials on one surface, mixed by a mask | `k.mat_terrain` (slope, height, wetness) | blend in the shader by normal and height | break every mask edge with noise | random patches; moss belongs on top and in damp spots |
| Roughness map | separates chrome from rust, wet from dry | `rough=(low, high)`; for puddles mix 0.7 → 0.05 by a wet mask | `roughnessMap` | see layer 7 | one value for the whole object |
| Edge wear | paint chipped at corners, bright worn metal | `wear=0.3-0.9` (Bevel node), real chips on the hero | baked mask | thin, broken by noise | an even outline around every edge |
| Subsurface scattering / translucency | light shines through leaves, petals, flags, lamp glass, ice, skin | thin things: `translucency` in `k.mat_leaf`; solid things: Subsurface Weight 0.2-1, radius in real size | `transmission` + `thickness`, or a cheap back-light term | needs light from behind | front light only, so nothing glows; a view-angle glow trick instead of a light inside the lamp |

## Light (layer 8)

| Technique | Job | Blender | Three.js | Start values | Typical mistake |
|---|---|---|---|---|---|
| Soft directional shadows | weight: objects stand on the ground | `softness` in `k.sky` (sun angle) | directional light with a filtered shadow map, tight shadow camera | 0.5° clear sun, 2-5° hazy, larger area lights indoors | shadow far away from the object's foot; pure black shadows |
| Ambient occlusion | dark contact lines in gaps and corners | free in Cycles; raytracing in EEVEE | an AO pass, or baked `aoMap` | short radius, subtle | grey dirt halos around everything |
| Global illumination | light bounces, colours spill, shadows aren't dead | free in Cycles; raytracing in EEVEE | baked lightmaps, light probes, environment map | | replacing it with a strong flat ambient light |
| Fresnel rim light | a bright line separates a dark subject from a dark ground | a real light behind the subject; for stylised looks Layer Weight into emission | rim term (1 - N·V)^3 | narrow, in the sky or lamp colour | the same rim all around, with no light that explains it |
| Light shafts (god rays) | sun through leaves, windows, dust | `k.fog_box` in the beam + sun or spot | volumetric pass or additive cones | density 0.005-0.03 | fog everywhere, so the shaft disappears |

## Water (layer 9)

| Technique | Job | Blender | Three.js | Start values | Typical mistake |
|---|---|---|---|---|---|
| Planar reflection | the scene appears a second time in the water | free in Cycles (`k.mat_water`, roughness 0.04) | `Reflector` or `Water` add-on | low camera shows more reflection | a perfect mirror, or light-blue paint |
| Animated normals | the surface moves | `speed` in `k.mat_water` | scroll two normal maps in different directions | two wave sizes, the small one faster | one direction, which looks like a conveyor belt |
| Flow map distortion | water streams along the fall or around rocks | `k.mat_flow` on a sheet with UVs, v = 1 at the top | scroll UVs along a flow texture | faster in the middle, slower at the edge | flow that ignores the shape of the rock |
| Turbulence texture | the fall splits into strands with gaps | `strands`, `density` in `k.mat_flow`; two sheets, one behind the other | stretched noise as alpha | stretched about 1:10 along the flow | one closed white sheet with straight sides |
| Foam | broken white line where water meets land | `foam=0.2-0.5` in `k.mat_water` | depth difference to the ground | uneven width | an even white border |
| Water caustics | dancing net of light on shallow ground | `k.add_caustics(material, level)` + `clear` over 0.6 | animated Voronoi or texture, only below the water line | strength 0.2-0.5, down to 2-3 m | above the water line, or in deep dark water |

## Air, particles, finish (layers 10-14)

| Technique | Job | Blender | Three.js | Start values | Typical mistake |
|---|---|---|---|---|---|
| Distance haze | far things turn pale, which gives scale | `haze=(start, depth)` in `k.finish` | `FogExp2`; amount = 1 - e^(-distance × density) | start just behind the hero, depth = distance to the horizon | grey fog; it takes the colour of the sky near the horizon |
| Volumetric fog | ground mist, steam at the waterfall | `k.fog_box(patchy=0.7)` | sprites or a volumetric pass | thin and low, 0.5-3 m | a box so large that the render crawls |
| Particle system | spray, rain, snow, dust, embers, fireflies | `k.particles` | `Points` or instanced quads | rain: stretch 25-40, velocity (0.5, 0, -9); fireflies: velocity near 0, wobble 0.4 | all particles the same size and speed |
| Emissive + bloom | windows, neon, lamps, flames glow | `k.mat_glow` + `k.lamp`, `bloom` in `k.finish` | emissive value above 1 + bloom pass with threshold 1 | bloom 0.2-0.5 | expecting bloom to light the wall; bloom on white walls |
| Filmic tone mapping (AgX, ACES) | bright areas keep detail | `view="AgX"` or `"ACES 2.0"` in `k.setup` | `toneMapping` = AgX or ACES Filmic | exposure -0.5 to +0.7 | the `Standard` view, which burns out lamps and sun; choosing colours before the view is set |
| Depth of field | eye goes to the subject, small things look small | `fstop` in `k.camera` | depth-of-field pass | f/2.8-5.6 for scenes, f/1.4-2 for miniatures | background unreadable, or the hero itself soft |
| Vignette and grain | takes off the digital edge | `k.finish` | final pass | 0.15-0.3 / 0.02-0.04 | visible as an effect |

## Words to use in a prompt

Say what should be visible, with the technique name: not "more realistic" but "roughness map on the pavement: puddles at 0.05, dry stone at 0.7" or "haze starting behind the tower, in the orange of the horizon". When the user says a scene looks fake, go through these in order: light, silhouette, sharp edges, roughness, haze, tone mapping. The cause is usually one of the first three.
