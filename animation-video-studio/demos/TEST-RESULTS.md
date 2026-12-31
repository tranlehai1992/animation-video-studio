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
