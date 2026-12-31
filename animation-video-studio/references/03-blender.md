# 03 · Hoạt hình 2.5D Blender tích hợp
Use a transparent 2D sprite plane inside a 3D set, with camera movement, 3D props, depth, authentic light and shadow. Rig/set alpha material so transparent pixels do not cast solid rectangular shadow. Place actor's feet at ground origin with fixed crop; use consistent alpha sprite sequences for timed acting. Model visible mechanism and cutaways in 3D. 
```sh
mkdir -p work
python3 scripts/make_sprite.py work/actor.png
blender -b -t 4 -P scripts/render_blender.py -- --mode integrated --sprite work/actor.png --out work/frames --frames 30 --width 360 --height 640 --samples 8
python3 scripts/mux.py work/frames work/demo.mp4 --silent-preview
```
The starter has a static 2D pose in a moving 3D camera, ball and lighting. For finished storytelling, animate sprite pose/texture with dialogue, props with actor, camera independently; use assets/production-examples/blender for actual clock cutaway gears, temporal sprite sampling, perspective anchor and rendering logic. No source code or original assets from the external unlicensed repo are bundled. 
Benchmark 30–60 representative native frames. CPU Cycles with modest sample count plus denoising can work; GPU if available. Estimate actual runtime based on benchmark, disk usage and scene complexity. Prefer native 30 fps for fast moving machinery. If rendering 15 native then interpolating, check teeth/occlusion at intermediate frames, use held frames or render native if optical flow warps geometry. Do not interpolate across cuts. Checkpoint scene parameters and output frames.

Compatibility: some distro Blender builds (including a tested 4.3.2 build) omit OpenImageDenoise. The runnable starter defaults to no denoising; raise samples, or use a build with OIDN and add --denoise. Don't retry a renderer that explicitly lacks denoising without changing the setting. Use --python-exit-code 1 in automation and validate actual file outputs because Blender may otherwise exit 0 after a Python exception.
