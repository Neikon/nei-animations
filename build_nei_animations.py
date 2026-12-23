import json, shutil, pathlib

SRC = pathlib.Path("/tmp/opencode/kinetic")
DST = pathlib.Path(__file__).resolve().parent / "nei-animations"
if DST.exists(): shutil.rmtree(DST)
DST.mkdir(parents=True)

def patch(src, dst, replacements):
    text = (SRC / src).read_text()
    for item in replacements:
        old, new = item[0], item[1]
        all_ = len(item) > 2 and item[2]
        if all_:
            assert text.count(old) >= 1, f"{src}: {old!r} not found"
        else:
            assert text.count(old) == 1, f"{src}: expected 1 occurrence of {old!r}, got {text.count(old)}"
        text = text.replace(old, new)
    p = DST / dst
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)

def metadata(src_dir, name, category, exclusive, desc):
    m = json.load(open(SRC / src_dir / "metadata.json"))
    kp = m["KPlugin"]
    out = {
        "KPackageStructure": "KWin/Effect",
        "KPlugin": {
            "Authors": [{"Name": "NeiAnimations"}],
            "Category": category,
            "Description": desc,
            "EnabledByDefault": False,
            "Icon": kp.get("Icon", "preferences-system-windows-effect"),
            "Id": name,
            "License": "GPL",
            "Name": "NeiAnimations " + name[4:].replace("_", " ").title().replace("Fadingpopups", "Fading Popups"),
            "Version": "1.0",
        },
        "X-KDE-Ordering": 60,
        "X-Plasma-API": "javascript",
    }
    if exclusive:
        out["X-KWin-Exclusive-Category"] = exclusive
    p = DST / name / "metadata.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=4, ensure_ascii=False) + "\n")

# scale: open -> OutBack 500 ms (windowsIn speed 5; expressiveDefaultSpatial, bounce-preferred
# over OutQuint: RMSE 0.0574 vs 0.0429), opacity -> OutCubic 200 ms (expressiveDefaultEffects).
# close: UNTOUCHED curve/duration vs Plasma 6.8.4 -- InCubic 200 ms (emphasizedAccel best fit).
patch("kinetic_scale/contents/code/main.js", "nei_scale/contents/code/main.js", [
    ("class ScaleEffect", "class NeiScaleEffect"),
    ("ScaleEffect.isScaleWindow", "NeiScaleEffect.isScaleWindow", True),
    ("new ScaleEffect();", "new NeiScaleEffect();"),
    ("duration: animationTime(334),", "duration: animationTime(500), // windowsIn: speed 5 = 500 ms"),
    ("curve: QEasingCurve.OutExpo", "curve: QEasingCurve.OutBack // expressiveDefaultSpatial: OutBack (RMSE 0.0574) preferred over OutQuint (0.0429) for bounce"),
    ("curve: QEasingCurve.Linear,\n                    duration: 184,", "curve: QEasingCurve.OutCubic, // expressiveDefaultEffects\n                    duration: animationTime(200),"),
    ("duration: animationTime(150),", "duration: animationTime(200), // close unchanged: Plasma InCubic 200 ms"),
    ("curve: QEasingCurve.Linear\n                },\n                {\n                    type: Effect.Opacity,\n                    from: 9/10,\n                    to: 0.0,\n                    curve: QEasingCurve.Linear",
     "curve: QEasingCurve.InCubic // emphasizedAccel (best fit, RMSE 0.0246)\n                },\n                {\n                    type: Effect.Opacity,\n                    from: 9/10,\n                    to: 0.0,\n                    curve: QEasingCurve.InCubic"),
])
metadata("kinetic_scale", "nei_scale", "Window Open/Close Animation", "toplevel-open-close-animation",
         "NeiAnimations window open/close: OutBack scale-in, InCubic close.")

# maximize: standard -> OutCubic, 600 ms (windowsMove speed 6). Fix Kinetic typo:
# assignment was `snappyness` while 5 uses read `snappiness` (4 of them undefined).
patch("kinetic_maximize/contents/code/main.js", "nei_maximize/contents/code/main.js", [
    ("class MaximizeKineticEffect", "class NeiMaximizeEffect"),
    ("new MaximizeKineticEffect();", "new NeiMaximizeEffect();"),
    ("this.duration = animationTime(317);", "this.duration = animationTime(600); // windowsMove: speed 6 = 600 ms"),
    ("this.snappyness", "this.snappiness", True),
    ("curve: QEasingCurve.OutExpo", "curve: QEasingCurve.OutCubic // standard (best fit, RMSE 0.0393)", True),
])
metadata("kinetic_maximize", "nei_maximize", "Window Maximize Animation", "maximize",
         "NeiAnimations maximize: standard curve (OutCubic), 600 ms.")

# squash: minimize -> InCubic 300 ms (windowsOut speed 3), unminimize -> OutExpo 500 ms (windowsIn speed 5)
patch("kinetic_squash/contents/code/main.js", "nei_squash/contents/code/main.js", [
    ("duration: animationTime(100),", "duration: animationTime(300), // windowsOut: speed 3 = 300 ms"),
    ("duration: animationTime(317),", "duration: animationTime(500), // windowsIn: speed 5 = 500 ms"),
    ("curve: QEasingCurve.Linear\n                },\n                {\n                    type: Effect.Opacity,\n                    from: 10/10,\n                    to: 0.2,\n                    curve: QEasingCurve.Linear",
     "curve: QEasingCurve.InCubic // emphasizedAccel (best fit, RMSE 0.0246)\n                },\n                {\n                    type: Effect.Opacity,\n                    from: 10/10,\n                    to: 0.2,\n                    curve: QEasingCurve.InCubic"),
    ("                    curve: QEasingCurve.Linear\n                },\n            ]\n        });\n    },\n    slotWindowUnminimized",
     "                    curve: QEasingCurve.InCubic // emphasizedAccel\n                },\n            ]\n        });\n    },\n    slotWindowUnminimized"),
])
metadata("kinetic_squash", "nei_squash", "Window Minimize Animation", "minimize",
         "NeiAnimations minimize/unminimize: InCubic 300 ms / OutExpo 500 ms.")

# fadingpopups: already OutCubic 200 ms both ways (expressiveDefaultEffects best fit); rename only
patch("kinetic_fadingpopups/contents/code/main.js", "nei_fadingpopups/contents/code/main.js", [
    ("fadingPopupsEffect", "neiFadingPopupsEffect", True),
])
metadata("kinetic_fadingpopups", "nei_fadingpopups", "Window Open/Close Animation", None,
         "NeiAnimations popup fade: OutCubic, 200 ms.")

print("built:", sorted(str(p.relative_to(DST)) for p in DST.rglob('*') if p.is_file()))
