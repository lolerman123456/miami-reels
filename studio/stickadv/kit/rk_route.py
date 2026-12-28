"""The 3D route (owner, Dec 17-18: "match this always", the astronaut clone look): a story whose scene.py builds with
kit/rk.py + kit/char3d.py (true-3D people, real hands, Eevee raytracing, bloom) instead of kit/studio.py.

kit/render.py hands such a story here (it spots `from rk import` in scene.py). Same command line and the same files out
as the studio route, so stickadv.yml, vast/job.sh and kit/finish.py work unchanged:
  --stills auto|t1,t2   -> STORY/stills/shotNN.jpg | tNNN.NN.jpg
  --blend out.blend     -> a self-contained .blend (all frames baked, voice on the timeline, textures packed) to open in Blender
  --frames a-b          -> STORY/frames/NNNN.jpg      (file number = Blender frame + 1, like the studio route)
  --handles [--frames a-b] -> STORY/frames_h/NNNN.jpg (the other side of every dissolve, for finish.py's cross-fade)
and STORY/edit.json (fps, frames, edits, handles, shots, "engine": "rk") on every run, so commit it after the stills.
Resolution: STUDIO_RES (percent) or RK_RES. Samples: RK_SAMPLES (default 32; STUDIO_SAMPLES only if higher)."""
import json, os, sys, time


def is_rk(story):
    try:
        src = open(os.path.join(story, "scene.py"), encoding="utf-8").read()
    except OSError:
        return False
    return "from rk import" in src or "import rk\n" in src


