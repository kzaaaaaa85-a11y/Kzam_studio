"""Builds blender_render.ipynb. Edit the cells here, then run: python3 build.py"""
import json, pathlib

INTRO = """# ريندر فيديوهات Blender على كرت شاشة مجاني

1. من القايمة فوق: **Runtime ← Change runtime type ← T4 GPU ← Save**
2. اضغط زرار التشغيل ▶ جنب **الخطوة 1**، ووافق على ربط Google Drive.
3. اضغط ▶ جنب **الخطوة 2**، واختار ملف الـ `.blend`.

الفيديو بينزل لوحده في الآخر، ونسخة منه بتتحفظ في Drive جوه فولدر `Kzam_Blender`.

**لو Colab فصل في النص:** شغّل الخطوتين تاني واكتب اسم المشروع في خانة `project`. هيكمل من آخر صورة وقف عندها."""

SETUP = r'''#@title الخطوة 1: التجهيز { display-mode: "form" }
import subprocess, pathlib
if subprocess.run("nvidia-smi -L", shell=True).returncode:
    raise SystemExit("مفيش كرت شاشة. من فوق: Runtime > Change runtime type > T4 GPU > Save، وبعدين شغّل الخطوة دي تاني.")

from google.colab import drive
drive.mount("/content/drive")
ROOT = pathlib.Path("/content/drive/MyDrive/Kzam_Blender"); ROOT.mkdir(parents=True, exist_ok=True)

def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        print((r.stdout + r.stderr)[-3000:]); raise SystemExit("التجهيز وقف. ابعت صورة الخطأ ده لـ Claude.")

print("بنزّل Blender، استنى كام دقيقة...")
sh("apt-get -qq update && apt-get -qq install -y ffmpeg libxkbcommon0 libsm6 libice6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1")
sh("pip install -q uv && uv venv -q --clear --python 3.13 /content/bl && uv pip install -q --python /content/bl/bin/python bpy==5.3.1")

pathlib.Path("/content/render.py").write_text(r"""
@@RENDER@@
""")
print("تمام، شغّل الخطوة 2.")'''

RUN = r'''#@title الخطوة 2: الريندر { display-mode: "form" }
#@markdown سيبها فاضية لمشروع جديد. للتكملة، اكتب اسم المشروع زي ما ظهرلك.
project = "" #@param {type:"string"}
#@markdown تجربة سريعة: نص المقاس وصورة من كل 10، عشان تشوف الشكل الأول.
preview = False #@param {type:"boolean"}
import re, shutil, subprocess, pathlib
from google.colab import files

if "ROOT" not in globals(): raise SystemExit("شغّل الخطوة 1 الأول.")
project = project.strip()
if project:
    work = ROOT / project
    if not (work / "scene.blend").exists(): raise SystemExit(f"مش لاقي مشروع اسمه {project} في Drive.")
else:
    up = files.upload()
    name = next((n for n in up if n.lower().endswith(".blend")), None)
    if not name: raise SystemExit("لازم تختار ملف آخره .blend")
    base = re.sub(r"[^\w-]+", "_", re.sub(r"( \(\d+\))?\.blend$", "", name, flags=re.I)) or "video"
    project, i = base, 2
    while (ROOT / project).exists(): project, i = f"{base}_{i}", i + 1
    work = ROOT / project; work.mkdir()
    shutil.move(name, work / "scene.blend")

print("اسم المشروع:", project)
p = subprocess.Popen(["/content/bl/bin/python", "-u", "/content/render.py", str(work), "1" if preview else "0"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
tail = []
for line in p.stdout:
    tail = (tail + [line])[-40:]
    if line.startswith(">>"): print(line[2:].strip())
if p.wait():
    print("".join(tail)); raise SystemExit("الريندر وقف. ابعت صورة الخطأ ده لـ Claude.")
files.download(str(work / ("preview.mp4" if preview else "video.mp4")))'''


def cell(kind, src):
    c = {"cell_type": kind, "metadata": {}, "source": src.splitlines(keepends=True)}
    if kind == "code":
        c |= {"execution_count": None, "outputs": []}
        c["metadata"] = {"cellView": "form"}
    return c


if __name__ == "__main__":
    here = pathlib.Path(__file__).parent
    render = (here / "render.py").read_text().strip()
    assert '"""' not in render
    nb = {"cells": [cell("markdown", INTRO), cell("code", SETUP.replace("@@RENDER@@", render)), cell("code", RUN)],
          "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
                       "kernelspec": {"display_name": "Python 3", "name": "python3"}},
          "nbformat": 4, "nbformat_minor": 0}
    (here / "blender_render.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
