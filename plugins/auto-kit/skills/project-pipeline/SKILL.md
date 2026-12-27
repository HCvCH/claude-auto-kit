---
name: project-pipeline
description: Step-by-step build pipeline for any new project. Use at the start of every new project, when the user says "new project", "start project", "/project-pipeline", or asks to build a website, landing page, dashboard, web app, game page, 3D scene, Blender render, 3D animation, motion video, script, bot or tool from scratch. Classifies the project as WEB, 3D, BLENDER, VIDEO and/or CODE, always runs the quality, test and process skills for that type, and offers the look-defining design skills as distinct style directions for the user to pick — so no single skill makes every project look the same. Orchestrates superpowers, ui-ux-pro-max, diagram-design, design-taste-frontend, impeccable, hallmark, DESIGN.md, GSAP, Emil Kowalski's motion skills, apple-design, playwright-cli, break-ui, web-design-guidelines, web-security-checklist, humanizer, img2threejs, blender-3d, the motion graphics skill and Remotion. Also routes to engineering process skills (Matt Pocock, Addy Osmani, karpathy-guidelines) and marketing skills when the project calls for them.
---

# Project Pipeline

You run new projects through fixed phases. The project type decides which skills are relevant (see "Skill bundles" below). Skills from bundles that don't match are not used: a website gets web skills, but no 3D model and no video; a Blender film gets no web tests.

Inside a matching bundle there are three modes:

- **always** — quality, testing and process skills. They catch problems but don't decide what the result looks like, so they run on every matching project.
- **choose** — look-defining skills (layout catalogs, themes, brand systems, signature aesthetics). Used every time, they would make every project look alike. So they are never applied by default: you offer them inside distinct style directions in Phase 1 and the user picks. Only the picked direction shapes the design.
- **if** — only when the condition in the table is true.

## Phase 0 — Classify (always)

If the brief is a Google Maps link or a local business, start with `maps-to-website` to collect the facts. If a needed tool or workflow is missing, check `workflow-stacks` and `claude-code-resources` before `find-skills`.

Read the user's request and any existing files. Classify the project as one or more of:

- **WEB** — website, landing page, dashboard, web app, browser game UI, any page with a UI
- **3D** — needs a 3D object or scene in the browser (always also WEB)
- **BLENDER** — 3D still, render or animation made in Blender (a film is also VIDEO; a model or scene exported for a web page is also WEB + 3D)
- **VIDEO** — motion graphic, TikTok/Reel, animated explainer, data video
- **CODE** — script, CLI, bot, backend/API without own UI, game logic outside the browser (e.g. Roblox/Luau)

A project can have several types (e.g. WEB + CODE for a web app with a separate API). The bundle is then the union.

For anything bigger than a single static page with a complete brief: before posting the plan, run superpowers `brainstorming` (keep it short — a few targeted questions, not an interview). A vague brief gets `interview-me`, a raw idea `idea-refine`, a request to stress-test a plan `grilling`, missing facts `research`; a big feature without a spec gets `spec-driven-development`, and an explicit quality bar `constraint-driven-development`. Manual flow skills (`grill-with-docs`, `to-spec`, `to-tickets`, `wayfinder`, `ask-matt`, `using-agent-skills`) are only for the user to start. Marketing projects start with `product-marketing` (see the table).

Then post the plan in this shape and wait for "ok" (or changes) before building:

