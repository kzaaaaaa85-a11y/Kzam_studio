# Candy shop orbit (Blender + Remotion)

`candy-shop-orbit.mp4`: 1080x1920, 30 fps, 11 s, loops. Front of the shop faces -Y.

```bash
cd _tools/candy-shop
python3.13 -m venv v && v/bin/pip install bpy==5.2.6 numpy
v/bin/python scene.py                       # builds candy-shop.blend (sign outlines are in text.json)
mkdir -p remotion/public/fr && cp ../fonts/Cairo.ttf remotion/public/
v/bin/python render.py remotion/public/fr 75 1-331   # Cycles, about 11 s a frame on 4 CPU cores
v/bin/python music.py                       # original music, made with numpy
cd remotion && npm i && npx remotion render src/index.jsx CandyShop out.mp4 --crf=17
```
