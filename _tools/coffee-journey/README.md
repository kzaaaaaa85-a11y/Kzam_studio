# Coffee journey (Blender, 1080x1920, 22 s, 24 fps)

Hook: a brown bean flips to green ("coffee is not brown, it starts green"), then one continuous shot down a miniature coffee line: green beans, roasting, cooling, grinding, filling, sealing, hero bag.

Run everything from this folder:

1. `python3 label.py` draws the bag label (`label.png`). Change the brand name here.
2. `python scene.py` (Python 3.13 with `bpy==5.3.1`) builds `coffee.blend`.
   Then `python hook.py` builds `hook.blend`, the 56-frame opening shot.
3. Render both with `../blender-colab/blender_render.ipynb` on a free Colab GPU.
4. `./finish.sh hook.mp4 main.mp4 out.mp4` adds the Arabic captions and the original soundtrack.

For a draft without a GPU, set 50% resolution and 10 samples: about 9 s per frame on 4 cores.