```
Type: WEB
Phases: 1 Style → 2 DESIGN.md → 3 Build → 4 Motion → 5 Test → 6 Polish
Always: brainstorming · writing-plans · ui-ux-pro-max · design-taste-frontend · impeccable ·
        emil-design-eng · humanizer · animate · animation-performance · playwright-cli ·
        break-ui · web-design-guidelines · web-security-checklist · hallmark audit ·
        requesting-code-review · verification-before-completion
If: test-driven-development (has app logic) · diagram-design (no — one component) · GSAP (rich motion picked)
Choose in Phase 1: see the style directions below
Not in this project's bundles: img2threejs, motion graphics skill, Remotion
Tell user: /auto-kit:pick-ui-library, /auto-kit:review-animations

Style directions — pick one (or mix):
A) <named style> · layout: <hallmark macrostructure or own> · fonts · palette · motion: none/subtle/rich · look skills: <e.g. hallmark editorial genre>
B) <clearly different style> · … · look skills: <e.g. apple-design aesthetic>
C) <clearly different again> · … · look skills: <e.g. none — own direction from ui-ux-pro-max>
Model note: <say if this project would benefit from switching to Opus / high effort>
```

Build the "Always" and "If" lines by going through the "Skill bundles" table row by row. If the build has several steps or views, `writing-plans` writes the plan and `executing-plans` runs it.

If the user said not to ask, or is clearly away, pick the direction that fits the brief best, state it at the top, and continue.

## Phase 1 — Style (WEB, BLENDER, VIDEO)

Propose **three style directions** in the Phase 0 plan. They must differ in all of: named style (e.g. neo-brutalism, swiss, editorial, glassmorphism, bento grid, synthwave, claymorphism, wabi-sabi, Y2K, cyberpunk), page structure, font pairing, palette and motion level. Rules for variety:

- Build the options fresh for each brief from `ui-ux-pro-max` (styles, palettes, font pairings for the product type) and, for WEB, `hallmark`'s macrostructures and genres. Don't reach for the same favourite every time.
- Look at DESIGN.md files of sibling projects (`../*/DESIGN.md`) if they exist. No option may reuse the style, font pairing or palette of one of them unless the user asks for consistency.
- At most one option may be built around a single look-defining skill's signature aesthetic (hallmark theme, apple-design look, a getdesign brand). At least one option is your own direction.
- Never default to purple gradients or centered-hero + three-card grids.
- For style names, font pairings and libraries, use `design-references` as the shelf to pick from; posters, ads and social graphics also follow its section 4 rules.
- VIDEO: each direction names a real reference family (e.g. Kurzgesagt-style flat illustration, Apple keynote, Stripe illustration, Swiss poster, risograph print). The "dark tech" default (dark navy + grid + mono labels + neon glow) is not allowed as an option unless the user asks for it.
- BLENDER: the directions differ in look (photoreal, stylised, low-poly, clay), time of day, colour contrast and camera. The picked one goes into the scene sheet of `blender-3d`.

Each option names which "choose" skills it would use. After the user picks, define for the chosen direction: one font pairing, background color, one accent color, corner radius, shadow style, motion level. The look skills of the unpicked options are not applied. They may still be used as reviewers for objective problems (spacing, contrast, hierarchy), never to push their own aesthetic.

## Phase 2 — DESIGN.md (WEB)

If the project root has no DESIGN.md:
- If the picked direction is a real brand look (Linear, Stripe, Vercel, Notion, …), download it from `https://getdesign.md/<brand>/design-md` (fallback: GitHub VoltAgent/awesome-design-md).
- Otherwise write a short DESIGN.md yourself from the Phase 1 decisions (colors, type scale, spacing scale, radius, shadows, motion level, component rules, do's and don'ts).

All later UI work must follow DESIGN.md. DESIGN.md wins over any skill's default style.

## Phase 3 — Build (WEB, CODE)

If the user provides reference images or mockups, or wants a visual-first build, follow `image-to-code` section by section. 
WEB: Follow `design-taste-frontend` and `impeccable` for craft — hierarchy, spacing, typography quality, avoiding generic AI output — inside the picked direction and DESIGN.md, not instead of them. Use realistic copy, never lorem ipsum. Default stack: single index.html with vanilla JS for small things; Vite + React only when the project needs state across many views or the user asks for it. Charts: BKlit UI if it fits, Recharts as fallback.

