"""still.py <blend> <out dir> <scale %> <samples> <frame>...: quick check frames"""
import bpy, sys, time
b, out, pc, sm, *fs = sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=b); s = bpy.context.scene; r = s.render; r.resolution_percentage = int(pc); s.cycles.samples = int(sm); r.image_settings.file_format = 'PNG'
for f in fs: t = time.time(); s.frame_set(int(f)); r.filepath = f'{out}/{int(f):05d}.png'; bpy.ops.render.render(write_still=True); print('>>', f, round(time.time()-t, 1), flush=True)
