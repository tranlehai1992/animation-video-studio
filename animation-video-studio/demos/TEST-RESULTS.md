# v1.0 verification
Technical smoke tests on a clean Linux cloud environment, 31 Dec 2026. These are visual tests, not polished episodes or narration samples.

| Mode | Actual output | Check |
|---|---|---|
| 01 | 30 PNG frames, 360×640, 30 fps | MP4 H.264 full decode PASS |
| 02 | one actual Blender 720×1280 shaded plate + 30 composited PNG frames, 360×640 | MP4 H.264 full decode PASS |
| 03 | 16 actual Cycles frames, alpha sprite in scene, 360×640 30 fps | MP4 H.264 full decode PASS; corrected ground contact |
| 04 | 30 actual WebGL2 frames, 720×1280, 30 fps | H.264 full decode PASS; deterministic reseek PASS; ~10.6s for browser capture incl initialization |

Python timeline tested with two artificial signal clips: 59 frames, exactly 94,400 PCM samples at 48 kHz. Test mux H.264/AAC, full decode PASS. No actual TTS model download/voice test was rerun for this package; previous production code used approved VietNeu preset. All demos intentionally silent. Model, voice and renderer availability may differ across accounts. Original full production codes are references rather than tested generic task executables.
Blender 4.3.2 tested; system build lacked OIDN; starter uses denoising off by default. Three.js 0.182.0 plus package-pinned Playwright/Chromium; actual WebGL2 ANGLE SwiftShader CPU.

## v1.1 verification (31 Dec 2026)
All seven shipped MP4s decoded successfully; earlier 01–04 visual source/demos retained. New local native-30fps samples and smoke commands executed:

| Mode | Frames | Dimensions | Runtime | Full decode |
|---|---:|---|---:|---|
| 01 | 30 | 360×640 @ 30/1 | 1.000s | PASS (silent) |
| 02 | 30 | 360×640 @ 30/1 | 1.000s | PASS (silent) |
| 03 | 16 | 360×640 @ 30/1 | 0.533s | PASS (silent) |
| 04 | 30 | 720×1280 @ 30/1 | 1.000s | PASS (silent) |
| 05 | 306 | 360×640 @ 30/1 | 10.200s | PASS (silent) |
| 06 | 249 | 360×640 @ 30/1 | 8.300s | PASS (silent) |
| 07 | 282 | 360×640 @ 30/1 | 9.400s | PASS (silent) |

New mode 05/06/07 smoke each produced 30 frames; full samples 306/249/282 native frames. New measured timeline tested on a 0.61-second artificial non-musical calibration fixture and a positive silent hold: 46 frames, 73,600 PCM samples. Cross-cut alarm and ambience mixer generated exact-duration stereo PCM. Final H.264/AAC render decoded successfully, repeated run reused both shot checkpoints, final missing-audio request correctly rejected. Test used synthetic calibration signal, not actual speech; no private audition, voice reference or music delivered. TTS adapter interface was compiled, not re-run with model downloads in the public package. Skill frontmatter validator passed.