Also load `emil-design-eng` for component-level polish (states, details, feel). When a library choice comes up (toasts, OTP, command menu, drag and drop, virtualization …), suggest the user runs `/auto-kit:pick-ui-library` (it only starts on explicit invocation). If the project uses shadcn/ui, tell the user they can connect the shadcn MCP so Claude reads the real component registry: `npx shadcn@latest mcp init --client claude` (a hint only, the user runs it in the project folder). Run every piece of visible copy through `humanizer` before it ships. `karpathy-guidelines` applies to every code change: think first, keep it simple, touch only what was asked, define a check.

WEB and CODE: for app logic (state, data handling, calculations, game rules — not pure layout), follow superpowers `test-driven-development`. On any bug, test failure or unexpected behavior, switch to `systematic-debugging` before proposing a fix. If the project has more than one component (frontend + API, bot + database …), draw the architecture with `diagram-design` before building and keep it in the README.

Further build skills, each only when its table condition is true: `incremental-implementation` (thin slices), `source-driven-development` (official docs), `api-and-interface-design` and `codebase-design` (interfaces and modules), `domain-modeling` (GLOSSARY.md, ADRs), `frontend-ui-engineering` (component craft inside DESIGN.md), `observability-and-instrumentation`, `prototype`, `wizard` (steps only the user can do), plus the manual `implement`, `implement-spec` and `improve-codebase-architecture`. Conversion pages also use the marketing page-copy skills (`copywriting`, `cro`, `signup`, `pricing` …), always followed by `humanizer`.

## Phase 4 — Motion (WEB)

Follow the motion level picked in Phase 1. "None" still covers basic feedback (hover, press, focus, loading, success/error). "Subtle" adds entrances and state changes. "Rich" adds scroll reveals and scroll-linked effects with GSAP + ScrollTrigger from cdnjs. Always respect `prefers-reduced-motion`. For each animation, follow `animate` (decides whether it should animate at all, curve, duration, interruption); exact curves, spring values and durations come from `motion-easing` and check it against `animation-performance`. For drag, swipe, sheets, springs and other gesture-driven UI, use `apple-design`'s motion physics — its visual aesthetic only if that direction was picked. Smooth scrolling → Lenis; ready animated React components → React Bits or 21st.dev, restyled to the picked direction (see `design-references`).

## Phase 5 — Test (WEB, 3D)

Use `playwright-cli`:
1. Open the page (local file or dev server).
2. Full-page screenshots at 375, 768 and 1440 px into `./screenshots`.
3. Review them yourself: overflow, overlap, tiny text, tap targets under 44px, broken line breaks, console errors.
4. Fix everything, re-screenshot, confirm.
5. Run `break-ui` on every component that shows data or text (long names, empty states, huge numbers, non-Latin text) and fix what breaks.
6. Run `web-design-guidelines` over the UI files and fix the findings.
7. Run `web-security-checklist` and fix every FAIL. A static page only needs its sections 1, 6 and 8 — that is the checklist's own rule, not a reason to skip it.
8. If the user asks for a full security review or audit, or the project has auth, payments or multi-user data: run `security-audit` (guidance mode for focused checks, full audit mode only when explicitly asked) on top of the checklist.
9. If the table says so, also run `security-and-hardening` (user input, auth, secrets), `accessibility-engineering` (WCAG audit), `browser-testing-with-devtools` (only with Chrome DevTools MCP) and `performance-optimization`; for SEO or tracking requirements the marketing SEO and measurement skills.

## Phase 6 — Polish (WEB, CODE)

WEB: Run impeccable's audit/polish pass and `hallmark audit` (its anti-pattern check, not its themes) over the finished UI and fix what they find — as long as the fix stays inside DESIGN.md. Run `find-animation-opportunities` and apply only clear wins that match the motion level. `review-animations` can only be started by the user — tell them to run `/auto-kit:review-animations` for a strict motion review.

