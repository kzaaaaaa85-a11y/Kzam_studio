# Burger journey (Blender, 1080x1920, 22.5 s, 24 fps)

One burger rides the belt and is built layer by layer: toaster, grill, cheese, vegetables, sauce, top bun, hero shot.
Hook: "the name burger is not American, it comes from Germany" (the city of Hamburg); the burger bursts into layers.

`scene.py` loads its helpers and set from `../coffee-journey/scene.py`, so keep the two folders together. The food
builders (`bun_top`, `patty`, `cheese`, `lettuce`, `tomatoes`, `full()`...) can be reused: exec `scene.py` with `KIT_ONLY = True`.

1. `python scene.py` then `python hook.py` (Python 3.13, `bpy==5.3.1`) build `burger.blend` and `hook.blend`.
2. Render both with `../blender-colab/`.
3. `./finish.sh hook.mp4 main.mp4 out.mp4` adds captions and the original soundtrack.
