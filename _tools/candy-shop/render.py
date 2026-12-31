import bpy,sys,time,os
a=sys.argv; out=a[1]; pct=int(a[2]); fr=[int(x) for x in a[3].split(',')] if ',' in a[3] or '-' not in a[3] else list(range(*[int(x) for x in a[3].split('-')]))
if len(a)>4: STEP=1
bpy.ops.wm.open_mainfile(filepath='candy-shop.blend'); S=bpy.context.scene; S.render.resolution_percentage=pct; S.render.image_settings.file_format='PNG'
S.render.image_settings.compression=30
for f in fr:
    p=f'{out}/{f:04d}.png'
    if os.path.exists(p): continue
    S.frame_set(f); S.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print('T',f,round(time.time()-t,1),flush=True)
