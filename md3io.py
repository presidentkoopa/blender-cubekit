# MD3 reading and writing in plain Python (no Blender). Used by the HUD-model route (docs/HUD_MODELS.md):
# a CubeKit model -> one MD3 with one surface per moving part and one frame per pose, and per-part MD3s.
#
# MD3 layout (Quake 3, as GZDoom / QuestZDoom read it): header, frames (bounds), tags, surfaces; each surface has
# its shader name, triangles, texture coordinates and, per frame, every vertex as 3 shorts (1/64 unit) + a packed
# normal. Coordinates over +-511 units do not fit; write_md3 checks.
import math
import struct

XYZ_SCALE = 64.0


def _s(b):
    return b.split(b'\0', 1)[0].decode('latin-1')


def _pad(s, n):
    b = s.encode('latin-1')[:n - 1]
    return b + b'\0' * (n - len(b))


def read_md3(data):
    """-> {'name', 'frames': [{'name','min','max','origin','radius'}], 'tags': [...],
           'surfaces': [{'name','shaders','tris','uv','frames': [[(x,y,z), ...] per frame]}]}"""
    if data[:4] != b'IDP3':
        raise ValueError('not an MD3')
    (ver,) = struct.unpack_from('<i', data, 4)
    name = _s(data[8:72])
    flags, nfr, ntag, nsurf, nskin, ofr, otag, osurf, oend = struct.unpack_from('<9i', data, 72)
    frames = []
    for i in range(nfr):
        o = ofr + i * 56
        v = struct.unpack_from('<10f', data, o)
        frames.append({'min': v[0:3], 'max': v[3:6], 'origin': v[6:9], 'radius': v[9], 'name': _s(data[o + 40:o + 56])})
    tags = []
    for i in range(ntag * nfr):
        o = otag + i * 112
        v = struct.unpack_from('<12f', data, o + 64)
        tags.append({'name': _s(data[o:o + 64]), 'origin': v[0:3], 'axis': v[3:12]})
    surfs = []
    o = osurf
    for _ in range(nsurf):
        sname = _s(data[o + 4:o + 68])
        sflags, snf, nsh, nv, nt, otri, osh, ost, oxyz, send = struct.unpack_from('<10i', data, o + 68)
        shaders = [_s(data[o + osh + i * 68:o + osh + i * 68 + 64]) for i in range(nsh)]
        tris = [struct.unpack_from('<3i', data, o + otri + i * 12) for i in range(nt)]
        uv = [struct.unpack_from('<2f', data, o + ost + i * 8) for i in range(nv)]
        fr = []
        for f in range(snf):
            base = o + oxyz + f * nv * 8
            vs = []
            for i in range(nv):
                x, y, z, n = struct.unpack_from('<3hH', data, base + i * 8)
                vs.append((x / XYZ_SCALE, y / XYZ_SCALE, z / XYZ_SCALE))
            fr.append(vs)
        surfs.append({'name': sname, 'shaders': shaders, 'tris': tris, 'uv': uv, 'frames': fr})
        o += send
    return {'name': name, 'version': ver, 'frames': frames, 'tags': tags, 'surfaces': surfs}


def pack_normal(n):
    x, y, z = n
    l = math.sqrt(x * x + y * y + z * z) or 1.0
    x, y, z = x / l, y / l, z / l
    if abs(x) < 1e-6 and abs(y) < 1e-6:
        return 0 if z > 0 else 128 << 8           # straight down: lat 128 (high byte), not lng
    lat = int(round(math.acos(max(-1.0, min(1.0, z))) * 255 / (2 * math.pi))) & 255
    lng = int(round(math.atan2(y, x) * 255 / (2 * math.pi))) & 255
    return (lat << 8) | lng


def pack_normals(n):
    """Vectorised pack_normal: (k, 3) -> (k,) uint16."""
    import numpy as np
    l = np.linalg.norm(n, axis=1, keepdims=True)
    l[l == 0] = 1.0
    n = n / l
    lat = np.round(np.arccos(np.clip(n[:, 2], -1, 1)) * 255 / (2 * np.pi)).astype(int) & 255
    lng = np.round(np.arctan2(n[:, 1], n[:, 0]) * 255 / (2 * np.pi)).astype(int) & 255
    out = (lat << 8) | lng
    pole = (np.abs(n[:, 0]) < 1e-6) & (np.abs(n[:, 1]) < 1e-6)
    out[pole & (n[:, 2] > 0)] = 0
    out[pole & (n[:, 2] <= 0)] = 128 << 8
    return out.astype(np.uint16)


def write_md3(path, name, surfaces, frame_names=None):
    """surfaces: [{'name', 'shader', 'tris': [(a,b,c)], 'uv': [(u,v)], 'frames': [[(x,y,z)...]...],
    'normals': [[(nx,ny,nz)...]...] (optional, per frame)}]. Every surface must have the same number of frames."""
    nfr = len(surfaces[0]['frames'])
    for s in surfaces:
        if len(s['frames']) != nfr:
            raise ValueError('surface %s has %d frames, not %d' % (s['name'], len(s['frames']), nfr))
    frame_names = frame_names or ['frame%d' % i for i in range(nfr)]
    sblobs = []
    allpts = [[] for _ in range(nfr)]
    for s in surfaces:
        nv, nt = len(s['uv']), len(s['tris'])
        hdr = 4 + 64 + 4 * 10
        otri = hdr + 68
        ost = otri + nt * 12
        oxyz = ost + nv * 8
        oend = oxyz + nv * 8 * nfr
        b = bytearray(b'IDP3' + _pad(s['name'], 64) + struct.pack('<10i', 0, nfr, 1, nv, nt, otri, hdr, ost, oxyz, oend))
        b += _pad(s.get('shader', s['name']), 64) + struct.pack('<i', 0)
        for t in s['tris']:
            b += struct.pack('<3i', *t)
        for u, v in s['uv']:
            b += struct.pack('<2f', u, v)
        import numpy as np
        for f, vs in enumerate(s['frames']):
            arr = np.round(np.asarray(vs, float).reshape(-1, 3) * XYZ_SCALE)
            if arr.size and np.abs(arr).max() > 32767:
                raise ValueError('vertex out of MD3 range')
            ns = s.get('normals')
            rec = np.zeros((len(vs), 4), '<i2')
            rec[:, :3] = arr.astype('<i2')
            if ns:
                rec[:, 3] = pack_normals(np.asarray(ns[f], float)).view('<i2')
            b += rec.tobytes()
            allpts[f].append(np.asarray(vs, float).reshape(-1, 3))
        sblobs.append(bytes(b))
    ofr = 108
    otag = ofr + 56 * nfr
    osurf = otag
    oend = osurf + sum(len(b) for b in sblobs)
    out = bytearray(b'IDP3' + struct.pack('<i', 15) + _pad(name, 64)
                    + struct.pack('<9i', 0, nfr, 0, len(surfaces), 0, ofr, otag, osurf, oend))
    for f in range(nfr):
        import numpy as np
        pts = np.concatenate(allpts[f]) if allpts[f] else np.zeros((1, 3))
        mn, mx = pts.min(0).tolist(), pts.max(0).tolist()
        r = float(np.sqrt((pts ** 2).sum(1)).max())
        out += struct.pack('<10f', *mn, *mx, 0, 0, 0, r) + _pad(frame_names[f], 16)
    for b in sblobs:
        out += b
    with open(path, 'wb') as fh:
        fh.write(out)
    return len(out)
