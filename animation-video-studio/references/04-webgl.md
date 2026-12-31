# 04 · Hoạt hình 3D bằng code (Three.js/WebGL)
True 3D with stylized rigged characters, detailed environment, actor expressions and prop manipulation, lighting/shadows, several viewpoints. The production example in assets/webgl is an original nine-scene wind chill video scene implementation. It includes buildActor, camera, sceneBase, geometric helpers, shadowing, actions and UI; edit the story and scene functions for other subjects. The recorded timeline is supplied for visual reference only; replace it with the new measured narration timeline. This is not an automated topic-to-video text substitution.
Use Node 22.17+ or 24+, Linux cloud with package Chromium or a compatible local Chrome. In assets/webgl:
```sh
npm ci --cache /tmp/animation-npm-cache --no-audit --no-fund
node render.cjs --limit=30 --out=work/smoke
node render.cjs --preview
node render.cjs --out=work/frames
```
Node dependencies pinned to prior working package lock; browser downloads can be unavailable. On Linux headless CPU use @sparticuz/chromium and ANGLE SwiftShader as provided. For a supported browser set CHROMIUM_PATH; check actual context after launch (WebGL2, renderer string), don't assume GPU. On Windows/macOS set CHROMIUM_PATH to installed Chrome binary and adapt browser flags as needed; package Chromium is Linux-targeted. No browser binary bundled.
Render strictly by frame via window.renderAt(frame) instead of screen recording or relying on real-time timers. Deterministic seeded scene construction, reset pose/visibility per frame; reseek screenshot comparison verifies order independence. Render 720x1280 native 30fps. Actor rig: parent hips/head/shoulders/elbows/wrists/feet and attach props to hands; use eased joint motion, look targets, blink, mouth shapes, stable ground contact; intentionally move cameras and maintain eyeline and direction. Use explicit lighting and shadows, background props for visual depth, not gratuitous motion.
The renderer accepts --out and --limit, resumes numbered PNGs; use separate output folders for each project and version. Use mux.py with correct path and fresh measured audio. For new projects fix all page errors, deterministic reseek mismatch, missing frames and caption overlap before delivery. No guarantee of performance on other environments: measure render time.
