#!/usr/bin/env python3
"""Read-only environment diagnostics plus disposable render test for GitHub Actions."""
import json, os, platform, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "cloud-diagnostics"
OUT.mkdir(parents=True, exist_ok=True)
report = {
    "platform": platform.platform(),
    "python": sys.version.split()[0],
    "blender_found": False,
    "blender_version": None,
    "blender_background_ok": False,
    "blender_frame_seconds": None,
    "ffmpeg_found": False,
    "ffmpeg_version": None,
    "ffmpeg_image_audio_to_mp4_ok": False,
    "notes": []
}

def run(cmd, timeout=180):
    return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          timeout=timeout, check=False)

blender = shutil.which("blender")
ffmpeg = shutil.which("ffmpeg")
report["blender_found"] = bool(blender)
report["ffmpeg_found"] = bool(ffmpeg)

if blender:
    v = run([blender, "--version"], timeout=30)
    report["blender_version"] = (v.stdout.splitlines() or ["unknown"])[0]
    # A disposable one-frame scene, created and rendered only in the runner temp/output folder.
    probe = OUT / "blender_probe.py"
    probe.write_text(r'''
import bpy, json, time
from mathutils import Vector
scene=bpy.context.scene
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0,0,0))
floor=bpy.context.object
m=bpy.data.materials.new("Probe floor"); m.diffuse_color=(0.22,0.12,0.06,1); floor.data.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.65, location=(0,0,1.0))
ball=bpy.context.object
m=bpy.data.materials.new("Probe red"); m.diffuse_color=(0.8,0.015,0.02,1); ball.data.materials.append(m)
bpy.ops.object.camera_add(location=(5,-8,5))
cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,0.8))-cam.location).to_track_quat("-Z","Y").to_euler()
scene.camera=cam
bpy.ops.object.light_add(type="AREA", location=(-3,-4,6)); light=bpy.context.object; light.data.energy=900; light.data.shape="DISK"; light.data.size=5
light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat("-Z","Y").to_euler()
scene.render.engine="BLENDER_EEVEE_NEXT" if bpy.app.version >= (4,2,0) else "BLENDER_EEVEE"
scene.render.resolution_x=320; scene.render.resolution_y=180; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=r"''' + str(OUT / "blender-probe.png") + r'''"
scene.render.film_transparent=False
start=time.perf_counter(); bpy.ops.render.render(write_still=True); elapsed=time.perf_counter()-start
print("AIVISOR_PROBE_JSON="+json.dumps({"version":bpy.app.version_string,"frame_seconds":elapsed,"render_exists":__import__("os").path.exists(scene.render.filepath)}))
''', encoding="utf-8")
    b = run([blender, "--background", "--python", str(probe)], timeout=300)
    report["blender_background_ok"] = (b.returncode == 0 and "AIVISOR_PROBE_JSON=" in b.stdout)
    report["blender_log_tail"] = b.stdout[-5000:]
    marker = "AIVISOR_PROBE_JSON="
    if marker in b.stdout:
        try:
            payload=json.loads(b.stdout.split(marker,1)[1].splitlines()[0])
            report["blender_frame_seconds"]=payload.get("frame_seconds")
            report["blender_probe_png_exists"]=payload.get("render_exists")
        except Exception as e:
            report["notes"].append("Could not parse Blender probe output: "+str(e))
else:
    report["notes"].append("Blender is not preinstalled on this runner. No installation was attempted.")

if ffmpeg:
    v=run([ffmpeg,"-version"],timeout=30)
    report["ffmpeg_version"]=(v.stdout.splitlines() or ["unknown"])[0]
    # Create a still PPM using Python; FFmpeg generates a short sine tone and muxes MP4.
    ppm=OUT/"ffmpeg-probe.ppm"
    w,h=320,180
    with ppm.open("wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        for y in range(h):
            for x in range(w):
                f.write(bytes((int(25+150*x/w),int(35+90*y/h),int(70+100*(1-x/w)))))
    mp4=OUT/"image-plus-audio-probe.mp4"
    r=run([ffmpeg,"-y","-hide_banner","-loglevel","error","-loop","1","-framerate","24","-i",str(ppm),
           "-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","2",
           "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(mp4)],timeout=120)
    report["ffmpeg_image_audio_to_mp4_ok"]=(r.returncode==0 and mp4.exists() and mp4.stat().st_size>1000)
    report["ffmpeg_probe_log"]=r.stdout[-2000:]
else:
    report["notes"].append("FFmpeg is not preinstalled on this runner. No installation was attempted.")

report["diagnostic_only_no_software_installed"]=True
(OUT/"diagnostic-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
if not report["ffmpeg_found"]:
    sys.exit(0)
