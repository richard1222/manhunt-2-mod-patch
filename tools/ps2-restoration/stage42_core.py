#!/usr/bin/env python3
"""Stage42 Saber Safe House cutscene face fix core (2026-12-20).
Pure python. Saber extents regenerated from Stage39 inputs, spliced
into Stage41 base (hash-asserted in build). Stage42 vs Stage41:
head-only cutscene copies (A07_2T e67 Plr_hun_HedA + same variant in
A02/A04/A15/A18) were geometry-clamped by their small container
range (563/1273 verts flattened at up=1.554, sides/back clamped) and
the UV refit anchored eyes at the clamp plane, so the cutscene face
was missing/clipped at the chin. Fix: transplant the sibling full
copy head positions (same vert order/normals) compressed into the
head-only container range, corrected face frame + UV calibration
(symmetric green eyes, centered mouth, small nose), gentler taper
on the compressed copy; atlas eyes/mouth/nose cleaned symmetric.
Credit: Saber head/hair source JustNerro CC-BY. No leaked assets."""
import hashlib, json, math, os, random, shutil, struct, sys, zlib
from collections import Counter, defaultdict

# danny_parse / geometry_writer locations differ local vs Neptune; caller
# inserts paths before importing this module.
import danny_parse as d
import geometry_writer as gw

SECTOR = 2048
DASY_SLOT_ID = {26: 1003, 27: 1039, 28: 1020, 29: 1021,
                36: 1057, 37: 1093, 38: 1074, 39: 1075, 16: 1096, 18: 1001}
# authored global head frame bbox (dep, up, lat)
HEAD_BBOX = ((-0.143, 1.339, -0.157), (0.130, 1.747, 0.172))
QUAD = {'cloth': (2, 34, 30, 62), 'steel': (34, 34, 62, 62),
        'skin': (22, 2, 30, 30), 'navy': (34, 2, 62, 30), 'gold': (2, 62, 30, 63)}

def uvq(quad, u, v):
    x0, y0, x1, y1 = QUAD[quad]
    return (round(x0 + (x1 - x0) * min(1, max(0, u))),
            round(y0 + (y1 - y0) * min(1, max(0, v))))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
def unpack(data):
    if data[:4] == b"Z2HM":
        raw = zlib.decompress(data[8:])
        assert len(raw) == struct.unpack_from("<I", data, 4)[0]
        return raw
    return data
