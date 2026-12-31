# 02 · Hoạt hình 2.5D ghép lớp
Create shaded 3D backgrounds, project anchor points to pixel coordinates, overlay 2D characters, props, graphics, and captions. Use depth/scale, perspective-aware ground contact shadows and parallax. Do not imply genuine inter-object shadows when compositing. Use separate camera plates for each major angle; avoid scaling a flat actor through a foreground occluder without a matte.
```sh
blender -b -t 4 -P scripts/render_blender.py -- --mode background --out work/bg --width 720 --height 1280
python3 scripts/render_2d.py --bg work/bg/000000.png --out work/frames --frames 60
python3 scripts/mux.py work/frames work/demo.mp4 --silent-preview
```
The production example assets/production-examples/layered has original mesh/material construction, world_to_camera_view anchors, character rig, compositing and effect timing; use as reference for more complex backgrounds. Its educational light/sound example is decorative and not instructions to build pyrotechnics. Replace old plot and art as appropriate. For an actual final, render all shots and use authorized audio. 
