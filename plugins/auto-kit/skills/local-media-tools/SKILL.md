---
name: local-media-tools
description: Uses the image, voice and video tools installed on the user's own PC - ComfyUI with Z-Image Turbo through comfy-mcp (images), VoiceStudio (voice-over), video-use (cutting spoken footage), Claude Animation Base (painted 2D cartoons), Archify (diagrams), LocalBG (background removal). Use whenever a project needs a generated image, a voice-over or narration, a cut of raw footage or a hand-painted cartoon, or when the user asks for a ready prompt for one of these. Also for German requests such as "mach mir ein Voiceover", "erstell ein Bild", "Sprecherstimme", "Prompt für ein Bild".
---

# Local Media Tools

What runs locally, how to check it, how to call it, and what to do when it isn't there. `video-pipeline` decides which assets a video needs; this skill makes them.

## 1. Check first, then choose the mode

Check only the tools the job needs. Do it once, at the start, and say the result in one line.

| Need | Tool | Check | If missing |
|---|---|---|---|
| Image | ComfyUI + Z-Image Turbo | comfy-mcp `server_info` reports ComfyUI running on `127.0.0.1:8188` | ask the user to start it (`run_nvidia_gpu.bat` in the ComfyUI portable folder); else prompt mode |
| Voice-over | VoiceStudio | `voicestudio status`; if the command is unknown, `curl http://localhost:3900/profiles` | ask the user to open VoiceStudio; else ElevenLabs connector (credits, ask first); else prompt mode |
| Cut spoken footage | video-use | skill folder `~/.claude/skills/video-use` exists | `ffmpeg-media` + a local Whisper transcript |
| Painted 2D cartoon | Claude Animation Base | folder `~/Projects/ClaudeAnimationBase` exists | Remotion (`remotion-motion-graphics`) |
| 3D scene or 3D film | Blender + BlenderMCP | `get_addon_status` or `get_scene_info` answers | ask the user to open Blender and start the server (`N` sidebar); then follow `blender-3d` |
| Diagram | Archify | skill `archify` is listed | `diagram-design` or SVG |
| Cut-out (transparent PNG) | LocalBG | app installed; ask the user | ask the user for a cut-out, or design without one |

Two modes:

- **Do it** (default): the tool runs, so generate the asset yourself, look at or probe the result, and put it in the project.
- **Prompt mode**: the tool isn't reachable (cloud session, other computer, app closed) or the user asks for the prompt. Give a finished, copy-ready prompt per asset with the settings from the sections below and the file name to save it under. Continue with everything that doesn't depend on the asset; never stall.

A cloud session can't reach programs on the user's PC. Say so once and use prompt mode.

## 2. Images — ComfyUI, Z-Image Turbo

License Apache-2.0, fine for monetized videos. Settings that work on 8 GB VRAM:

| Setting | Value |
|---|---|
| Diffusion model | `z_image_turbo_int8_convrot.safetensors` |
| Text encoder | `qwen_3_4b_fp8_mixed.safetensors` |
| VAE | `ae.safetensors` |
| Steps / cfg | 8 / 1.0 |
| Sampler / scheduler / shift | `res_multistep` / `simple` / 3 |
| Size | 1024x1024; for 9:16 use 768x1344, for 16:9 use 1344x768, then upscale or crop in the edit |

1. Reuse the saved workflow `~/AI/z_image_turbo_8gb.json` if it exists: `list_workflow_slots`, set prompt, size and seed with `set_workflow_slot`, then `run_workflow`. Otherwise build it from the table and save it there.
2. Don't use `generate_image` or a fresh template without checking its model files: the stock template expects the full-size models and would need about 19 GB of downloads.
3. **Change the seed for every image.** Same seed and prompt give the same picture.
4. Copy the results into the project with `fetch_outputs`, open each one and check hands, faces, text and leftovers before using it.
5. Partner models cost credits: never use `partner_generate` or set `confirm_spend` unless the user asks for it by name. Never download models without asking.

Prompt recipe: subject and action, setting, camera (shot size, lens), light, style, mood, in full English sentences. At cfg 1.0 a negative prompt has no effect, so describe what should be there. Put the series' style sheet sentence, word for word, in every prompt. Leave free space where captions go. No third-party characters or logos.

Z-Image Turbo makes stills. For movement use parallax and slow push-ins in Remotion. Real generated video clips need a video model; for those, write the prompts with `ai-video-prompts`.

## 3. Voice-over — VoiceStudio

Runs offline and costs nothing. Speech needs a saved voice, so make one the first time and reuse it for the whole series.

```text
voicestudio voices list
voicestudio voices describe "male, middle-aged, low pitch, american accent"
voicestudio voices design --name narrator --description "male, middle-aged, low pitch, american accent"
voicestudio speak --voice narrator --language en --text-file script.txt -o audio/voiceover.wav
```

- Not on PATH (possible with the Microsoft Store version): open the app and use its local API, which needs no key on the same PC. `GET http://localhost:3900/profiles` lists the voices, and `POST http://localhost:3900/generate` with the form fields `text`, `profile_id`, `language` and `speed` returns the WAV. Send the script with `curl --form-string`, not `-F`.
- Generate one file per paragraph or scene, so a changed line doesn't mean a new take of everything. Keep voice, speed and seed the same across files.
- Pauses and stress inside the text: `[pause 800ms]`, `[slow]…[/slow]`, `[emphasis]…[/emphasis]`.
- First let the user hear one or two sentences and wait for the OK on the voice, then render the rest.
- Check every file: length with `ffprobe`, then `voicestudio transcribe audio/voiceover.wav --format srt -o audio/voiceover.srt` and compare it with the script. Wrong or missing words mean a new take.
- Clone a voice only if it is the user's own or the user has that person's permission.
- Fallback: the ElevenLabs connector. It spends credits, so ask once before the first generation.

The script goes through `humanizer` before it is spoken. Write numbers and abbreviations the way they are said. About 150 English words are one minute.

## 4. Cutting and cartoons

- **video-use**: raw footage in which someone talks. Follow its own SKILL.md; it proposes a cut and waits for the OK. Transcription runs through ElevenLabs and spends credits, so say so before the first run and test with a short clip. Its key is in the tool's own `.env`: never print, copy or commit it.
- **Claude Animation Base**: hand-painted 2D cartoon clips drawn in code. Read `ANIMATION_GUIDE.md` in its folder first, write `STORYBOARD.md`, wait for the OK, build a new scene file (leave `demo.js` alone), check contact sheets, then `node render.mjs --clip --out=out/<name>.mp4`. Needs Google Chrome and ffmpeg. The output is silent, and the look is never photorealistic.
- **DaVinci Resolve** is the user's manual editor. When they want to finish there, hand over separate files (clips, `voiceover.wav`, SFX, `.srt`) instead of one flattened video.

## 5. One GPU, one job at a time

ComfyUI, VoiceStudio, Blender and DaVinci share the graphics memory. On 8 GB:

1. Script first (no GPU).
2. All images in one batch, then comfy-mcp `free_memory`.
3. All voice-over files, then `voicestudio models loaded` and `voicestudio models unload <id>`, or close the app.
4. Render the video last.

If a step runs out of memory, free the other tool and retry once at a smaller size. Don't loop.

---
Written for this repo.
License: CC-BY-NC-SA-4.0 — © HCvCH, https://github.com/HCvCH/claude-auto-kit (see NOTICE.md)