def run(STORY, argv):
    opt = lambda k: argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else None
    if os.environ.get("STUDIO_RES") and not os.environ.get("RK_RES"): os.environ["RK_RES"] = os.environ["STUDIO_RES"]
    ss = int(os.environ.get("STUDIO_SAMPLES", "0") or 0)
    if not os.environ.get("RK_SAMPLES"): os.environ["RK_SAMPLES"] = str(max(32, ss))
    sys.path.insert(0, STORY)
    import bpy
    import rk, char3d
    t_start = time.time(); rk.STORY = STORY
    code = open(os.path.join(STORY, "scene.py"), encoding="utf-8").read()
    g = {"__name__": "__scene__", "__file__": os.path.join(STORY, "scene.py")}
    exec(compile(code, os.path.join(STORY, "scene.py"), "exec"), g)
    SC = rk.SC; fps = SC.render.fps; N = SC.frame_end + 1
    shots = sorted(rk.SHOTS, key=lambda s: s[0])
    edits, handles, slist = [], [], []
    for i, (t0, t1, keys, roll) in enumerate(shots):
        slist.append({"i": i, "t0": round(t0, 3), "t1": round(t1, 3), "kind": "rk", "name": "s%02d" % i})
        if i == 0: continue
        E = int(round(t0 * fps)) + 1
        if rk.joins_as_dissolve(i, shots):
            n = rk.DISSOLVE; pre = n // 2
            edits.append({"edit": E, "frm": i - 1, "to": i, "frames": n, "kind": "dissolve", "t": round(t0, 3)})
            handles += [E - pre + k for k in range(n)]
        else:
            edits.append({"edit": E, "frm": i - 1, "to": i, "frames": 0, "kind": "cut", "t": round(t0, 3)})
    json.dump({"fps": fps, "frames": N, "edits": edits, "handles": handles, "shots": slist, "engine": "rk", "real": bool(rk.REAL)},
              open(os.path.join(STORY, "edit.json"), "w"), indent=1)
    print(f"scene built in {time.time() - t_start:.1f} s: {len(bpy.data.objects)} objects, {N} frames, {len(shots)} shots, "
          f"{sum(e['kind'] == 'dissolve' for e in edits)} dissolves", flush=True)

    def rng():
        fr = opt("--frames")
        if not fr: return 1, N
        a, b = (int(x) for x in fr.split("-")); return max(1, a), min(N, b)

    SC.render.use_overwrite = True
    if opt("--blend"):
        # Dec 18 (owner: "make changes live myself"): a self-contained .blend to open in Blender and scrub/fly around in real time.
        # Every frame is baked (people, camera, lights), the voice is on the timeline, textures are packed into the file.
        char3d.FRAMES = None
        rk.finish_scene()
        try:
            SC.sequence_editor_create()
            wav = os.path.join(STORY, "voice.wav")
            if os.path.exists(wav):
                try: SC.sequence_editor.strips.new_sound("voice", wav, 1, 0)
                except AttributeError: SC.sequence_editor.sequences.new_sound("voice", wav, 1, 0)
        except Exception as e: print("voice strip skipped:", e)
        SC.frame_current = 0
        try: bpy.ops.file.pack_all()
        except Exception as e: print("pack_all skipped:", e)
        out = opt("--blend"); out = out if os.path.isabs(out) else os.path.join(STORY, out)
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
        print("BLEND SAVED:", out, f"{os.path.getsize(out) / 1e6:.1f} MB", flush=True)
        sys.stdout.flush(); return
    if opt("--stills"):
        out = opt("--out") or "stills"; out = out if os.path.isabs(out) else os.path.join(STORY, out); os.makedirs(out, exist_ok=True)
        if opt("--stills") == "auto": todo = [((s["t0"] + s["t1"]) / 2, "shot%02d" % s["i"]) for s in slist]
        else: todo = [(float(x), "t%06.2f" % float(x)) for x in opt("--stills").split(",")]
        char3d.FRAMES = [min(N - 1, int(round(t * fps))) for t, _ in todo]
        rk.finish_scene()
        for t, label in todo:
            SC.frame_set(min(N - 1, int(round(t * fps)))); SC.render.filepath = os.path.join(out, label + ".jpg"); t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"still {label} at {t:.2f} s in {time.time() - t0:.1f} s cam", tuple(round(c, 1) for c in rk.CAM.location), flush=True)
        print("STILLS DONE:", out)
    elif "--handles" in argv:
        from mathutils import Vector as V
        a, b = rng(); hf = [h for h in handles if a <= h <= b]
        out = os.path.join(STORY, (opt("--frames-dir") or "frames") + "_h"); os.makedirs(out, exist_ok=True)
        char3d.FRAMES = [h - 1 for h in hf] or [0]
        rk.finish_scene()
        home = lambda p: (round(V(p).x / 1000.0), round(V(p).y / 1000.0))
        lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
        cam = rk.CAM; n = 0; t_all = time.time()
        for e in edits:
            if e["kind"] != "dissolve": continue
            E = e["edit"]; pre = e["frames"] // 2
            for k in range(e["frames"]):
                h = E - pre + k
                if not (a <= h <= b): continue
                p = os.path.join(out, f"{h:04d}.jpg")
                if os.path.exists(p) and os.path.getsize(p) > 0: continue
                f = h - 1; t = f / fps
                SC.frame_set(f)
                if h < E:      # main frame = outgoing shot, handle = the incoming shot held at its first view
                    keys = shots[e["to"]][2]; ey, tg, ln = rk._cam_at(keys, t); roll = shots[e["to"]][3]; hm = home(keys[0][1])
                else:          # main frame = incoming shot, handle = the outgoing shot carrying on with its last move
                    ey, tg, ln, roll, hm = rk.pose_out(e["frm"], t)
                for ad in (cam.animation_data, cam.data.animation_data):
                    if ad: ad.action = None
                cam.location = V(ey); q = (V(tg) - V(ey)).to_track_quat("-Z", "Y").to_euler()
                import math; q.rotate_axis("Z", math.radians(roll)); cam.rotation_euler = q; cam.data.lens = ln
                for L in lights:
                    if L.animation_data: L.animation_data_clear()
                    L.hide_render = home(L.location) != hm
                SC.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
                print(f"handle frame {h} done", flush=True)
        print(f"HANDLES DONE: {n} new of {len(hf)} handle frames in {(time.time() - t_all) / 60:.1f} min -> {out}")
    else:
        a, b = rng()
        out = os.path.join(STORY, opt("--frames-dir") or "frames"); os.makedirs(out, exist_ok=True)
        todo = [h for h in range(a, b + 1) if not (os.path.exists(os.path.join(out, f"{h:04d}.jpg")) and os.path.getsize(os.path.join(out, f"{h:04d}.jpg")) > 0)]
        char3d.FRAMES = [h - 1 for h in todo] or [0]
        rk.finish_scene()
        t_all = time.time()
        for h in todo:
            SC.frame_set(h - 1); SC.render.filepath = os.path.join(out, f"{h:04d}.jpg"); t0 = time.time()
            bpy.ops.render.render(write_still=True); print(f"frame {h} {time.time() - t0:.1f}s", flush=True)
        print(f"RENDER DONE: {len(todo)} frames in {(time.time() - t_all) / 60:.1f} min -> {out}")
    if "--save" in argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(STORY, "scene.blend"))
    sys.stdout.flush()