WEB and CODE: get a structured review with superpowers `requesting-code-review` and fix what it finds. Then report a short before/after list. Optional on top, only if the table condition holds: `code-review-and-quality`, `code-review` (review since a commit against a spec), `doubt-driven-development`, `code-simplification`, `documentation-and-adrs`, and for the end `shipping-and-launch`, `ci-cd-and-automation`, `git-workflow-and-versioning` (only if the project uses git), `pr`. Manual: `retro`, `handoff`, `triage`.

## Phase 7 — 3D asset or scene (3D, BLENDER)

BLENDER, or any 3D scene that should look finished → load `blender-3d` and build layer by layer with its gates. It covers form, scatter, materials, light, water, fog, particles, glow, motion and finish, for Blender and as a checklist for Three.js. A film goes on to Phase 8 for sound, captions and the final file; a pure still ends here.

3D for a web page: if a reference image exists in the project, use `/img2threejs` to rebuild it as a procedural Three.js model. Works well for hard-surface objects, poorly for faces and characters — say so if the image is organic. Embed it with orbit controls and soft lighting, then run Phase 5 on the page. Without a reference image, or when a designed scene is wanted instead of a procedural one, build it in Spline and embed it (see `design-references`).

## Phase 8 — Video (VIDEO)

- Format and skill choice first → load `video-pipeline`: it picks the format (explainer, 3D explainer, data, map, breakdown, cartoon, story series, edits) and the skills for it, then hands back here.
- Cutting, reframing, captions, audio mix and compression → `ffmpeg-media`.
- Generated images, voice-over, cutting spoken footage or painted cartoons with the tools on the user's PC (ComfyUI, VoiceStudio, video-use, Claude Animation Base), or a ready prompt when they aren't reachable → `local-media-tools`.
- Prompts for AI video generators instead of code-rendered video → `ai-video-prompts`.
- Social, ad or marketing content around the video (hooks, captions, posting plan) → the marketing content and social skills (`social`, `video`, `ad-creative`).
- Sound effects — sourcing (local folder, earshot/real-sfx if installed, Openverse), choosing and placing on exact frames → `sound-effects`.
- The video's visual style (glass, pixel, paper-cut, CGI, isometric, physics, HUD and more, each with its render tech) → pick from `motion-styles` when offering the style directions. What happens in a single scene, a hook or a loop → its `references/shot-recipes.md`.
- Remotion build quality (eased springs, staggered entrances, grade/grain/vignette stack, render-and-look loop) → `remotion-motion-graphics`; curves, springs and timing for every move → `motion-easing`.
- Direction for every video — script, storyboard, timing, sound design → the motion graphics skill (Miftahul).
- Rendering in Remotion (default for data-driven or template videos: charts, bar races, swappable JSON data) → Remotion best practices skill.

Always: 9:16 1080x1920 unless told otherwise. Offer the Phase 1 style directions for the video's look too. Show a storyboard with second-by-second timings first and wait for OK before rendering. Only generated or royalty-free audio. Render to `./out/`. Run the script, on-screen text and caption through `humanizer` before rendering.

The final deliverable is ONE finished file (animation + burned-in captions + voice-over + SFX), not separate parts. If a voice-over exists, transcribe it for word timestamps and anchor every visual beat to a spoken phrase.

### 8a — Video design rules (always, before writing any scene code)

