"""render.py <blend> <out dir> <first> <last>: PNG frames at half size, skips finished ones"""
import bpy, sys, os, time
b, out, a, z = sys.argv[1:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=b); s = bpy.context.scene; r = s.render; r.resolution_percentage = 50; s.cycles.samples = 10; r.threads_mode = 'FIXED'; r.threads = 2; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20
for f in (range(int(a), int(z)+1) if int(a) <= int(z) else range(int(a), int(z)-1, -1)):
    p = f'{out}/{f:05d}.png'
    if os.path.exists(p): continue
    t = time.time(); s.frame_set(f); r.filepath = out+f'/tmp{os.getpid()}.png'; bpy.ops.render.render(write_still=True); os.replace(out+f'/tmp{os.getpid()}.png', p); print('>>', f, round(time.time()-t, 1), flush=True)
