# Renders <work>/scene.blend to an mp4, one PNG at a time so a cut session can resume.
# Usage: python render.py <work> <preview 0|1> [--cpu]
import bpy, os, pathlib, shutil, subprocess, sys, time

work, preview, cpu = pathlib.Path(sys.argv[1]), sys.argv[2] == "1", "--cpu" in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(work / "scene.blend"))
sc = bpy.context.scene
r = sc.render
if not sc.camera:
    sys.exit("The scene has no camera")

if sc.render.engine == "CYCLES" and not cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    gpus = [d for d in prefs.devices if d.type == "CUDA"]
    if not gpus:
        sys.exit("Blender found no CUDA device")
    for d in prefs.devices:
        d.use = d.type == "CUDA"
    sc.cycles.device = "GPU"
    print(">> الكرت:", gpus[0].name, flush=True)
else:
    print(">> المحرك:", r.engine, flush=True)

missing = [i.name for i in bpy.data.images
           if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
if missing:
    print(">> تنبيه، صور ناقصة من الملف:", ", ".join(missing[:5]), flush=True)

s = r.image_settings
if hasattr(s, "media_type"):
    s.media_type = "IMAGE"
s.file_format, s.color_mode = "PNG", "RGB"
r.use_file_extension = True
if preview:
    r.resolution_percentage = max(1, r.resolution_percentage // 2)
step = sc.frame_step * (10 if preview else 1)
frames = list(range(sc.frame_start, sc.frame_end + 1, step))
out = work / ("preview_frames" if preview else "frames")
out.mkdir(exist_ok=True)
tmp = "/tmp/frame.png"

todo = [(n, f) for n, f in enumerate(frames) if not (out / f"{n:05d}.png").exists()]
print(f">> {len(frames)} صورة، فاضل {len(todo)}", flush=True)
t0 = time.time()
for k, (n, f) in enumerate(todo, 1):
    sc.frame_set(f)
    r.filepath = tmp
    bpy.ops.render.render(write_still=True)
    # Copy, then rename: a half-written frame never counts as done.
    part = out / f"{n:05d}.part"
    shutil.copyfile(tmp, part)
    part.rename(out / f"{n:05d}.png")
    os.remove(tmp)
    if k <= 3 or k % 10 == 0 or k == len(todo):
        left = (time.time() - t0) / k * (len(todo) - k) / 60
        print(f">> صورة {len(frames) - len(todo) + k} من {len(frames)}، فاضل حوالي {left:.0f} دقيقة", flush=True)

fps = r.fps / r.fps_base / step
video = work / ("preview.mp4" if preview else "video.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{fps:.6f}", "-i", str(out / "%05d.png"),
                "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", str(video)], check=True)
print(">> الفيديو جاهز:", video.name, flush=True)