The web craft skills are not in the VIDEO bundle, but their anti-slop rules are. Load `design-taste-frontend` and apply its sections 4.2 (color), 4.4 (shape) and 9.A–9.G (AI tells) to every frame. A video is watched, not paused and read like an infographic. On top of that (a shot recipe the user picked may break the one rule it can't work without, see `motion-styles`):

- **Captions are the text layer.** Besides captions, at most ONE other text element on screen at a time (a single keyword, max 3 words). No sub-lines under headlines, no step/progress bars, no "STEP 1 ·" chips, no label on every object, no text on moving elements (max one short token, e.g. "IP").
- **One focal point per scene.** If two unrelated things compete for attention, cut one.
- **Banned default look:** dark navy + decorative grid, neon/outer glow and ripple rings, mono uppercase micro-labels, middle-dot (·) and arrow (→) chains, everything wrapped in a bordered rounded card, fake browser/app UI built from divs.
- **Objects are shapes, not cards.** Draw a laptop as a laptop (filled, flat or dimensional), not an icon inside a rounded box.
- **Icons only from a library** (`@phosphor-icons/react`, filled or duotone weight). Never hand-written SVG icon paths.
- **Motion carries the attention, not text:** camera moves, scale, morphs, color changes, objects reacting. Every animation must show something the voice-over says.

### 8b — Still check (always, before the full render)

Render 8–10 stills at key moments (in Remotion: `npx remotion bundle` once, then `npx remotion still <bundle> …` per frame, so it doesn't rebundle every time), contact-sheet them, and check each against 8a: count text elements per frame (max 2 incl. captions), look for every banned pattern, check safe areas (nothing important in the top/bottom ~200 px except captions). Fix, re-check, then render.

## Skill bundles

One row per skill. "Bundles" = project types the skill is relevant for. "Mode": **always** = run it on every matching project; **choose** = only via a style direction the user picked in Phase 1; **if** = only when the condition is true.

| Skill | Phase | Bundles | Mode |
|---|---|---|---|
| brainstorming (superpowers) | 0 | WEB, 3D, BLENDER, VIDEO, CODE | always, except a single static page or small script with a complete brief |
| writing-plans + executing-plans (superpowers) | 0 → 3 | WEB, 3D, VIDEO, CODE | if the build has several steps or views (BLENDER uses the layers of `blender-3d` as its plan) |
| ui-ux-pro-max | 1 | WEB, 3D, VIDEO | always (source for the style directions) |
| design-references — style catalog, font pairings | 1 | WEB, 3D, VIDEO | choose |
| design-references — libraries, poster/ad rules | 1, 4, 7 | WEB, 3D, VIDEO | always as reference; poster/ad rules always for static graphics |
| hallmark — themes, genres, macrostructures | 1 | WEB, 3D | choose |
| hallmark audit | 6 | WEB, 3D | always |
| DESIGN.md — getdesign brand file | 2 | WEB, 3D | choose (own DESIGN.md is always written) |
| design-taste-frontend | 3 | WEB, 3D | always, inside DESIGN.md |
| design-taste-frontend — AI-tell rules (4.2, 4.4, 9) | 8a | VIDEO | always |
| video design rules + still check | 8a, 8b | VIDEO | always |
| impeccable | 3, 6 | WEB, 3D | always, inside DESIGN.md |
| emil-design-eng | 3 | WEB, 3D | always |
| pick-ui-library | 3 | WEB, 3D | if a library choice comes up — tell the user (manual only) |
| shadcn MCP (hint only) | 3 | WEB | if the project uses shadcn/ui — tell the user the setup command, never run it |
| test-driven-development (superpowers) | 3 | WEB, 3D, CODE | if there is app logic |
| systematic-debugging (superpowers) | any | WEB, 3D, BLENDER, VIDEO, CODE | if a bug occurs |
| diagram-design | 3 / docs | WEB, 3D, CODE | if more than one component, or a diagram is wanted on the page or in the README |
| humanizer | 3, 8, docs | WEB, 3D, VIDEO, CODE | always when text gets published |
| GSAP | 4 | WEB, 3D | if motion level "rich" or anything beyond CSS transitions |
| animate | 4 | WEB, 3D | always |
| apple-design — motion physics | 4 | WEB, 3D | if gesture-driven UI (drag, swipe, sheets, springs) |
| apple-design — visual aesthetic | 1, 6 | WEB, 3D | choose |
| animation-performance | 4 | WEB, 3D | always |
| playwright-cli | 5 | WEB, 3D | always |
| break-ui | 5 | WEB, 3D | always |
| web-design-guidelines | 5 | WEB, 3D | always |
| web-security-checklist | 5 | WEB, 3D; CODE with network, API keys, user data or hosting | always |
| security-audit | 5 | WEB, 3D, CODE | if a full security review/audit is asked for, or the project has auth, payments or multi-user data |
| find-animation-opportunities | 6 | WEB, 3D | always, within the picked motion level |
| review-animations | 6 | WEB, 3D | tell the user to run `/auto-kit:review-animations` (manual only) |
| improve-animations | 6 | WEB, 3D | if it's an existing project with a lot of motion code |
| requesting-code-review (superpowers) | 6 | WEB, 3D, CODE | always |
| verification-before-completion (superpowers) | end | WEB, 3D, BLENDER, VIDEO, CODE | always |
| i-have-adhd | any | WEB, 3D, VIDEO, CODE | manual only — the user turns it on with `/auto-kit:i-have-adhd` for action-first, numbered output |
| maps-to-website | 0 | WEB | if the brief is a Maps link or a local business |
| image-to-code | 3 | WEB, 3D | if reference images exist or a visual-first build is wanted |
| workflow-stacks | 0 | WEB, 3D, VIDEO, CODE | if the user asks for an automation, tool stack or a free replacement for a paid tool |
| claude-code-resources | any | WEB, 3D, VIDEO, CODE | if a Claude Code tool, guide or skill pack is asked for |
| find-skills | any | WEB, 3D, VIDEO, CODE | if a needed capability is not covered by any installed skill — present options with source and install count, install only after the user says yes |
| claude-md-audit | any | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:claude-md-audit` when Claude ignores rules or after a model upgrade |
| img2threejs | 7 | 3D | if a reference image exists |
| blender-3d | 7 | BLENDER; 3D; VIDEO with a 3D look | always for BLENDER; for 3D and VIDEO if a whole scene is built (its techniques and gates also apply in Three.js) |
| video-pipeline | 8 | VIDEO | always (format and skill router, runs before the storyboard) |
| ffmpeg-media | 8 | VIDEO | if footage or audio has to be cut, converted, captioned or mixed |
| ai-video-prompts | 8 | VIDEO | if the video is made with an AI video generator instead of code |
| sound-effects | 8 | VIDEO | if the video gets sound effects |
| motion-styles | 8 | VIDEO | choose |
| remotion-motion-graphics | 8 | VIDEO | if the video is built in Remotion |
| motion-easing | 4, 7, 8 | WEB, 3D, BLENDER, VIDEO | always (BLENDER: only films) |
| motion graphics skill (Miftahul) | 8 | VIDEO | always |
| local-media-tools | 3, 8 | WEB, 3D, VIDEO | if the project needs generated images, a voice-over, a cut of spoken footage or a painted cartoon |
| Remotion best practices | 8 | VIDEO | if the video is rendered with Remotion |
| karpathy-guidelines | 3 | WEB, 3D, CODE | always (think first, keep it simple, change only what was asked, define a check) |
| grilling | 0 | WEB, 3D, VIDEO, CODE | if the user wants a plan or idea stress-tested (otherwise brainstorming is enough) |
| grill-me — manual version of grilling | 0 | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:grill-me` |
| grill-with-docs | 0 | CODE, WEB | manual only — `/auto-kit:grill-with-docs` (plan interview that also writes GLOSSARY.md and ADRs) |
| interview-me | 0 | WEB, 3D, VIDEO, CODE | if the brief is vague and brainstorming's questions are not enough |
| idea-refine | 0 | WEB, 3D, VIDEO, CODE | if the input is a raw idea, not yet a brief |
| research | 0 | WEB, 3D, VIDEO, CODE | if facts must be gathered from primary sources and saved as a Markdown file |
| spec-driven-development | 0 | WEB, CODE | if the feature is big and no spec exists |
| to-spec | 0 | WEB, CODE | manual only — `/auto-kit:to-spec` (conversation → spec on the issue tracker) |
| to-tickets | 0 | WEB, CODE | manual only — `/auto-kit:to-tickets` (spec → tickets with blocking edges) |
| planning-and-task-breakdown | 0 | WEB, 3D, CODE | if a spec exists and tasks must be ordered, and writing-plans is not used |
| wayfinder | 0 | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:wayfinder` (work bigger than one session) |
| constraint-driven-development | 0 | WEB, CODE | if the user wants a written quality bar (CONSTRAINTS.md) or the agent keeps weakening checks |
| setup-matt-pocock-skills | 0 | CODE, WEB | manual only — run once per repo before to-spec, to-tickets, implement or triage |
| ask-matt | any | CODE, WEB | manual only — `/auto-kit:ask-matt` (router over Matt Pocock's flow skills) |
| using-agent-skills | any | CODE, WEB | manual only — `/auto-kit:using-agent-skills` (router over Addy Osmani's lifecycle skills) |
| prototype | 0, 3 | WEB, 3D, CODE | if a throwaway prototype can answer a design or logic question |
| incremental-implementation | 3 | WEB, 3D, CODE | if a change touches several files — thin, verifiable slices |
| implement / implement-spec | 3 | WEB, CODE | manual only — `/auto-kit:implement`, `/auto-kit:implement-spec` |
| source-driven-development | 3 | WEB, 3D, CODE | if the framework or API version matters — check against official docs |
| api-and-interface-design | 3 | WEB, CODE | if the project has an API or public module interface |
| codebase-design | 3 | WEB, CODE | if module interfaces are designed or code should be easier to test and navigate |
| domain-modeling | 3 | CODE, WEB | if the project needs a GLOSSARY.md or ADRs |
| frontend-ui-engineering | 3 | WEB, 3D | if a component-level engineering reference is wanted (accessible, responsive, no AI look) — inside DESIGN.md |
| context-engineering | any | WEB, 3D, VIDEO, CODE | if output quality drops or a session starts on a big codebase |
| writing-for-agents | any | WEB, 3D, VIDEO, CODE | if a skill, AGENTS.md or CLAUDE.md is created or edited |
| wizard | any | WEB, CODE | if a human must do steps the agent can't (credentials, dashboards) — generates a guided bash wizard |
| browser-testing-with-devtools | 5 | WEB, 3D | if Chrome DevTools MCP is connected (playwright-cli stays the default) |
| accessibility-engineering | 5 | WEB, 3D | if a WCAG audit or accessibility fix is asked for |
| security-and-hardening | 5 | WEB, 3D, CODE | if the project handles user input, auth or secrets — on top of web-security-checklist |
| performance-optimization | 5, 6 | WEB, 3D, CODE | if there is a performance requirement or the result is slow |
| observability-and-instrumentation | 3 | WEB, CODE | if the project runs in production and needs logs, metrics or tracing |
| code-review-and-quality | 6 | WEB, 3D, CODE | if a multi-axis review before merge is wanted, on top of requesting-code-review |
| code-review | 6 | WEB, 3D, CODE | if the user asks to review changes since a commit or branch against a spec |
| doubt-driven-development | 6 | WEB, CODE | if the user wants every non-trivial decision challenged in a fresh context |
| code-simplification | 6 | WEB, 3D, CODE | if working code is harder to read than it should be |
| improve-codebase-architecture | 6 | CODE, WEB | manual only — `/auto-kit:improve-codebase-architecture` |
| documentation-and-adrs | docs | WEB, 3D, CODE | if decisions or docs must be recorded, or docs drifted from the code |
| deprecation-and-migration | any | WEB, CODE | if an old system, API or feature is removed or migrated |
| git-workflow-and-versioning | any | WEB, CODE | if the project already uses git (see Rules) |
| ci-cd-and-automation | any | WEB, CODE | if a build or deploy pipeline is set up |
| shipping-and-launch | end | WEB, CODE | if the project goes to production |
| pr | end | WEB, CODE | if a pull request body is written |
| triage | any | CODE | manual only — `/auto-kit:triage` (issue and external PR backlog) |
| retro | end | WEB, CODE | manual only — `/auto-kit:retro` |
| handoff | any | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:handoff` (conversation → handoff document for another agent) |
| to-questionnaire | any | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:to-questionnaire` |
| teach | any | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:teach` |
| wait-what | any | WEB, 3D, VIDEO, CODE | manual only — `/auto-kit:wait-what` (re-explain the last message) |
| tdd (Matt Pocock), diagnosing-bugs (Matt Pocock), test-driven-development (Addy Osmani), debugging-and-error-recovery (Addy Osmani) | — | — | not in the kit: superpowers' `test-driven-development` and `systematic-debugging` cover them |
| marketing: product-marketing | 0 | WEB, VIDEO | if any marketing skill below is used — creates `.agents/product-marketing.md` first, the shared context the others read |
| marketing: page copy and conversion — copywriting, copy-editing, cro, signup, popups, onboarding, paywalls, pricing, offers, site-architecture, competitors, lead-magnets, free-tools | 3 | WEB | if the page exists to convert (landing, pricing, signup, comparison pages); copy still goes through `humanizer`; layout stays inside DESIGN.md |
| marketing: SEO — seo-audit, ai-seo, schema, programmatic-seo, link-building | 5, 6 | WEB | if the site should rank or be cited by AI answers |
| marketing: measurement — analytics, conversion-tracking, ab-testing, attribution | 6 | WEB | if tracking or tests are requested |
| marketing: content and social — social, content-strategy, video, image, ad-creative, ads | 8 | VIDEO, WEB | if the work is TikTok/Reel/social content, ads or marketing images (a video still goes through `video-pipeline`) |
| marketing: strategy and growth — marketing-plan, marketing-ideas, marketing-loops, marketing-council, marketing-psychology, launch, customer-research, competitor-profiling, reverse-engineer-marketing, directory-submissions, public-relations, co-marketing, influencer-marketing, community-marketing, events, referrals, churn-prevention | any | WEB, VIDEO, CODE | if the user asks for a marketing plan, launch or growth help |
| marketing: sales and outbound — cold-email, prospecting, emails, sms, revops, sales-enablement, aso | any | WEB, CODE | if the user asks for outbound, email/SMS flows, sales material or app-store optimization |

<!-- Maintained by the weekly automated task. Every new skill gets a row here (phase, bundles, mode) and is wired into that phase's text. A skill that imposes its own look (themes, brand styles, signature aesthetics) gets mode "choose"; quality, test and process skills get "always" or "if". -->

## Rules

- Checkpoint after Phase 0 always (that's where the user picks the style direction); after Phase 3 show the result (screenshot) before Motion/Test unless the user said to run straight through.
- Before saying anything is done, fixed or working: run superpowers `verification-before-completion` and check that every "always" skill and every true "if" skill was actually used.
- If a skill or tool is missing, say which one and continue with the best fallback — never stall. If no installed skill covers a need, `find-skills` may suggest one; install only with the user's yes.
- Skip superpowers' git skills (`using-git-worktrees`, `finishing-a-development-branch`) unless the project already uses git.
- superpowers, ui-ux-pro-max and diagram-design come from separate plugins installed on this machine; if one is missing, say so and continue.
- Keep narration minimal. At the end: what was built, where the files are, which style direction and look skills were used, and which skills ran.

License: CC-BY-NC-SA-4.0 — © HCvCH, https://github.com/HCvCH/claude-auto-kit (see NOTICE.md)