def pack(raw): return b"Z2HM" + struct.pack("<I", len(raw)) + zlib.compress(raw, 9)
def iso_index(f):
    f.seek(16*SECTOR); pvd = f.read(SECTOR); assert pvd[1:6] == b"CD001"
    root = pvd[156:190]; records = {}
    def parse(extent, size, path=""):
        off = 0; f.seek(extent*SECTOR); buf = f.read(size)
        while off < size:
            ln = buf[off]
            if ln == 0: off = ((off//SECTOR)+1)*SECTOR; continue
            rec = buf[off:off+ln]
            ext, sz = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            flags, nl = rec[25], rec[32]; name = rec[33:33+nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                p = path + name; records[p.upper()] = (extent*SECTOR+off, ext, sz, bool(flags & 2))
                if flags & 2: parse(ext, sz, p + "/")
            off += ln
    parse(struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0])
    return records

# ---------- small vec helpers ----------
def vadd(a, b): return tuple(a[i] + b[i] for i in range(3))
def vsub(a, b): return tuple(a[i] - b[i] for i in range(3))
def vmul(a, s): return tuple(a[i] * s for i in range(3))
def vdot(a, b): return sum(a[i] * b[i] for i in range(3))
def vcross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vlen(a): return math.sqrt(vdot(a, a)) or 1.0
def vnorm(a):
    n = vlen(a); return tuple(x / n for x in a)

# ---------- mesh kit (pos dep,up,lat) ----------
class Mesh:
    def __init__(self):
        self.verts = []; self.faces = []; self.strips = []
    def v(self, pos, uv, weights, mat=1):
        ws = sorted(weights, key=lambda x: -x[1])[:2]
        tot = sum(w for _, w in ws) or 1.0
        self.verts.append({"pos": tuple(float(x) for x in pos), "uv_raw": tuple(uv),
                           "slots": {s for s, _ in ws},
                           "infl": [(s, w / tot) for s, w in ws], "mat": mat})
        return len(self.verts) - 1
    def tri(self, a, b, c, mat=1):
        if len({a, b, c}) == 3:
            self.faces.append(([a, b, c], mat)); self.strips.append(([a, b, c], mat))
    def strip(self, ids, mat=1):
        self.strips.append((list(ids), mat))
        for i in range(2, len(ids)):
            a, b, c = ids[i-2], ids[i-1], ids[i]
            if i & 1: a, b = b, a
            if len({a, b, c}) == 3:
                self.faces.append(([a, b, c], mat))

def loft(mesh, rings, seg, mat=1):
    for r in range(len(rings) - 1):
        ids = []
        for i in range(seg + 1):
            j = i % seg
            ids += [rings[r+1][j], rings[r][j]]
        mesh.strip(ids, mat)

def tube(mesh, points, radii, seg, quad, weights, mat=1):
    pts = [tuple(float(x) for x in p) for p in points]; rings = []
    for k, p in enumerate(pts):
        if k == 0: tan = vsub(pts[1], pts[0])
        elif k == len(pts) - 1: tan = vsub(pts[-1], pts[-2])
        else: tan = vsub(pts[k+1], pts[k-1])
        tan = vnorm(tan)
        ref = (1.0, 0, 0) if abs(tan[0]) < 0.9 else (0, 0, 1.0)
        n1 = vnorm(vcross(tan, ref)); n2 = vcross(tan, n1)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            off = vmul(vadd(vmul(n1, math.cos(a)), vmul(n2, math.sin(a))), radii[k])
            w = weights[k] if (isinstance(weights, list) and weights
                               and isinstance(weights[0], list)) else weights
            ring.append(mesh.v(vadd(p, off), uvq(quad, i / seg, k / max(1, len(pts)-1)), w, mat))
        rings.append(ring)
    loft(mesh, rings, seg, mat)
    return rings

# ---------- hand ----------
def build_hand(mesh, side, wrist, axis, hand_slot, fore_slot, mat,
               palm_seg=7, finger_seg=5, scale=1.0, detail=1.0):
    """Steel cuff + tapered palm + 4 fingers + thumb, rigid to hand slot.
    Palm faces thigh, thumb toward +dep, relaxed curl. Retail-sized."""
    W0 = tuple(float(x) for x in wrist)
    A = vnorm(tuple(float(x) for x in axis))
    N = (-0.55, 0.30, side * 0.85)
    N = vnorm(vsub(N, vmul(A, vdot(N, A))))
    W = vnorm(vcross(A, N))
    sgn = 1.0 if W[0] >= 0 else -1.0
    def P(along, across, thick):
        return vadd(W0, vadd(vmul(A, along*scale),
                             vadd(vmul(W, sgn*across*scale), vmul(N, thick*scale))))
    v0, f0 = len(mesh.verts), len(mesh.faces)
    rings = []
    for along, hw, ht, wts in [(-0.038, 0.035, 0.031, [(fore_slot, 0.65), (hand_slot, 0.35)]),
                               (0.012, 0.033, 0.028, [(hand_slot, 1.0)])]:
        ring = []
        for i in range(palm_seg):
            a = 2 * math.pi * i / palm_seg
            ring.append(mesh.v(P(along, hw*math.cos(a), ht*math.sin(a)),
                               uvq('steel', i/palm_seg, 0.3), wts, mat))
        rings.append(ring)
    loft(mesh, rings, palm_seg, mat)
    rings = []
    palm_rows = [(0.004, 0.027, 0.0145), (0.042, 0.0315, 0.014),
                 (0.082, 0.033, 0.0125), (0.091, 0.014, 0.007)]
    if detail < 1.0: palm_rows = [palm_rows[0], palm_rows[2], palm_rows[3]]
    for along, hw, ht in palm_rows:
        ring = []
        for i in range(palm_seg):
            a = 2 * math.pi * i / palm_seg
            ca, sa = math.cos(a), math.sin(a)
            ring.append(mesh.v(P(along,
                                 hw * (1 if ca >= 0 else -1) * abs(ca)**0.75,
                                 ht * (1 if sa >= 0 else -1) * abs(sa)**1.25),
                               uvq('skin', i/palm_seg, along/0.09),
                               [(hand_slot, 1.0)], mat))
        rings.append(ring)
    loft(mesh, rings, palm_seg, mat)
    tips = {}
    for name, across, length in [("index", 0.027, 0.061), ("middle", 0.009, 0.069),
                                 ("ring", -0.009, 0.064), ("pinky", -0.027, 0.050)]:
        base = P(0.080, across, 0.0)
        mid = P(0.080 + length*0.55, across*1.10, -0.009)
        tip = P(0.080 + length*0.96, across*1.22, -0.024)
        if detail < 1.0:
            tube(mesh, [base, tip], [r*scale for r in (0.0092, 0.0045)],
                 finger_seg, 'skin', [(hand_slot, 1.0)], mat)
        else:
            tube(mesh, [base, mid, tip],
                 [r*scale for r in (0.0092, 0.0082, 0.0045)], finger_seg,
                 'skin', [(hand_slot, 1.0)], mat)
        tips[name] = [round(x, 3) for x in tip]
    tbase = P(0.024, 0.030, -0.002)
    tmid = P(0.054, 0.046, -0.006)
    ttip = P(0.080, 0.056, -0.018)
    if detail < 1.0:
        tube(mesh, [tbase, ttip], [r*scale for r in (0.0104, 0.0048)],
             finger_seg, 'skin', [(hand_slot, 1.0)], mat)
    else:
        tube(mesh, [tbase, tmid, ttip],
             [r*scale for r in (0.0104, 0.0092, 0.0048)], finger_seg,
             'skin', [(hand_slot, 1.0)], mat)
    tips["thumb"] = [round(x, 3) for x in ttip]
    return {"side": side, "hand_slot": hand_slot, "fore_slot": fore_slot,
            "wrist": [round(x, 3) for x in W0], "axis": [round(x, 3) for x in A],
            "verts": len(mesh.verts)-v0, "faces": len(mesh.faces)-f0, "tips": tips}

# ---------- head frame / edit / additions ----------
class HeadFrame:
    """Map authored global head frame -> this copy. Bbox affine by
    default; set_face() overrides with portrait-UV face frame (small /
    head-only copies are squashed/clamped, bbox affine misplaces the
    fringe over the eyes)."""
    def __init__(self, pts):
        lo = [min(p[a] for p in pts) for a in range(3)]
        hi = [max(p[a] for p in pts) for a in range(3)]
        alo, ahi = HEAD_BBOX
        self.lo, self.hi = lo, hi
        self.s = [(hi[a]-lo[a]) / (ahi[a]-alo[a]) for a in range(3)]
        self.alo = alo
        self.face = None
    def set_face(self, axis, lat_s, lo_f, hi_f, dep_s):
        self.face = (axis, lat_s, lo_f, hi_f, dep_s)
    def map(self, p):
        if self.face:
            axis, lat_s, lo_f, hi_f, dep_s = self.face
            return (p[0]*dep_s, lo_f + (p[1]-1.42)*(hi_f-lo_f)/0.34,
                    axis + p[2]*lat_s)
        return tuple(self.lo[a] + (p[a]-self.alo[a]) * self.s[a] for a in range(3))
    def up(self, authored_up):
        if self.face:
            lo_f, hi_f = self.face[2], self.face[3]
            return lo_f + (authored_up-1.42)*(hi_f-lo_f)/0.34
        return self.lo[1] + (authored_up-self.alo[1]) * self.s[1]
    def dep(self, authored_dep):
        if self.face: return authored_dep * self.face[4]
        return self.lo[0] + (authored_dep-self.alo[0]) * self.s[0]

def head_edit(uniq_pts, faces, frame, gentle=False):
    """uniq_pts: list of (dep,up,lat). Returns edited list + report.
    Symmetrize front, jaw taper, chin center, smooth hair/back/side."""
    pos = [list(p) for p in uniq_pts]
    orig = [list(p) for p in pos]
    sdep, sup, slat = frame.s
    face_dep = frame.dep(0.03)
    front_dep = frame.dep(0.0)
    # mirror axis from face-front lat extent
    flat = [p[2] for p in pos if p[0] > face_dep and abs(p[2]) < 0.13*slat]
    axis = (min(flat) + max(flat)) / 2 if flat else 0.0
    axis = max(-0.004*slat, min(0.004*slat, axis))
    def is_face(p): return p[0] > face_dep and abs(p[2]-axis) < 0.115*slat
    # symmetrize face-front only (Lane A scope; wider front-hair
    # symmetrize flattened the crown), two passes
    paired_total = 0
    for _ in range(3):
        idx = [i for i, p in enumerate(pos) if p[0] > frame.dep(0.02) and abs(p[2]-axis) < 0.125*slat]
        done = set(); paired = 0
        for i in idx:
            if i in done: continue
            t = (pos[i][0], pos[i][1], 2*axis - pos[i][2])
            best, bd = None, 1e9
            for j in idx:
                if j == i or j in done: continue
                dd = sum((pos[j][a]-t[a])**2 for a in range(3))
                if dd < bd: bd, best = dd, j
            rad = 0.058*slat if pos[i][1] < frame.up(1.54) else 0.040*slat
            if best is not None and bd < rad**2:
                dep = 0.5*(pos[i][0]+pos[best][0]); up = 0.5*(pos[i][1]+pos[best][1])
                lat = 0.5*(abs(pos[i][2]-axis)+abs(pos[best][2]-axis))
                pos[i] = [dep, up, axis + (lat if pos[i][2] >= axis else -lat)]
                pos[best] = [dep, up, axis + (lat if pos[best][2] >= axis else -lat)]
                done.add(i); done.add(best); paired += 1
        paired_total += paired
    # jaw taper + chin center/raise (Stage41: chin slant was unpaired
    # recessed jaw verts; pull lower face to axis, shorten lower face)
    up_chin, up_eye = frame.up(1.46), frame.up(1.60)
    for p in pos:
        if is_face(p):
            t = max(0.0, min(1.0, (up_eye - p[1]) / max(1e-6, up_eye-up_chin)))
            tf = 0.5 if gentle else 1.0
            p[2] = axis + (p[2]-axis) * (1 - tf*(0.44*t*t + 0.10*t))
            if abs(p[2]-axis) < 0.020*slat: p[2] = axis
            if p[1] < frame.up(1.54):
                k = max(0.0, min(1.0, (frame.up(1.54)-p[1]) /
                                 max(1e-6, frame.up(1.54)-frame.up(1.43))))
                p[1] += (0.014 if gentle else 0.028)*sup*k*k  # raise chin/jaw
                p[2] = axis + (p[2]-axis) * (1 - (0.15 if gentle else 0.30)*k*k)  # center chin
                p[0] -= 0.008*sdep*k           # chin back, less muzzle
                if abs(p[2]-axis) < 0.016*slat: p[2] = axis
    # smoothing hair/back/side; pin face, ahoge, lock tips
    adj = defaultdict(set)
    for f in faces:
        for a, b in [(f[0], f[1]), (f[1], f[2]), (f[2], f[0])]:
            adj[a].add(b); adj[b].add(a)
    pin = [is_face(p) or p[1] > frame.up(1.735) or p[1] < frame.up(1.425) for p in pos]
    for _ in range(2):  # Lane A 2 iters; 3 flattened crown/bun
        new = [list(p) for p in pos]
        for i in range(len(pos)):
            if not pin[i] and adj[i]:
                m = [sum(pos[j][a] for j in adj[i]) / len(adj[i]) for a in range(3)]
                new[i] = [pos[i][a] + 0.30*(m[a]-pos[i][a]) for a in range(3)]
        pos = new
    cdep, clat = frame.dep(0.0), axis
    for i in range(len(pos)):
        if not pin[i]:
            pos[i][0] = cdep + (pos[i][0]-cdep) * 1.02
            pos[i][2] = clat + (pos[i][2]-clat) * 1.02
    # crown + bun volume (Lane A fuller hair): lift crown, push bun back/out
    up_crown, up_top = frame.up(1.675), frame.up(1.735)
    for p in pos:
        if up_crown < p[1] <= up_top:
            t = min(1.0, (p[1]-up_crown) / max(1e-6, up_top-up_crown))
            p[1] += 0.008 * sup * t
            p[0] = cdep + (p[0]-cdep) * (1 + 0.015*t)
            p[2] = clat + (p[2]-clat) * (1 + 0.02*t)
        if p[0] < frame.dep(-0.065) and p[1] > frame.up(1.50):
            p[0] += 0.010 * sdep  # compact bun (Stage40 bun dominated profile)
            p[2] = clat + (p[2]-clat) * 0.98
            if p[1] > frame.up(1.60): p[1] += 0.004 * sup
    cap = 0.045 * slat  # Stage40 cap 0.018 was clipping jaw taper
    disp = []
    for i in range(len(pos)):
        delta = [pos[i][a]-orig[i][a] for a in range(3)]
        dn = math.sqrt(sum(x*x for x in delta))
        if dn > cap:
            pos[i] = [orig[i][a] + delta[a]*cap/dn for a in range(3)]
            dn = cap
        disp.append(dn)
    return [tuple(p) for p in pos], {"mirror_axis": round(axis, 4),
            "pairs": paired_total, "pinned": sum(pin),
            "disp_mean": round(sum(disp)/len(disp), 4), "disp_max": round(max(disp), 4)}

def head_additions(mesh, frame, head_slot, mat, gold_uv=False, fringe=True, locks=True, lock_seg=6, hair_extra=True, fringe_lite=False, squashed=False):
    """Lane A fuller hair: 5 narrow fringe wedges angled down from the
    crown covering forehead top (staggered points, not a band), fuller
    front side locks, ahoge tube. Authored global frame."""
    def hair_uv(u, v):
        if gold_uv: return uvq('gold', u, 0.5)
        return (round(2 + 28*u), round(2 + 58*v))
    v0, f0 = len(mesh.verts), len(mesh.faces)
    if fringe:
        wedges = ([(-0.048, 1.650), (0.0, 1.640), (0.048, 1.650)] if fringe_lite else
                  [(-0.072, 1.658), (-0.048, 1.642), (-0.024, 1.654), (0.0, 1.634),
                   (0.024, 1.654), (0.048, 1.642), (0.072, 1.658)])
        seg = 3 if fringe_lite else 5
        for lat, tip_up in wedges:
            drop = abs(lat) * 0.16  # roots arc over crown, not flat band
            pts = [(0.044, 1.716-drop, lat*1.10), (0.078, 1.690-drop*0.7, lat*1.04),
                   (0.096, 1.664, lat*0.99), (0.102, tip_up, lat*0.94)]
            if squashed:
                # Stage42: squashed level copy in Safe House cutscene had
                # fringe covering the bowed face; raise/pull back tips.
                pts = [pts[0], pts[1], (0.086, 1.676, lat*0.99),
                       (0.082, tip_up + 0.028, lat*0.94)]
            radii = [0.021, 0.0205, 0.0165, 0.0025]
            if fringe_lite: pts, radii = [pts[0], pts[2], pts[3]], [radii[0], radii[2], radii[3]]
            rings = []
            for k, p in enumerate(pts):
                r = radii[k]; ring = []
                for i in range(seg):
                    a = 2*math.pi*i/seg
                    off = (0.42*r*math.cos(a), 0, r*math.sin(a))
                    ring.append(mesh.v(frame.map(vadd(p, off)),
                                       hair_uv(i/seg, 0.88-0.16*k),
                                       [(head_slot, 1.0)], mat))
                rings.append(ring)
            loft(mesh, rings, seg, mat)
    for side in ((-1, 1) if locks else ()):
        pts = [(0.034, 1.694, side*0.102), (0.050, 1.602, side*0.110),
               (0.054, 1.514, side*0.106), (0.048, 1.452, side*0.096)]
        radii = [0.028, 0.026, 0.020, 0.006]
        if fringe_lite: pts, radii = [pts[0], pts[1], pts[3]], [radii[0], radii[1], radii[3]]
        rings = []
        for k, p in enumerate(pts):
            r = radii[k]; ring = []
            for i in range(lock_seg):
                a = 2*math.pi*i/lock_seg
                off = (0.65*r*math.cos(a), 0, 0.55*r*math.sin(a))
                ring.append(mesh.v(frame.map(vadd(p, off)),
                                   hair_uv(i/lock_seg, 0.9-0.22*k),
                                   [(head_slot, 1.0)], mat))
            rings.append(ring)
        loft(mesh, rings, lock_seg, mat)
    if hair_extra:  # fuller ahoge over the thin existing spike
        pts = [(0.060, 1.708, 0.0), (0.072, 1.746, -0.003),
               (0.096, 1.766, -0.005), (0.128, 1.752, -0.005)]
        rings = []; aseg = 4 if fringe_lite else 5
        for k, p in enumerate(pts):
            r = [0.008, 0.0068, 0.0048, 0.0015][k]; ring = []
            for i in range(aseg):
                a = 2*math.pi*i/aseg
                off = (r*math.cos(a), 0.35*r*math.sin(a), r*math.sin(a))
                ring.append(mesh.v(frame.map(vadd(p, off)),
                                   hair_uv(i/aseg, 0.85-0.15*k),
                                   [(head_slot, 1.0)], mat))
            rings.append(ring)
        loft(mesh, rings, aseg, mat)
    return {"verts": len(mesh.verts)-v0, "faces": len(mesh.faces)-f0}

# ---------- stripify / pack (corrected parity) ----------
def stripify(verts, faces, tries=24, seam_relax=False):
    """verts: list of dicts with pos/slots. faces: list of [a,b,c].
    Directed-edge continuation with strip parity: next tri index
    len(strip); odd -> face must contain directed edge (b,a),
    even -> (a,b). Prefer seam-consistent candidates (same uv)."""
    pid0, pid = {}, []
    for v in verts:
        pid.append(pid0.setdefault(tuple(round(x, 4) for x in v["pos"]), len(pid0)))
    ef = defaultdict(list)
    for fi, f in enumerate(faces):
        pf = [pid[i] for i in f]
        for a, b in [(pf[0], pf[1]), (pf[1], pf[2]), (pf[2], pf[0])]:
            ef[(a, b)].append(fi)
    def one(order):
        used = [False]*len(faces); strips = []
        for start in order:
            if used[start]: continue
            used[start] = True; strip = list(faces[start])
            while len(strip) < 36:
                a, b = pid[strip[-2]], pid[strip[-1]]
                key = (b, a) if len(strip) & 1 else (a, b)
                nxt, best = None, -1e9
                for fi in ef.get(key, []):
                    if used[fi]: continue
                    cand = [x for x in faces[fi] if pid[x] not in (a, b)]
                    if len(cand) != 1: continue
                    c = pid[cand[0]]
                    # seam consistency HARD constraint: face instances of
                    # a/b must match strip instances' uv+slots, else the
                    # shared strip verts smear texture across the seam
                    finst = {pid[x]: x for x in faces[fi]}
                    def uv_ok(u1, u2):
                        if u1 == u2: return True
                        if not seam_relax: return False
                        return (u1[0]//32, u1[1]//32) == (u2[0]//32, u2[1]//32)
                    if not uv_ok(verts[finst[a]].get("uv_raw"), verts[strip[-2]].get("uv_raw")): continue
                    if not uv_ok(verts[finst[b]].get("uv_raw"), verts[strip[-1]].get("uv_raw")): continue
                    if verts[finst[a]]["slots"] != verts[strip[-2]]["slots"]: continue
                    if verts[finst[b]]["slots"] != verts[strip[-1]]["slots"]: continue
                    nkey = (b, c) if (len(strip)+1) & 1 else (c, b)
                    score = sum(1 for fj in ef.get(nkey, []) if not used[fj] and fj != fi)
                    if score > best: best, nxt = score, (fi, cand[0])
                if nxt is None: break
                used[nxt[0]] = True; strip.append(nxt[1])
            strips.append(strip)
        return strips
    orders = [list(range(len(faces)))]
    rng = random.Random(7)
    for _ in range(tries-1):
        o = list(range(len(faces))); rng.shuffle(o); orders.append(o)
    best = None
    for o in orders:
        strips = one(o)
        batches = pack_batches(verts, strips)
        cost = sum(len(b) for b in batches)
        if best is None or cost < best[0]: best = (cost, strips, batches)
    return best  # cost, strips, batches

def _join(cur, strip):
    # degenerate bridge; first real tri (s0,s1,s2) must land on even index
    if len(cur) % 2 == 0:
        return cur + [cur[-1], strip[0]] + list(strip)
    return cur + [cur[-1], strip[0], strip[0]] + list(strip)

def pack_batches(verts, strips):
    # split strips so each piece uses <=8 palette slots and <=36 verts
    split = []
    for strip in strips:
        strip = list(strip)
        while strip:
            slots = set(); n = 0
            for i in strip:
                if n >= 36 or len(slots | verts[i]["slots"]) > 8: break
                slots |= verts[i]["slots"]; n += 1
            if n < 3: n = min(3, len(strip))
            if n < len(strip) and n % 2 == 1 and n > 3: n -= 1  # winding parity
            split.append(strip[:n])
            if n >= len(strip): break
            strip = strip[n-2:]
    strips = split; split = strips
    batches = []  # [ids, slots]
    for strip in sorted(split, key=lambda s: -len(s)):
        slots = set()
        for i in strip: slots |= verts[i]["slots"]
        best = None
        for i, (cur, cslots) in enumerate(batches):
            if len(cslots | slots) > 8: continue
            j = _join(cur, strip)
            if len(j) <= 36 and (best is None or len(j) > len(best[1])):
                best = (i, j)
        if best: batches[best[0]] = [best[1], batches[best[0]][1] | slots]
        else: batches.append([list(strip), set(slots)])
    return [b[0] for b in batches]

def smooth_normals(verts, faces):
    n = [[0.0, 0.0, 0.0] for _ in verts]
    # weld by position for averaging
    pid0, pid = {}, []
    for v in verts:
        pid.append(pid0.setdefault(tuple(round(x, 4) for x in v["pos"]), len(pid0)))
    wn = [[0.0, 0.0, 0.0] for _ in range(len(pid0))]
    for f in faces:
        p = [verts[i]["pos"] for i in f]
        fn = vcross(vsub(p[1], p[0]), vsub(p[2], p[0]))
        for i in f:
            for a in range(3): wn[pid[i]][a] += fn[a]
    for i, v in enumerate(verts):
        m = wn[pid[i]]; ln = vlen(m)
        v["normal"] = tuple(x/ln for x in m) if ln > 1e-9 else (0, 0, 1)

# ---------- atlas / TXD (stage37 proven codec) ----------
HEAD_PAL = [(255,255,255),(255,232,205),(248,205,170),(238,184,150),
            (140,230,160),(255,216,112),(252,202,82),(20,150,70),
            (244,190,70),(236,180,64),(229,170,58),(221,161,54),
            (211,151,50),(201,141,48),(187,129,44),(25,18,14)]
HEAD_PAL = [p + (128,) for p in HEAD_PAL]

def paint_head(idx, w, h):
    """Portrait v40: smaller symmetric green eyes, thin straight brows,
    no blush, Lane A deep scalloped fringe covering forehead top
    (gentler v40 scallop exposed a bald skin crown). Hair half untouched."""
    assert (w, h) == (128, 128)
    out = list(idx)
    for y in range(0, 64):
        for x in range(64, 128):
            out[y*w+x] = 2
    for y in range(64, 128):
        for x in range(64, 128):
            lat = (x - 68) / 56 * 0.20 - 0.10; v = (124 - y) / 56
            c = 2
            if abs(lat) < 0.045 and 0.32 < v < 0.80: c = 1
            if abs(lat) > 0.080 and 0.22 < v < 0.68: c = 3  # side shadow slims face
            if abs(lat) > 0.088: c = 9
            if abs(lat) > 0.098: c = 12
            fringe = 0.765 - 0.045 * math.cos(lat / 0.10 * math.pi * 2.5)
            if v > fringe: c = 8
            if v > fringe + 0.05: c = 6
            if v > 0.95: c = 5
            if v < 0.09: c = 3
            if v < 0.035: c = 2
            if abs(lat) < 0.0038 and 0.40 < v < 0.465: c = 3    # nose bridge
            if ((abs(lat)-0.0052)/0.0028)**2 + ((v-0.398)/0.007)**2 < 1: c = 3  # nostrils
            if (lat/0.016)**2 + ((v - 0.238)/0.005)**2 < 1: c = 14  # mouth corners
            if (lat/0.013)**2 + ((v - 0.238)/0.0085)**2 < 1: c = 15  # mouth center
            for s in (-1, 1):
                ex, ev = s*0.040, 0.555
                d_eye = ((lat-ex)/0.018)**2 + ((v-ev)/0.050)**2
                if d_eye < 1.35: c = 15
                if d_eye < 1.0: c = 0
                d_iris = ((lat-ex)/0.012)**2 + ((v-ev)/0.043)**2
                if d_iris < 1.0: c = 7
                if d_iris < 0.40: c = 4
                if ((lat-ex)/0.0058)**2 + ((v-ev)/0.023)**2 < 1: c = 15
                if ((lat-ex+0.005)/0.004)**2 + ((v-ev-0.022)/0.013)**2 < 1: c = 0
                if d_eye < 1.35 and v > ev + 0.043: c = 15       # upper lash
                if d_eye < 1.18 and v < ev - 0.047: c = 15       # lower lash
                brow_v = 0.685 - abs(lat - ex) * 0.18            # thin straight brow
                if abs(lat - ex) < 0.023 and abs(v - brow_v) < 0.008: c = 14
            out[y*w+x] = c
    return out

def paint_body(idx, w, h):
    """Skin quadrant solid pale (real fingers now; no groove stripes)."""
    assert (w, h) == (256, 256)
    out = list(idx)
    for y in range(128, 256):
        for x in range(0, 128):
            out[y*w+x] = 0
    return out

class TCDT:
    def __init__(self, raw):
        self.raw = bytes(raw)
        magic, self.version, self.size, self.reloc_off, dup, self.count = struct.unpack_from("<4s5I", raw, 0)
        assert magic == b"TCDT" and self.size == len(raw) and self.reloc_off == dup
        self.reloc = list(struct.unpack_from("<%dI" % self.count, raw, self.reloc_off))
        self.obj = bytearray(raw[:self.reloc_off]); self.tex_count = self.u32(0x20)
        entries, cur = [], self.u32(0x24)
        while cur != 0x24:
            assert 0 < cur < self.reloc_off and cur not in entries
            entries.append(cur); cur = self.u32(cur)
        assert len(entries) == self.tex_count; self.entries = entries
    def u32(self, o): return struct.unpack_from("<I", self.obj, o)[0]
    def name(self, b): return bytes(self.obj[b+8:b+72]).split(b"\x00")[0].decode("latin1")
    def fields(self, b):
        return {"width": self.u32(b+0x48), "height": self.u32(b+0x4C), "fmt": self.u32(b+0x50),
                "mips": self.u32(b+0x5C) & 0xFF, "pix": self.u32(b+0x60), "pal": self.u32(b+0x64)}
    def rebuild(self):
        total = len(self.obj) + len(self.reloc)*4; out = bytearray(total)
        out[:len(self.obj)] = self.obj
        struct.pack_into("<4s5I", out, 0, b"TCDT", self.version, total, len(self.obj), len(self.obj), len(self.reloc))
        if self.reloc: struct.pack_into("<%dI" % len(self.reloc), out, len(self.obj), *self.reloc)
        return bytes(out)

def _swz(x, y, w):
    log2w = int(math.log2(w)); y1, y2 = (y >> 1) & 1, (y >> 2) & 1
    xp = x ^ ((y1 ^ y2) << 2); nx = (xp & 7) | ((xp >> 1) & ~7)
    s = y1 | (((xp >> 3) & 1) << 1) | (nx << 2) | ((y & 1) << (log2w + 1))
    s &= (1 << (log2w + 2)) - 1
    return (y & ~3) * w + s
def unswizzle(src, w, h): return [src[_swz(x, y, w)] for y in range(h) for x in range(w)]
def swizzle(idx, w, h):
    out = [0]*(w*h)
    for y in range(h):
        for x in range(w): out[_swz(x, y, w)] = idx[y*w+x]
    return out
def txd_decode(t, b):
    f = t.fields(b); w, h, fmt = f["width"], f["height"], f["fmt"]; size = w*h*fmt//8
    block = bytes(t.obj[f["pix"]:f["pix"]+size]); src = []
    if fmt == 4:
        for byte in block: src += [byte & 15, byte >> 4]
    else: src = list(block)
    idx = unswizzle(src, w, h); npal = 16 if fmt == 4 else 256
    pal = [tuple(t.obj[f["pal"]+i*4:f["pal"]+i*4+4]) for i in range(npal)]
    return idx, pal, w, h, fmt, block
def txd_encode(idx, w, h, fmt):
    src = swizzle(idx, w, h)
    if fmt == 4: return bytes((src[i] & 15) | ((src[i+1] & 15) << 4) for i in range(0, len(src), 2))
    return bytes(src)
def downscale(idx, pal, w, h, region=None, priority=()):
    w2, h2 = w//2, h//2; used = sorted(set(idx)); out = []
    for y in range(h2):
        for x in range(w2):
            block = [idx[(2*y+dy)*w + 2*x+dx] for dy in (0, 1) for dx in (0, 1)]
            if region and region[0] <= 2*x < region[2] and region[1] <= 2*y < region[3]:
                hit = next((p for p in priority if p in block), None)
                if hit is not None:
                    out.append(hit); continue
            r = g = b = 0
            for i in block:
                p = pal[i]; r += p[0]; g += p[1]; b += p[2]
            r //= 4; g //= 4; b //= 4
            out.append(min(used, key=lambda i: (pal[i][0]-r)**2 + (pal[i][1]-g)**2 + (pal[i][2]-b)**2))
    return out, w2, h2

def repaint_txd(data):
    raw = unpack(data); t = TCDT(raw); assert t.rebuild() == raw
    painted = []
    for b in t.entries:
        name = t.name(b)
        is_head = "player" in name and "hed" in name
        is_body = "player" in name and ("bod" in name or "safehouse" in name)
        if not (is_head or is_body): continue
        idx, pal, w, h, fmt, block = txd_decode(t, b)
        assert fmt == 4 and txd_encode(idx, w, h, fmt) == block, name
        if is_head:
            nidx, npal = paint_head(idx, w, h), HEAD_PAL
            region, prio = (w//2, h//2, w, h), (15, 7, 4, 0, 3)
        else:
            nidx, npal = paint_body(idx, w, h), pal
            region, prio = None, ()
        f = t.fields(b)
        t.obj[f["pal"]:f["pal"]+64] = b"".join(bytes(p) for p in npal)
        off, cw, ch, cidx, creg = f["pix"], w, h, nidx, region
        mip_counts = []
        for lv in range(f["mips"]):
            blk = txd_encode(cidx, cw, ch, fmt)
            if cw >= 16:
                srcb = []
                for byte in blk: srcb += [byte & 15, byte >> 4]
                assert unswizzle(srcb, cw, ch) == cidx, (name, lv, cw)
                t.obj[off:off+len(blk)] = blk
            mip_counts.append({str(k): v for k, v in Counter(cidx).most_common()
                               if k in (15, 7, 0, 4)})
            off += cw*ch*fmt//8
            if lv + 1 < f["mips"]:
                cidx, cw, ch = downscale(cidx, npal, cw, ch, creg, prio)
                if creg: creg = (creg[0]//2, creg[1]//2, creg[2]//2, creg[3]//2)
        painted.append({"name": name, "mips": f["mips"], "feature_counts_per_mip": mip_counts})
    if not painted: return data, []
    new_raw = t.rebuild(); assert len(new_raw) == len(raw)
    t2 = TCDT(new_raw); assert t2.rebuild() == new_raw
    return pack(new_raw), painted

# ---------- DFF geometry rebuild ----------
def skin_word(slot, weight):
    return struct.unpack("<I", struct.pack("<f", weight))[0] & 0xFFFFFF00 | (slot * 4)

def encode_vert(v, scale, trans, perm):
    """v: dict pos(dep,up,lat) or pos_raw exact, uv_raw, normal_raw or
    normal, color_raw, skin_words or infl. Returns gw batch vert dict."""
    if "pos_raw_exact" in v:
        raw = v["pos_raw_exact"]
    else:
        dep, up, lat = v["pos"]
        npos = (lat, up, dep) if perm else (dep, up, lat)
        raw = tuple(max(-32000, min(32000, round((npos[a]-trans[a])/scale[a]*32768.0)))
                    for a in range(3))
    if "normal_raw_exact" in v:
        nr = v["normal_raw_exact"]
    else:
        dep, up, lat = v.get("normal", (0, 0, 1))
        nn = (lat, up, dep) if perm else (dep, up, lat)
        nr = tuple(max(-127, min(127, round(x*127))) for x in nn)
    if "skin_words_exact" in v:
        sw = v["skin_words_exact"]
    else:
        words = [0, 0, 0, 0]
        for j, (s, w) in enumerate(v["infl"][:2]):
            words[j] = skin_word(s, w)
        sw = tuple(words)
    return {"pos_raw": raw, "uv_raw": tuple(v["uv_raw"]), "normal_raw": nr,
            "color_raw": tuple(v.get("color_raw", (0, 0, 0, 128))),
            "skin_words": sw}

def build_geometry_preserve(parts, template_geom, scale, trans):
    """parts: [{material, uv_scale, batches(encoded), descriptor(bytes48) or None}]
    Header/descriptors preserved from template where given."""
    streams = [gw.build_part_stream(p["batches"]) for p in parts]
    first = 80 + len(parts) * 48
    size = first + sum(len(s) for s in streams)
    hdr = bytearray(template_geom[:80])
    struct.pack_into("<I", hdr, 16, (len(parts) << 20) | size)
    struct.pack_into("<H", hdr, 26, first)
    struct.pack_into("<3f", hdr, 40, *scale)
    struct.pack_into("<3f", hdr, 52, *trans)
    assert hdr[64:68] == b"D2SP"
    out = bytearray(hdr); rel = 0
    for p, s in zip(parts, streams):
        row = bytearray(p["descriptor"]) if p.get("descriptor") else bytearray(template_geom[80:128])
        struct.pack_into("<2f", row, 16, *p["uv_scale"])
        struct.pack_into("<I", row, 28, rel)
        struct.pack_into("<H", row, 34, p["material"])
        out += row; rel += len(s)
    for s in streams: out += s
    assert len(out) == size
    return bytes(out)

def part_faces_from_batches(part):
    """Faces per batch (degenerate-filtered, parser winding)."""
    vs = part["vertices"]; out = []; base = 0
    for n in part["batches"]:
        bf = []
        for idx in range(2, n):
            a, b, c = base+idx-2, base+idx-1, base+idx
            if idx & 1: a, b = b, a
            pa, pb, pc = vs[a]["pos"], vs[b]["pos"], vs[c]["pos"]
            if pa != pb and pb != pc and pa != pc:
                bf.append([a, b, c])
        out.append(bf); base += n
    return out

def edit_object_geometry(raw, entry, obj, label, params):
    """Rebuild one Saber object geometry. Returns (new_raw, stats) or
    (raw, None) if nothing to do. raw: bytes (unpacked PMLC)."""
    g = obj["geometry"]; names = [m["name"] for m in obj["materials"]]
    if not g or not any("player_" in x for x in names): return raw, None
    scale, trans = g["scale"], g["translation"]
    perm = 0.5 < scale[0] < 1.5
    pal = {p["index"]: p["bone_id"] for p in entry["palette"]}
    slot_of = {v: k for k, v in pal.items()}
    def slot_for(bid, dasy_slot):
        return slot_of.get(bid, dasy_slot)
    hand_slots = {slot_for(1021, 29): -1, slot_for(1075, 39): 1}
    fore_slots = {-1: slot_for(1020, 28), 1: slot_for(1074, 38)}
    def p3(v):
        q = v["pos"]; return (q[2], q[1], q[0]) if perm else q
    # classify parts
    part_info = []
    for pi, part in enumerate(g["parts"]):
        mn = names[part["material"]] if part["material"] < len(names) else ""
        vs = part["vertices"]; pts = [p3(v) for v in vs]
        up_min = min(p[1] for p in pts); up_max = max(p[1] for p in pts)
        is_player = "player_" in mn
        is_head = is_player and ("hed" in mn or (len(vs) >= 800 and up_min > 1.25))
        part_info.append({"pi": pi, "mn": mn, "player": is_player, "head": is_head,
                          "up_min": up_min, "up_max": up_max, "pts": pts})
    if not any(x["player"] for x in part_info): return raw, None
    # hand/fore centroids from body parts (dominant slot, unique pos)
    cent = {}
    for info, part in zip(part_info, g["parts"]):
        if not info["player"] or info["head"]: continue
        for v in part["vertices"]:
            infl = v.get("influences") or []
            if not infl: continue
            s, w = max(infl, key=lambda x: x[1])
            kind = None
            if s in hand_slots: kind = ("hand", hand_slots[s])
            elif s in fore_slots.values():
                kind = ("fore", -1 if s == fore_slots[-1] else 1)
            if kind:
                cent.setdefault(kind, set()).add(tuple(round(x, 4) for x in p3(v)))
    cent = {k: tuple(sum(p[a] for p in pts)/len(pts) for a in range(3))
            for k, pts in cent.items()}
    stats = {"label": label, "parts": [], "hands": [], "head": None,
             "strip_verts_before": sum(len(p["vertices"]) for p in g["parts"])}
    parts_out = []
    template_geom = raw[g["geom_off"]:g["geom_off"]+g["size"]]
    bod_mat = None; hed_mat = None
    for info, part in zip(part_info, g["parts"]):
        if info["player"] and not info["head"]: bod_mat = part["material"]
        if info["head"]: hed_mat = part["material"]
    for info, part in zip(part_info, g["parts"]):
        desc = template_geom[80+info["pi"]*48:80+(info["pi"]+1)*48]
        vs = part["vertices"]
        if not info["player"]:
            # exact keep: batches as-is
            batches, base = [], 0
            for n in part["batches"]:
                batches.append([encode_vert(
                    {"pos_raw_exact": v["pos_raw"], "uv_raw": v["uv_raw"],
                     "normal_raw_exact": v["normal_raw"],
                     "color_raw": v.get("color_raw", (0, 0, 0, 128)),
                     "skin_words_exact": v["skin_words"]}, scale, trans, perm)
                    for v in vs[base:base+n]])
                base += n
            parts_out.append({"material": part["material"], "uv_scale": part["uv_scale"],
                              "batches": batches, "descriptor": desc})
            stats["parts"].append({"pi": info["pi"], "mn": info["mn"], "keep": True,
                                   "verts": len(vs)})
            continue
        # player part: build vert dicts in dep/up/lat frame
        verts = []
        for v in vs:
            infl = v.get("influences") or []
            verts.append({"pos": p3(v), "uv_raw": tuple(v["uv_raw"]),
                          "slots": {s for s, w in infl}, "infl": list(infl),
                          "color_raw": v.get("color_raw", (0, 0, 0, 128)),
                          "normal_raw_exact": v["normal_raw"],
                          "skin_words_exact": v["skin_words"],
                          "pos_raw_exact": v["pos_raw"]})
        faces = [f for bf in part_faces_from_batches(part) for f in bf]
        pstat = {"pi": info["pi"], "mn": info["mn"], "head": info["head"],
                 "verts_before": len(vs), "faces_before": len(faces)}
        if info["head"]:
            frame = HeadFrame(info["pts"]); uv_cal = None
            if "hed" in info["mn"]:
                sel0 = [v for v in verts if v["uv_raw"][0] >= 34
                        and v["uv_raw"][1] <= 30 and v["pos"][0] > 0.02]
                if len(sel0) > 20:
                    def regress(xs, ys):
                        n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
                        den = sum((x-mx)**2 for x in xs) or 1
                        slope = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/den
                        return slope, my - slope*mx
                    su, iu = regress([v["pos"][2] for v in sel0],
                                     [v["uv_raw"][0] for v in sel0])
                    sv, iv = regress([v["pos"][1] for v in sel0],
                                     [v["uv_raw"][1] for v in sel0])
                    if su > 20 and sv > 5:
                        axis_f = (48 - iu) / su
                        lo_f = (2 - iv) / sv; hi_f = (30 - iv) / sv
                        dep_s = max(v["pos"][0] for v in sel0) / 0.125
                        frame.set_face(axis_f, 132.0/su, lo_f, hi_f, dep_s)
                        uv_cal = (su, sv)
            else:
                frame.set_face(0.0, 1.0, 1.40, 1.63, 1.0)  # A04 bod-head
            # Stage42: head-only cutscene copy (Plr_hun_HedA, brow/lip/jaw
            # palette) geometry was clamped by its small container range
            # in Stage39 (lower face/sides/back flattened, eyes anchored
            # at the clamp plane -> no face in cutscene). Transplant the
            # sibling full-copy head positions (same vert order/normals,
            # verified in edit_dff) compressed into the container range,
            # with a face frame/UV calibration for the compressed copy.
            gentle = False
            head_only_clamped = (info["up_min"] > 1.50
                                 and info["up_max"] - info["up_min"] < 0.25
                                 and "hed" in info["mn"])
            ref = params.get("_ref_head_pos")
            if head_only_clamped and ref and len(ref) == len(verts):
                for v, rp in zip(verts, ref):
                    v["pos"] = (rp[0]*0.75 + 0.015,
                                1.555 + (rp[1] - 1.432)*0.88,
                                rp[2]*0.56)
                    v.pop("pos_raw_exact", None)
                frame = HeadFrame([v["pos"] for v in verts])
                frame.set_face(0.0, 0.65, 1.534, 1.712, 0.75)
                uv_cal = (255.0, 185.0); gentle = True
                stats["head_only_transplant"] = True
            elif head_only_clamped:
                # fallback: UV/frame correction only on surviving slab
                frame.set_face(0.0, 132.0/170.0, 1.534, 1.757, 0.96)
                uv_cal = (170.0, 120.0); gentle = True
                stats["head_only_transplant"] = False
            # unique positions
            uniq, remap = {}, []
            for v in verts:
                key = tuple(round(x, 4) for x in v["pos"])
                if key not in uniq: uniq[key] = len(uniq)
                remap.append(uniq[key])
            uniq_pts = [None]*len(uniq)
            for key, i in uniq.items(): uniq_pts[i] = key
            uniq_faces = []
            seen_f = set()
            for f in faces:
                uf = tuple(remap[i] for i in f)
                if len(set(uf)) == 3 and uf not in seen_f:
                    seen_f.add(uf); uniq_faces.append(list(uf))
            edited, hrep = head_edit(uniq_pts, uniq_faces, frame, gentle=gentle)
            for i, v in enumerate(verts):
                v["pos"] = edited[remap[i]]
                v.pop("pos_raw_exact", None)
            # face UV refit (portrait quadrant verts only; skip bod-mat head)
            uv_refit = 0
            if "hed" in info["mn"] and uv_cal:
                # Stage41 forced-center symmetric refit: Stage40 regressed
                # UV on taper-edited positions, shifting mouth off-center.
                su, sv = uv_cal; axis = hrep["mirror_axis"]
                eye_up = frame.up(1.608)
                face_dep = frame.dep(0.03)
                for i, v in enumerate(verts):
                    # portrait verts, plus jaw-seam verts (hair-UV verts on
                    # the low front face that showed as gold/green jaw strip)
                    if (((v["uv_raw"][0] >= 34 and v["uv_raw"][1] <= 30)
                            or (v["pos"][1] < frame.up(1.60)
                                and abs(v["pos"][2]-axis) < 0.10*frame.s[2]
                                and v["pos"][0] > frame.dep(-0.01)))
                            and v["pos"][0] > frame.dep(-0.01)
                            and abs(v["pos"][2]-axis) < 0.13*frame.s[2]):
                        uvx = max(34, min(62, round(48 + su*(v["pos"][2]-axis))))
                        uvy = max(2, min(30, round(17.5 + sv*(v["pos"][1]-eye_up))))
                        if (uvx, uvy) != v["uv_raw"]:
                            v["uv_raw"] = (uvx, uvy); uv_refit += 1
            # smooth normals (welded)
            for v in verts: v.pop("normal_raw_exact", None)
            smooth_normals(verts, faces)
            # head slot = dominant slot
            dom = Counter()
            for v in verts:
                if v["infl"]: dom[max(v["infl"], key=lambda x: x[1])[0]] += 1
            head_slot = dom.most_common(1)[0][0] if dom else 18
            stats["head"] = {"frame_s": [round(x, 3) for x in frame.s],
                             "head_slot": head_slot, "uv_refit": uv_refit, **hrep}
            stats["_head_frame"] = frame; stats["_head_slot"] = head_slot
            stats["_head_gold"] = "hed" not in info["mn"]
        if info["head"]:
            if not faces:
                pstat["dropped"] = True; stats["parts"].append(pstat); continue
            cost, strips, batches = stripify(verts, faces, tries=params.get("tries", 24), seam_relax=params.get("seam_relax", False))
            enc_batches = [[encode_vert(verts[i], scale, trans, perm) for i in b]
                           for b in batches]
            pstat.update({"faces_after": len(faces), "strips": len(strips),
                          "strip_verts_after": cost, "batches": len(batches)})
            parts_out.append({"material": part["material"], "uv_scale": part["uv_scale"],
                              "batches": enc_batches, "descriptor": desc})
            stats["parts"].append(pstat)
            continue
        # body part: keep unaffected batches exact; re-stripify only
        # batches containing mitten faces (remaining faces)
        def hw(v):
            return max([w for s, w in v["infl"] if s in hand_slots], default=0)
        batch_faces = part_faces_from_batches(part)
        enc_batches = []; redo_faces = []; removed = 0; kept_batches = 0
        base = 0
        for n, bf in zip(part["batches"], batch_faces):
            mf = [f for f in bf if max(hw(verts[i]) for i in f) > 0.5]
            if not mf:
                enc_batches.append([encode_vert(verts[i], scale, trans, perm)
                                    for i in range(base, base+n)])
                kept_batches += 1
            else:
                removed += len(mf)
                redo_faces += [f for f in bf if max(hw(verts[i]) for i in f) <= 0.5]
            base += n
        pstat["mitten_faces_removed"] = removed
        pstat["kept_batches"] = kept_batches
        faces_after = sum(len(bf) for bf in batch_faces) - removed
        if redo_faces:
            for v in verts: v.pop("pos_raw_exact", None)
            cost, strips, batches = stripify(verts, redo_faces,
                                             tries=params.get("tries", 24),
                                             seam_relax=params.get("seam_relax", False))
            enc_batches += [[encode_vert(verts[i], scale, trans, perm) for i in b]
                            for b in batches]
            pstat["redo_strips"] = len(strips)
        if not enc_batches:
            pstat["dropped"] = True; stats["parts"].append(pstat); continue
        cost = sum(len(b) for b in enc_batches)
        # cheaper-of: full part re-stripify (small variants are bloated)
        all_kept = [f for bf in batch_faces for f in bf
                    if max(hw(verts[i]) for i in f) <= 0.5]
        if all_kept and params.get("body_restripify", True):
            for v in verts: v.pop("pos_raw_exact", None)
            c2, s2, b2 = stripify(verts, all_kept, tries=params.get("tries", 24), seam_relax=params.get("seam_relax", False))
            if c2 < cost:
                enc_batches = [[encode_vert(verts[i], scale, trans, perm) for i in b]
                               for b in b2]
                pstat["body_restripified"] = {"from": cost, "to": c2}
                cost = c2
        pstat.update({"faces_after": faces_after,
                      "strip_verts_after": cost, "batches": len(enc_batches)})
        parts_out.append({"material": part["material"], "uv_scale": part["uv_scale"],
                          "batches": enc_batches, "descriptor": desc})
        stats["parts"].append(pstat)
    # append hands
    if bod_mat is not None and any(("hand", s) in cent and ("fore", s) in cent
                                   for s in (-1, 1)):
        mesh = Mesh()
        for side in (-1, 1):
            if ("hand", side) not in cent or ("fore", side) not in cent: continue
            fc, hc = cent[("fore", side)], cent[("hand", side)]
            axis = vnorm(vsub(hc, fc))
            wrist = vadd(fc, vmul(axis, params.get("wrist_dist", 0.155)))
            hstat = build_hand(mesh, side, wrist, axis,
                               [s for s, sd in hand_slots.items() if sd == side][0],
                               fore_slots[side], bod_mat,
                               palm_seg=params.get("palm_seg", 7),
                               finger_seg=params.get("finger_seg", 5), detail=params.get("hand_detail", 1.0))
            hstat["fore_cent"] = [round(x, 3) for x in fc]
            hstat["hand_cent"] = [round(x, 3) for x in hc]
            stats["hands"].append(hstat)
        smooth_normals(mesh.verts, [f for f, m in mesh.faces])
        batches = pack_batches(mesh.verts, [s for s, m in mesh.strips])
        enc = [[encode_vert(mesh.verts[i], scale, trans, perm) for i in b]
               for b in batches]
        desc = None
        for info, part in zip(part_info, g["parts"]):
            if part["material"] == bod_mat:
                desc = template_geom[80+info["pi"]*48:80+(info["pi"]+1)*48]; break
        parts_out.append({"material": bod_mat, "uv_scale": [2.0, 2.0],
                          "batches": enc, "descriptor": desc})
        stats["hand_strip_verts"] = sum(len(b) for b in batches)
    # append head additions
    if stats.get("_head_frame") is not None and hed_mat is not None:
        mesh = Mesh()
        astat = head_additions(mesh, stats["_head_frame"], stats["_head_slot"],
                               hed_mat, gold_uv=stats["_head_gold"],
                               fringe=params.get("fringe", True), locks=params.get("locks", True), lock_seg=params.get("lock_seg", 6),
                               hair_extra=params.get("hair_extra", True),
                               fringe_lite=params.get("fringe_lite", False),
                               squashed=(stats["_head_frame"].s[1] < 0.80
                                         and not params.get("fringe_lite", False)))
        if mesh.verts:
            smooth_normals(mesh.verts, [f for f, m in mesh.faces])
            batches = pack_batches(mesh.verts, [s for s, m in mesh.strips])
            enc = [[encode_vert(mesh.verts[i], scale, trans, perm) for i in b]
                   for b in batches]
            desc = None
            for info, part in zip(part_info, g["parts"]):
                if part["material"] == hed_mat:
                    desc = template_geom[80+info["pi"]*48:80+(info["pi"]+1)*48]; break
            parts_out.append({"material": hed_mat, "uv_scale": [2.0, 2.0],
                              "batches": enc, "descriptor": desc})
            stats["head_additions"] = {**astat,
                                       "strip_verts": sum(len(b) for b in batches)}
        else:
            stats["head_additions"] = {**astat, "strip_verts": 0}
    stats.pop("_head_frame", None); stats.pop("_head_slot", None)
    stats.pop("_head_gold", None)
    stats["strip_verts_after"] = sum(len(b) for p in parts_out for b in p["batches"])
    new_geom = build_geometry_preserve(parts_out, template_geom, scale, trans)
    stats["geom_before"] = g["size"]; stats["geom_after"] = len(new_geom)
    new_raw = gw.replace_geometry(raw, g["geom_off"], g["size"], new_geom)
    return new_raw, stats

def edit_dff(data, label, params=None):
    params = params or {}
    packed = data[:4] == b"Z2HM"
    raw = unpack(data)
    # find target objects first (entry, obj indices), then splice one by
    # one with reparse (offsets shift)
    entries = d.parse_model(d.PMLC(raw))
    targets = []
    for ei, e in enumerate(entries):
        mats_all = [m["name"] for o in e["objects"] for m in o["materials"]]
        if not any("player_" in x for x in mats_all): continue
        if any("Photo" in x for x in mats_all): continue
        for oi, o in enumerate(e["objects"]):
            names = [m["name"] for m in o["materials"]]
            if o["geometry"] and any("player_" in x for x in names):
                # skip strap/bag-only objects (no head, no hand verts)
                has_head = any("hed" in x for x in names)
                pal = {p["index"]: p["bone_id"] for p in e["palette"]}
                hand_ids = {1021, 1075}
                has_hand = False
                for part in o["geometry"]["parts"]:
                    for v in part["vertices"]:
                        for s, w in v.get("influences", []):
                            if pal.get(s) in hand_ids or (not pal and s in (29, 39)):
                                has_hand = True
                if has_head or has_hand or len(o["geometry"]["parts"]) > 3:
                    targets.append((ei, oi))
    stats = {"label": label, "objects": [], "targets": targets}
    # Stage42: reference head positions for head-only clamped copies.
    # Sibling full copy in same file, head part same vert count and
    # >=90% identical normals (same mesh/order, different clamp).
    def head_part(e, o):
        names = [m["name"] for m in o["materials"]]; g = o["geometry"]
        if not g: return None
        perm = 0.5 < g["scale"][0] < 1.5
        for part in g["parts"]:
            mn = names[part["material"]] if part["material"] < len(names) else ""
            vs = part["vertices"]
            pts = [(v["pos"][2], v["pos"][1], v["pos"][0]) if perm else v["pos"]
                   for v in vs]
            if "player_" in mn and ("hed" in mn or
                                    (len(vs) >= 800 and min(p[1] for p in pts) > 1.25)):
                return vs, pts
        return None
    ref_by_target = {}
    for ei, oi in targets:
        o = entries[ei]["objects"][oi]
        names = [m["name"] for m in o["materials"]]
        if not (names and all("hed" in x for x in names if "player_" in x)
                and not any("bod" in x or "safehouse" in x for x in names)):
            continue
        hp = head_part(entries[ei], o)
        if not hp: continue
        vs, pts = hp
        if not (min(p[1] for p in pts) > 1.50
                and max(p[1] for p in pts) - min(p[1] for p in pts) < 0.25):
            continue
        for ej, oj in targets:
            if (ej, oj) == (ei, oi): continue
            hp2 = head_part(entries[ej], entries[ej]["objects"][oj])
            if not hp2: continue
            vs2, pts2 = hp2
            if len(vs2) != len(vs): continue
            same_n = max(
                sum(1 for a, b in zip(vs, vs2)
                    if a["normal_raw"] == b["normal_raw"]),
                sum(1 for a, b in zip(vs, vs2)  # permuted-axis sibling (A04)
                    if a["normal_raw"] == (b["normal_raw"][2], b["normal_raw"][1],
                                           b["normal_raw"][0])))
            if same_n >= 0.9 * len(vs):
                ref_by_target[(ei, oi)] = pts2
                stats.setdefault("head_only_ref", {})["e%d" % ei] = \
                    "e%d o%d normals %d/%d" % (ej, oj, same_n, len(vs))
                break
    for ei, oi in targets:
        entries = d.parse_model(d.PMLC(raw))
        p2 = dict(params)
        if (ei, oi) in ref_by_target:
            p2["_ref_head_pos"] = ref_by_target[(ei, oi)]
        raw, ostats = edit_object_geometry(raw, entries[ei], entries[ei]["objects"][oi],
                                           "%s e%d o%d" % (label, ei, oi), p2)
        if ostats: stats["objects"].append(ostats)
    p2 = d.PMLC(raw); d.parse_model(p2); assert p2.rebuild() == raw
    out = pack(raw) if packed else raw
    stats["old"] = len(data); stats["new"] = len(out)
    return out, stats
