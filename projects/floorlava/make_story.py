"""Writes story.json for 'The Floor Burns At Noon'. One shot per sentence (68 shots).
usage: python projects/floorlava/make_story.py  (run from the studio folder)"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- scenes
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.8, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
LATE = {"lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.75}, "key": {"color": "#ffe2c0", "intensity": 2.3, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": LATE_POST}
LATE_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.45}, "key": {"color": "#ffe2c4", "intensity": 1.7, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": LATE_POST}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "dusk":    dict(set="fireStreet", setParams={"houses": {"lit": 0.5}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":   dict(set="fireStreet", setParams={"houses": {"lit": 0.75}, "flames": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":   dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides={"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaN":  dict(set="tabletPlaza", setParams=SIGN_AWAY, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
}

# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]

CUE = [0]
def flames(spots, size=5.0, light=0):
    sz = min(size, 5.0) * 0.8
    return [{"type": "flame", "pos": list(s), "size": sz, "light": light} for s in spots] + \
           [{"type": "steam", "pos": [s[0], s[1] + sz * 1.6, s[2]], "count": 7, "spread": 3, "rise": 14, "size": 6, "color": "#2e2624", "opacity": 0.42} for s in list(spots)[:4]]
EMBERS = lambda c=(0, 12, -14), n=100, size=0.16: {"type": "embers", "count": n, "box": [60, 30, 60], "centre": list(c), "size": size}
STEAM = lambda pos, n=14, size=7, color="#e6e2de", op=0.35: {"type": "steam", "pos": list(pos), "count": n, "spread": 8, "rise": 9, "size": size, "color": color, "opacity": op}
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4, run=False):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 12, "water", 0, cheer, seed, **w), crowd([-8, z0, 12, z1], 10, "fire", 0, cheer, seed + 7, **w),
            crowd([-8, z0 - 70, 14, z0 - 4], 10, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 9], 3, "fire", -40, cheer, seed + 5, mood=mood)]
def SIDES(seed=1, mood="calm", walk=0.5, run=False, z0=-80, z1=-4):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, -2.5, z1], 8, "water", 60, 0, seed, **w), crowd([6.5, z0, 13, z1], 8, "fire", -60, 0, seed + 4, **w)]
ROOFS = [(-15, 15, -6), (-15, 16, -30), (-14, 15, -52), (-15, 17, -78), (-14, 16, -104)]

def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot), dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"), dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def banner(x, z, col): return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"), dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a") + \
               [dict(shape="box", pos=[-7.8, 0.7, -9], size=[1.4, 1.4, 1.4], color="#8a6a48", rotY=20), dict(shape="box", pos=[-7.6, 1.9, -9.1], size=[1.0, 1.0, 1.0], color="#9a7a54", rotY=-15)]
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#c8382c") + banner(13.5, -24, "#c8382c") + \
              [dict(shape="box", pos=[13, 0.8, -10], size=[1.6, 1.6, 1.6], color="#8a6a48", rotY=25), dict(shape="box", pos=[13.2, 2.2, -10.2], size=[1.1, 1.1, 1.1], color="#9a7a54")]
KITCHEN_DRESS = [dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"), dict(shape="cyl", pos=[3.8, 3.45, -9.8], size=[0.45, 0.5], color="#c8502a"),
                 dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"), dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"),
                 dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"), dict(shape="box", pos=[10.5, 1.0, -9.6], size=[2, 2, 2], color="#9a7a54", rotY=12)]
DRESS = {"street": STREET_DRESS, "dusk": STREET_DRESS, "night": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaN": PLAZA_DRESS, "kitchen": KITCHEN_DRESS}

# glowing lava cracks on the street: thin hot-orange strips + flames down the lane
def lava_street(big=False):
    spots = [(-15, 15, -6), (-15, 16, -30), (-14, 15, -52)] if not big else ROOFS
    cracks = [dict(shape="box", pos=[-2 + (k % 5), 0.06, -8 - k * 6], size=[3.2, 0.12, 0.5], color="#ff7a26", rotY=(k * 37) % 50 - 25, glow=2.2) for k in range(14 if big else 8)]
    cracks += [dict(shape="box", pos=[0, 0.08, -3], size=[7, 0.16, 1.2], color="#ff8a30", glow=2.6)]
    return [props(*cracks)] + flames(spots, 6 if big else 4, 5 if big else 3)

MANUAL_SFX = {
    44:  [{"type": "bell_pop", "at": 0, "gain": -2}],
    181: [{"type": "clock_tick", "at": 0, "dur": "shot", "gain": -6}],
    195: [{"type": "riser_fear", "at": 0, "lead": 7.15, "gain": -4}],
    214: [{"type": "crowd_panic", "at": 0, "dur": "shot", "gain": 2}],
    222: [{"type": "whoosh_quick", "at": 0}],
    232: [{"type": "whoosh_quick", "at": 0}],
    242: [{"type": "pop_soft_in", "at": 0}],
    253: [{"type": "pop_b", "at": 0}],
    257: [{"type": "riser_burst", "at": 0, "gain": -3}],
    302: [{"type": "riser", "at": 0, "lead": 1.84, "gain": -3}],
    333: [{"type": "whoosh_air", "at": 0, "gain": -3}],
    341: [{"type": "hiss", "at": 0, "gain": 2}],
    360: [{"type": "whoosh_quick", "at": 0}],
    367: [{"type": "pop_soft", "at": 0}],
    392: [{"type": "bell_pop", "at": 0}],
    397: [{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 3}],
    402: [{"type": "transition", "at": 0, "gain": -3}],
}
SFX_DIR = os.path.join(HERE, "..", "..", "sfx")
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop('dress', True)
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    for i, a in enumerate(actors):
        if a.get('talk') is False: del a['talk']
        elif 'talk' not in a and i == 0 and a['faces'][0]['v'] in TALKERS: a['talk'] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    sfx, layers = list(MANUAL_SFX.get(cue, [])), {}
    def layer(kind, gain, at_=0): layers[kind] = (max(layers.get(kind, (-99, 0))[0], gain), min(layers.get(kind, (0, at_))[1], at_))
    nflame = sum(1 for v in vfx if v["type"] == "flame")
    if nflame: layer("fire", 0 if nflame >= 3 else -5)
    for v in vfx:
        if v["type"] == "steam" and v.get("color", "#e6e2de") in ("#e6e2de", "#f2efe9") and not any(x["type"] == "hiss" for x in sfx): sfx.append({"type": "hiss", "at": 0, "gain": -4})
    sfx += [{"type": k, "at": at_, "dur": "shot", "gain": g} for k, (g, at_) in layers.items()]
    sfx = [x for x in sfx if os.path.exists(os.path.join(SFX_DIR, x["type"] + ".wav"))]
    if sfx: s["sfx"] = sfx
    shots.append(s)
def at(cue): CUE[0] = cue; return cue

# ================================================================ A. the law (0-53)
S("world", at(0), "street", [A("hero", -3, -10, 20, "happyArcs"), A("mom", 3, -14, -15, "dotSmile"), A("dad", 7, -8, -30, "happyArcs")],
  wide(0, -12, side=9, dist=34, h=11, whip=-9, push=0.25), crowds=TOWN(1), sound="whoosh")
S("everyday", at(9), "street", [A("hero", 0, -6, 12, "bigHappy", clips=[("handUpQuick", 11)])], med(0, -6, push=0.22), crowds=TOWN(2), vfx=lava_street())
S("bakers", at(18), "street", [A("bestfriend", -4, -8, 30, "bigHappy", clips=[("armsUp", 20)]), A("hero", 2, -6, -20, "happyArcs")],
  med(-2, -7, side=3, dist=12, push=0.2), vfx=[props(dict(shape="box", pos=[-4, 1.4, -9.5], size=[3.4, 2.8, 2], color="#a87a48"))], crowds=TOWN(2))
S("postman", at(26), "street", [A("dad", 0, -6, 15, "dotSmile", clips=[("handUpQuick", 28)])], med(0, -6, side=-3, push=0.22), crowds=TOWN(2), sound="whoosh")
S("walls", at(32), "street", [A("sis", -3, -9, 10, "laugh", clips=[("pointUp", 34)]), A("friendgirl", 3, -9, -10, "bigHappy")],
  med(0, -8, push=0.2), crowds=TOWN(2))
S("nobody", at(39), "street", [A("hero", 0, -6, 10, "smug", clips=[("shrugOut", 40)])], med(0, -6, side=-3, push=0.22), crowds=TOWN(3))
S("rule", at(44), "street", [A("hero", 0, -6, 12, "angryTalk", clips=[("pointUp", 45)])], close(0, -6, dist=7.5, push=0.2), crowds=TOWN(3), sound="hit")
S("never", at(48), "street", [A("dad", 0, -6, 0, "angryFrown", look=[0, -0.05])], med(0, -6, side=2, push=0.2))

# ================================================================ B. the weird part (54-75)
S("weird", at(54), "street", [A("hero", 0, -6, 15, "smug", clips=[("shrugOut", 55)])], med(0, -6, whip=9, push=0.22), crowds=TOWN(4), sound="whoosh")
S("chimneys", at(59), "street", [], cam([-14, 16, -30], [2, 9, -12], push=0.25, shake=IMPACT(fr(66) - fr(59))),
  vfx=flames([(-15, 15, -6), (-15, 16, -30)], 5, 8) + [EMBERS((-10, 18, -20), 260)], crowds=TOWN(4, mood="worried"))
S("thin", at(68), "street", [], cam([-10, 13, -52], [8, 7, 2], push=0.22),
  vfx=flames(ROOFS[:3], 5, 6) + [EMBERS((-6, 16, -36), 320)], crowds=TOWN(4, mood="worried"))

# ================================================================ C. the narrator (76-194)
S("barefoot", at(76), "street", [A("hero", 0, -6, 10, "deadpan")], med(0, -6, side=-3, push=0.22), crowds=TOWN(5))
S("slippers", at(81), "street", [A("hero", 0, -6, 10, "deadpan", faces=[(84, "disgust")])], cam([0, 1.2, -6], [1.6, 1.4, 0.5], push=0.25),
  vfx=[props(dict(shape="box", pos=[-1.5, 0.3, -4.5], size=[1.2, 0.5, 0.8], color="#c8502a", rotY=30), dict(shape="box", pos=[1.8, 0.25, -7.5], size=[1.1, 0.45, 0.75], color="#c8502a", rotY=-20))], crowds=TOWN(5))
S("mumthree", at(88), "kitchen", [A("mom", -4, -6, 20, "dotSmile", clips=[("presentPlate", -990)]), A("hero", 1, -5, -30, "deadpan")],
  cam([-2, 4.2, -5], [2, 4.6, 3], push=0.18))
S("melted", at(95), "kitchen", [A("hero", 0, -6, 15, "deadpan", faces=[(97, "blank")])], close(0, -6, dist=7.5, push=0.15),
  vfx=[props(dict(shape="box", pos=[-1.5, 0.35, -4.2], size=[1.4, 0.5, 0.9], color="#5a4a3a", rotY=25))], sound="hit")
S("sockless", at(100), "street", [A("dad", -3, -7, 40, "laugh", clips=[("pointUp", 101)], talk=False), A("hero", 1.5, -6, -15, "deadpan")],
  med(-1, -6, side=3, dist=12, push=0.2), crowds=TOWN(6))
S("everyone", at(104), "plaza", [A("bro", -3, -2, 25, "laugh", clips=[("handUpQuick", 105)], talk=False), A("sis", 2, -3, -20, "laugh", talk=False), A("hero", 0, -4, 0, "deadpan")],
  med(0, -3, push=0.22), crowds=[crowd([-12, -18, 12, -7], 20, "fire", 0, 0.3, 7)])
S("dadline", at(109), "kitchen", [A("dad", -4, -6, 30, "dotSmile", faces=[(112, "neutralTalk")])], cam([-4, 4.6, -6], [1.6, 4.8, 1.6], push=0.28))
S("coldfet", at(115), "kitchen", [A("dad", -4, -6, 30, "neutralTalk", faces=[(117, "eyesClosedTalk"), (118, "neutralTalk")], clips=[("pointUp", 116)])],
  cam([-4, 4.7, -6], [1.2, 4.8, 1.2], push=0.25))
S("understood", at(119), "kitchen", [A("hero", 0, -5, 20, "smug")], close(0, -5, dist=7.5, push=0.2))
S("weather", at(124), "street", [A("hero", 0, -6, 10, "smug", faces=[(130, "deadpan")])], med(0, -6, side=-3, push=0.22), crowds=TOWN(7))
S("socksdrawer", at(138), "kitchen", [A("mom", -3, -6, 25, "bigHappy", clips=[("shrugOut", 140)], talk=False), A("hero", 2, -5, -25, "deadpan")],
  med(-1, -5, push=0.2))
S("ribbons", at(147), "kitchen", [A("hero", 0, -6, 15, "deadpan", faces=[(150, "blank")])], close(0, -6, dist=7.5, push=0.18),
  vfx=[props(dict(shape="box", pos=[-2.5, 1.2, -8], size=[2.4, 1.6, 1.2], color="#8a5a3a"))])
S("toast", at(154), "street", [A("sis", -3, -7, 30, "laugh", clips=[("handUpQuick", 156)], talk=False), A("hero", 2, -6, -20, "disgust")],
  med(-1, -6, side=3, dist=12, push=0.2), crowds=TOWN(8))
S("born", at(163), "street", [A("bro", 0, -6, 15, "smug", clips=[("shrugOut", 165)], talk=False)], med(0, -6, push=0.22), crowds=TOWN(8))
S("softer", at(171), "street", [A("hero", 2, -16, None, "neutralTalk", clips=[("walk", -1000)], to=[2, -7], talk=False)],
  track([2, 4.4, -14], [5.4, 4.4, -2], [0, 0, 9]), crowds=SIDES(9))
S("tiptoe", at(181), "street", [A("hero", 0, -6, 10, "deadpan")], cam([0, 1.0, -6], [1.6, 1.3, 0.5], push=0.25), crowds=TOWN(9))

# ================================================================ D. the turn (195-256)
S("hottest", at(195), "dusk", [A("hero", 0, -8, 15, "hollowShock")], med(0, -8, push=0.22, whip=-9), crowds=TOWN(10, mood="worried"), sound="whoosh")
S("skywhite", at(203), "dusk", [], cam([-12, 14, -40], [10, 8, 4], push=0.22, shake=RUMBLE(2, 34)),
  vfx=flames(ROOFS, 7, 5) + [EMBERS((0, 14, -30), 420, 0.2)], crowds=TOWN(10, mood="panic", walk=0.6, run=True))
S("early", at(214), "night", [], cam([-10, 12, -60], [12, 15, 14], push=0.25, shake=RUMBLE(4, 40)),
  vfx=lava_street(True) + [EMBERS((0, 16, -40), 520, 0.2)], crowds=TOWN(11, mood="panic", walk=0.7, run=True), sound="hit")
S("tenmin", at(219), "night", [A("hero", 0, -6, 10, "hollowShock")], close(0, -6, dist=7.5, push=0.2), vfx=lava_street(True))
S("remyran", at(222), "night", [A("remy", -7, -6, None, "scream", clips=[("runLeaning", -1000)], to=[8, -6]), A("bestfriend", -6, -8.5, None, "scream", clips=[("runLeaning", -1000)], to=[5, -8.5])],
  track([-3, 3.9, -6], [-2, 4.2, 9], [14, 0, 0]), vfx=lava_street(True) + [EMBERS((0, 10, -8), 420, 0.3)],
  crowds=[crowd([-8, -60, 14, -12], 26, "water", 90, 0, 31, mood="panic", walk=0.9, walkDir=90, run=True)], dress=False)
S("remymade", at(228), "night", [A("remy", 0, -6, 15, "bigHappy", faces=[(230, "laugh")], clips=[("cheerLoop", -990)])], med(0, -6, push=0.2), vfx=lava_street(True))
S("ivy", at(232), "night", [A("friendgirl", -6, -7, None, "worried", faces=[(235, "bigHappy")], clips=[("runLeaning", -1000)], to=[7, -7])],
  track([-3, 3.9, -7], [-2, 4.2, 9], [12, 0, 0]), vfx=lava_street(True), crowds=SIDES(12, mood="panic", walk=0.8, run=True), dress=False)
S("ivymade", at(238), "night", [A("friendgirl", 0, -6, 15, "happyArcs")], close(0, -6, dist=7.5, push=0.2), vfx=lava_street(True))
S("bruno", at(242), "night", [A("bully", 0, -6, 15, "angryFrown", clips=[("castForward", 243)])], med(0, -6, push=0.22, whip=8),
  vfx=lava_street(True) + [props(dict(shape="box", pos=[1, 0.15, -4.5], size=[2.2, 0.3, 2.6], color="#141210", rotY=20))], sound="whoosh")
S("stepped", at(248), "night", [A("bully", 0, -5, 178, "confident" if False else "grittedAngry")], med(0, -6, side=-3, push=0.2),
  vfx=lava_street(True) + [props(dict(shape="box", pos=[1, 0.15, -4.5], size=[2.2, 0.3, 2.6], color="#2b1a10", rotY=20, glow=1.6))])
S("caught", at(253), "night", [A("bully", 0, -5, 160, "scream", faces=[(255, "hollowShock")], clips=[("armsUp", 254)])], close(0, -5, dist=7.5, push=0.25, shake=IMPACT(fr(254) - fr(253))),
  vfx=lava_street(True) + flames([(1, 0.4, -4.5)], 3, 6), sound="hit")

# ================================================================ E. Little Brother (257-301)
S("split", at(257), "night", [], wide(0, -14, side=6, dist=24, h=8, push=0.25, shake=RUMBLE(2, 34)),
  vfx=lava_street(True) + [props(dict(shape="box", pos=[0, 0.1, -8], size=[10, 0.2, 1.4], color="#ff6a1e", rotY=8, glow=2.8))],
  crowds=TOWN(13, mood="panic", walk=0.5, run=True), sound="hit")
S("under", at(262), "night", [A("littlebro", 0, -7, 10, "hollowShock")], med(0, -7, push=0.22),
  vfx=lava_street(True) + [props(dict(shape="box", pos=[0, 0.1, -7], size=[8, 0.18, 1.2], color="#ff6a1e", rotY=-10, glow=2.6))])
S("froze", at(266), "night", [A("littlebro", 0, -7, 10, "blank", look=[0, -0.05])], close(0, -7, dist=7.5, push=0.12), vfx=lava_street(True))
S("nomove", at(269), "night", [A("littlebro", 0, -7, 10, "worried", faces=[(272, "scream")])], med(0, -7, side=-3, push=0.2), vfx=lava_street(True))
S("smoking", at(275), "night", [A("littlebro", 0, -7, 10, "scream")], cam([0, 2.2, -7], [1.8, 1.6, -0.5], push=0.22),
  vfx=lava_street(True) + [STEAM((0, 0.6, -7), 10, 2.4, "#cfc8c0", 0.5)])
S("glanced", at(280), "night", [A("hero", 0, -6, 15, "worried", look=[0, -0.05])], med(0, -6, push=0.2), vfx=lava_street(True))
S("burning", at(286), "night", [A("hero", 0, -6, 10, "nervous", faces=[(292, "hollowShock")])], cam([0, 4.6, -6], [1.4, 3.4, 4.5], push=0.25, shake=IMPACT(fr(292) - fr(286))),
  vfx=lava_street(True) + [EMBERS((0, 8, -6), 260, 0.3)], sound="hit")
S("understood2", at(302), "night", [A("hero", 0, -6, 10, "hollowShock")], cam([0, 4.7, -6], [0.8, 4.8, 6.5], push=0.3), vfx=lava_street(True) + [EMBERS((0, 8, -6), 260, 0.3)], sound="hit")

# ================================================================ F. the reframe + act (306-391)
S("repeat", at(306), "night", [A("hero", 0, -6, 10, "blank")], close(0, -6, dist=7.5, push=0.2), vfx=lava_street(True))
S("cold", at(310), "night", [A("hero", 0, -6, 10, "worried", faces=[(312, "blank")])], med(0, -6, side=-3, push=0.22), vfx=lava_street(True))
S("shade", at(315), "kitchen", [A("hero", 0, -5, 20, "smug", faces=[(320, "blank")])], med(0, -5, push=0.2))
S("warmfeet", at(327), "night", [A("hero", 0, -6, 10, "angryTalk", clips=[("pointUp", 328)])], close(0, -6, dist=7.5, push=0.25), vfx=lava_street(True))
S("stepdown", at(333), "night", [A("hero", 0, -6, 178, "angryFrown")], cam([0, 3.9, -5], [1.6, 2.8, 5], push=0.28), vfx=lava_street(True))
S("streetstep", at(337), "night", [A("hero", 0, -5, 178, "nervous", faces=[(339, "hollowShock")])], cam([0, 1.6, -5], [1.8, 1.5, 1.5], push=0.25, shake=IMPACT(fr(339) - fr(337))),
  vfx=lava_street(True), sound="hit")
S("sizzle", at(341), "night", [A("hero", 0, -5, 160, "scream", faces=[(341, "blank")])], close(0, -5, dist=7.5, ty=4.6, push=0.15),
  vfx=lava_street(True) + [STEAM((0, 0.5, -5), 10, 2.2, "#f2efe9", 0.5)], sound="hit")
S("nothing", at(342), "night", [A("hero", 0, -5, 160, "blank", faces=[(343, "smug")])], med(0, -5, side=-3, push=0.2), vfx=lava_street(True))
S("around", at(344), "night", [A("hero", 0, -5, 160, "deadpan")], wide(0, -8, side=5, dist=18, h=6, ty=4, push=0.22), vfx=lava_street(True))
S("notfood", at(349), "night", [A("hero", 0, -5, 160, "smug")], close(0, -5, dist=7.5, push=0.18), vfx=lava_street(True))
S("notthere", at(354), "night", [A("hero", 0, -5, 160, "deadpan", faces=[(357, "dotSmile")])], med(0, -5, side=3, push=0.2), vfx=lava_street(True))
S("grabbed", at(360), "night", [A("hero", -2.5, -5, 70, "worried", clips=[("reachForward", 361)]), A("littlebro", 0, -7, -60, "worried", faces=[(363, "blank")])],
  med(-1, -6, side=2, dist=12, push=0.22), vfx=lava_street(True))
S("pulled", at(367), "night", [A("hero", -2.5, -5, 70, "angryTalk", clips=[("handUpQuick", 368)], talk=False), A("littlebro", 0, -6, -40, "blank", faces=[(370, "dotSmile")], clips=[("walk", -1000)], to=[-2.5, -5.2])],
  track([-1, 4.2, -6], [2, 4.4, 5], [0, 0, 1]), vfx=lava_street(True))
S("onestep", at(375), "night", [A("hero", -2.5, -5, 60, "dotSmile"), A("littlebro", -2.5, -6.5, -30, "happyArcs")],
  med(-2, -6, push=0.22), vfx=lava_street(True) + [props(dict(shape="box", pos=[-2.5, 0.8, -8], size=[4.5, 1.6, 2.5], color="#a87a48"))])
S("quiet", at(380), "night", [A("hero", -2.5, -5, 40, "blank"), A("littlebro", -2.5, -6.5, -20, "blank")],
  wide(-1, -9, side=5, dist=20, h=7, ty=4.2, push=0.2), vfx=lava_street(True),
  crowds=[crowd([-14, -24, 14, -9], 40, "water", 0, 0, 13, mood="stunned"), crowd([-14, -24, 14, -9], 28, "fire", 0, 0, 14, mood="stunned")])
S("nomoved", at(388), "night", [A("hero", -2.5, -5, 35, "deadpan")], med(-2, -6, push=0.2), vfx=lava_street(True))

# ================================================================ G. coda (392-424)
S("clapped", at(392), "night", [A("remy", 0, -6, 15, "bigHappy", clips=[("handUpQuick", 393)])], med(0, -6, push=0.22, whip=8), vfx=lava_street(True), sound="whoosh")
S("once", at(395), "night", [A("remy", 0, -6, 15, "laugh", clips=[HELD("handUpQuick")])], close(0, -6, dist=7.5, push=0.18), vfx=lava_street(True))
S("everyclap", at(397), "night", [A("hero", -2.5, -5, 30, "bigHappy", clips=[("armsUp", 398)]), A("remy", 2.5, -6, -20, "laugh", clips=[HELD("cheerLoop")]), A("friendgirl", 5, -6, -25, "bigHappy", clips=[HELD("cheerLoop")])],
  med(0, -6, side=1, dist=13, push=0.22), vfx=lava_street(True),
  crowds=[crowd([-14, -22, 14, -9], 40, "water", 0, 0.8, 13), crowd([-14, -22, 14, -9], 28, "fire", 0, 0.8, 14)])
S("shoesdoor", at(402), "kitchen", [A("hero", 0, -5, 20, "bigHappy", clips=[("wave", 404)], talk=False), A("littlesis", 3, -6, -30, "laugh", clips=[("wave", 405)], talk=False)],
  med(1, -5, push=0.2),
  vfx=[props(dict(shape="box", pos=[-2, 0.3, -3.5], size=[1, 0.55, 0.7], color="#d63a2e", rotY=15), dict(shape="box", pos=[-0.8, 0.3, -3.8], size=[1, 0.55, 0.7], color="#2e7de6", rotY=-10), dict(shape="box", pos=[0.6, 0.3, -3.4], size=[1, 0.55, 0.7], color="#f2f0ee", rotY=30))],
  lookOverrides=LATE_IN)
S("notsockless", at(414), "street", [A("hero", 0, -6, 10, "bigHappy", faces=[(418, "laugh")])], med(0, -6, push=0.22, whip=8),
  crowds=TOWN(15), lookOverrides=LATE, sound="whoosh")
S("first", at(421), "street", [A("hero", 0, -6, 10, "smug")], close(0, -6, dist=7.5, push=0.2), crowds=TOWN(15), lookOverrides=LATE)

# every face must stay alive: a second expression halfway through longer shots
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/floorlava.wav", "names": ["Remy", "Ivy", "Bruno", "Sockless", "Little", "Brother", "Mum", "Dad", "Sister", "Brother"],
         "sfx": ["Sizzle"], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
