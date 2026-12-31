---
name: animation-video-studio
description: Produce original animated explainer and story videos from a topic, using 2D illustration, layered 2.5D, integrated Blender 2.5D, or code-driven Three.js/WebGL 3D. Use for new educational shorts, narrative animation, mechanism demos, visual explanations, and revisions of these videos.
---

# Animation Video Studio

Deliver a complete playable video, not merely a storyboard, HTML page, or disconnected preview clips, when the user asks to make a video. Choose the available rendering computer and toolchain; do not promise unsupported render engines, model tiers, voices, or exact visual quality. This portable skill supplies independently authored code and production methods, not a paid rendering service.

## Choose one mode

| ID | Mode | Choose for | Read |
|---|---|---|---|
| 01 | 2D minh họa | simple comparisons, diagrams, quick daily explainers | [2D](references/01-2d.md) |
| 02 | 2.5D ghép lớp | rich 3D scenery with flat animated characters, maps, overlays | [Layered](references/02-layered.md) |
| 03 | 2.5D Blender tích hợp | mechanisms, real occlusion, cutaways, objects/character sharing lighting and camera | [Blender](references/03-blender.md) |
| 04 | 3D bằng code (Three.js/WebGL) | character acting, everyday stories, dynamic perspectives and repeatable 3D shots | [WebGL](references/04-webgl.md) |

When user picks a mode, use it. Otherwise choose what best conveys the explanation; mode 04 suits action-led stories, 03 suits intricate mechanics. Do not silently relabel a layered composite as integrated 2.5D.

## Production flow

1. Get topic, audience, language, style, brand and approved voice if specified; default to the user's language and vertical 9:16, 720×1280, 30 fps, no forced length cap. Preserve established characters and identity when authorized. Ask only for truly missing choices that materially affect the work.
2. Verify facts from reputable sources, especially technical, health and current-event claims. Build a chain of problem → attempt → discovery → demonstration → payoff. Open with a surprising action or question within 2–3 seconds. Every explainer should feature at least one concrete equivalent demonstration; a funny example is useful only when it clarifies the mechanism.
3. Write beats with spoken lines and visible action; actor should do something, not stand next to paragraphs. Read [storytelling and captions](references/storytelling.md). Keep a recurring curious narrator if requested; no generic intro before the hook. For looping clips match both final words and first words and final/first visual composition; avoid a disconnected goodbye at the seam.
4. Render or obtain authorized narration first. Measure actual WAVs, then time each shot; don't cut narration to arbitrary seconds. Read [audio and timing](references/audio.md). Do not impersonate unconsenting speakers. Music, if used, must be original or authorized; use the available Sound tool for original music by default. Keep voice foremost; action-specific sound effects over musical accents.
5. Build original environment and character assets with the selected mode. Run a short benchmark on the actual machine, inspect beginning/middle/end and moving parts before full render. Never deliver a smoke test as the final video. Use deterministic frame indices, atomic writes, and incremental checkpoints; keep separate project and output locations.
6. Assemble all frames and approved audio into H.264/AAC MP4, yuv420p, faststart. Use [scripts/mux.py](scripts/mux.py) for numbered PNGs, or an equivalent encoder. Check duration, frame count, lack of missing/black frames, full decoding, speech and timing, subtitle overlap, loop seam, and key mechanism accuracy. See [QC](references/quality-control.md).
7. Send final full MP4, and source archive if requested or useful for later revisions. Report actual render time separately from research, voice, setup and encoding. State limitations rather than claiming unavailable tools worked.

## Reusable materials

- scripts/render_2d.py, scripts/render_blender.py, scripts/make_sprite.py: runnable small generic starters; sample outputs are technical smoke previews, not finished episodes.
- assets/webgl: reusable actual production implementation with 9 scenes, original jointed character, camera, deterministic rendering, sample timing (silent until an authorized mix is supplied). New topics require new story and scene logic, not changing the title alone.
- assets/production-examples: code-only excerpts from two more developed episodes. Consult as design patterns; they require generated scene assets, new authorized narration, and adaptation. No third-party repo artwork, audio, credentials, personal paths, or downloaded voice models included.
- scripts/tts_vietnamese.py and scripts/build_timeline.py: optional approved Vietnamese TTS and measured narration timeline.

Read only the selected mode's reference first. For a new Dot, run preflight smoke tests locally or on its authorized cloud machine before estimating final render time. If dependencies are unavailable, explain the blocker and use a permitted fallback after informing the user; never pretend mode 03 or 04 was rendered if it wasn't.
