"""Geometry study only, Python 3.9+ standard library.

python solid.py geometry.json sector.3mf
python solid.py geometry.json sector.3mf --check
python solid.py geometry.json --test

z and r are station arrays in mm, with z=0 sampled exactly. Use either
axial order. count, wall, depth and width may be constants or arrays.
Optional rib can replace width. If both are given they must sum to the
nominal floor pitch. Width is a chord, depth is radial. The flanks
are parallel at each station. Nominal rib is floor pitch less chord.
The exact analytic dimensions apply to endpoints, curves are faceted.
The sector is centered on +x. Both cuts bisect ribs. sector_count sets
the number of complete grooves shown, default one sixteenth of the ring
when possible, otherwise one pitch. roof_mm defaults to zero (open).

The file gives counts but no split geometry. Export the contiguous run
containing z=0 with the same count, and report its extent. Interpolate
lengths linearly there. No extrapolation or assumed junctions.
"""

import argparse
import json
from math import asin, sqrt, atan2, ceil, cos, fsum, hypot, isclose, isfinite, pi, sin, tau
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def require(ok, message):
    if not ok:
        raise ValueError(message)


def close(a, b):
    return isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)


def number(value, name):
    require(type(value) in (float, int) and isfinite(value), "expected a finite number in " + name)
    return float(value)


def layout(g):
    require(g.get("unit") == "mm", "expected unit mm")
    require(isinstance(g["z"], list) and isinstance(g["r"], list), "z and r arrays")
    n = len(g["z"])

    def column(k, optional=False):
        x = g.get(k) if optional else g[k]
        values = x if isinstance(x, list) else [x] * n
        require(len(values) == n, k + " length")
        return [None if optional and a is None else number(a, k) for a in values]

    z, r, t, d = map(column, ("z", "r", "wall", "depth"))
    w, b = column("width", True), column("rib", True)
    counts = column("count")
    require(all(x.is_integer() and x > 1 for x in counts), "integer counts > 1")
    require(
        0 in z and len(set(z)) == n and z in (sorted(z), sorted(z, reverse=True)),
        "monotone z with zero",
    )
    i = z.index(0)
    require(r[i] == min(r), "throat must be at z=0")
    count = int(counts[i])
    shown = g.get("sector_count", count // 16 if count % 16 == 0 else 1)
    require(type(shown) is int and 1 <= shown < count, "sector_count")
    roof = number(g.get("roof_mm", 0), "roof")
    require(roof >= 0, "roof")
    lo = hi = i
    while lo and counts[lo - 1] == count:
        lo -= 1
    while hi + 1 < n and counts[hi + 1] == count:
        hi += 1
    require(hi > lo, "need two adjacent stations at throat count")
    profile = []
    for j in range(lo, hi + 1):
        require(min(r[j], t[j], d[j]) > 0, "radius, wall and depth must be positive")
        pitch = (r[j] + t[j]) * tau / count
        width, rib = w[j], b[j]
        require(width is not None or rib is not None, "provide width or rib")
        if width is None:
            width = pitch - rib
        if rib is None:
            rib = pitch - width
        require(
            min(width, rib) > 0 and width < pitch and close(width + rib, pitch),
            "positive width and rib must sum to floor pitch",
        )
        profile.append((z[j], r[j], t[j], d[j], width, pitch - width))
    return sorted(profile), count, shown, roof, 0.0


def grid(data, res):
    profile, count, shown, roof, _ = data
    pitch = tau / count
    n = max(2, ceil(pitch * res / 0.02))
    spans = ([False] * n + [True] * n + [False] * n) * shown
    rows = []

    def add(p):
        z, r, t, d, w, b = p
        root = r + t
        radii = [r, root, root + d]
        if roof:
            radii.append(root + d + roof)
        layers = []
        for radius in radii:
            # Use the same angular subdivision below the floor and above the web.
            cut_radius = min(max(radius,root),root+d)
            half = pitch/2 - asin(w/(2*cut_radius))
            angles = [-shown * pitch / 2]
            for j in range(shown):
                start = (j - shown / 2) * pitch
                for stop in (start + half, start + pitch - half, start + pitch):
                    a = angles[-1]
                    angles.extend(a + (stop - a) * i / n for i in range(1, n))
                    angles.append(stop)
            require(all(low < h for low, h in zip(angles, angles[1:])), "collapsed angular interval")
            layers.append(angles)
        rows.append((z, radii, layers))

    add(profile[0])
    for p, q in zip(profile, profile[1:]):
        # Interpolate lengths, then evaluate angles from the local radius.
        for j in range(1, 4 * res):
            add(tuple(a + (b - a) * j / (4 * res) for a, b in zip(p, q)))
        add(q)
    return rows, spans


def surface(rows, spans):
    """rows = (z, radii, angles) in ascending order. spans marks gaps in band 1."""
    nv = len(rows)
    nr = len(rows[0][1]) - 1
    na = len(spans)
    indices, vertices, triangles = {}, [], []

    def point(i, j, k):
        key = i, j, k
        if key not in indices:
            z, r, a = rows[k]
            indices[key] = len(vertices)
            vertices.append((r[i] * cos(a[i][j]), r[i] * sin(a[i][j]), z))
        return indices[key]

    def quad(a, b, c, d):
        ia, ib, ic, id_ = (point(*p) for p in (a, b, c, d))
        triangles.extend(((ia, ib, ic), (ia, ic, id_)))

    def solid(i, j):
        return 0 <= i < nr and 0 <= j < na and (i != 1 or not spans[j])

    # r, theta, z form a right-handed basis. Only emit exposed faces.
    for i in range(nr):
        for j in range(na):
            if not solid(i, j):
                continue
            outer, right, last = i + 1, j + 1, nv - 1
            quad((i, j, 0), (i, right, 0), (outer, right, 0), (outer, j, 0))
            quad((i, j, last), (outer, j, last), (outer, right, last), (i, right, last))
            for k in range(last):
                h = k + 1
                if not solid(i - 1, j):
                    quad((i, j, k), (i, j, h), (i, right, h), (i, right, k))
                if not solid(outer, j):
                    quad((outer, j, k), (outer, right, k), (outer, right, h), (outer, j, h))
                if not solid(i, j - 1):
                    quad((i, j, k), (outer, j, k), (outer, j, h), (i, j, h))
                if not solid(i, right):
                    quad((outer, right, k), (i, right, k), (i, right, h), (outer, right, h))
    return vertices, triangles


CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
TARGET = "3D/3dmodel.model"
REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
TYPES = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""


def package(path, vertices, faces, geometry=None):
    # Fixed ZIP dates make identical studies byte reproducible on the same runtime.
    links = f"""<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/{TARGET}" Id="r1" Type="{REL}"/></Relationships>"""
    model = [
        f'<model unit="millimeter" xml:lang="en-US" xmlns="{CORE}">',
        ('<metadata name="Description">SHA-256 geometry '+geometry+'</metadata>') if geometry else "",
        '<resources><object id="1" type="model" name="Groove sector"><mesh><vertices>',
    ]
    model.extend(f'<vertex x="{x:.17g}" y="{y:.17g}" z="{z:.17g}"/>' for x, y, z in vertices)
    model.append("</vertices><triangles>")
    model.extend(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in faces)
    model.append('</triangles></mesh></object></resources><build><item objectid="1"/></build></model>')
    with ZipFile(path, "w") as z:
        for name, body in [
            ("[Content_Types].xml", TYPES),
            ("_rels/.rels", links),
            (TARGET, "\n".join(model)),
        ]:
            z.writestr(ZipInfo(name), body.encode("utf-8"), ZIP_DEFLATED)


def reopen(path):
    with ZipFile(path) as z:
        require(z.testzip() is None, "ZIP checksum")
        types = ET.fromstring(z.read("[Content_Types].xml"))
        require(
            any(
                e.get("Extension") == "model"
                and e.get("ContentType") == "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
                for e in types
            ),
            "model type",
        )
        (rel,) = ET.fromstring(z.read("_rels/.rels"))
        require(rel.get("Type") == REL, "model relationship")
        doc = ET.fromstring(z.read(rel.attrib["Target"].lstrip("/")))
    ns = {"": CORE}
    require(doc.tag == "{" + CORE + "}model" and doc.get("unit") == "millimeter", "model units")
    (obj,) = doc.findall("resources/object", ns)
    (item,) = doc.findall("build/item", ns)
    require(item.get("objectid") == obj.attrib["id"] and "transform" not in item.attrib, "item")

    def rows(subpath, keys, cast):
        return [tuple(cast(e.attrib[k]) for k in keys) for e in obj.findall("mesh/" + subpath, ns)]

    return rows("vertices/vertex", "xyz", float), rows("triangles/triangle", ("v1", "v2", "v3"), int)


def topology(v, f):
    require(v and f and len(set(v)) == len(v), "empty or duplicate coordinates")
    require(all(isfinite(x) for p in v for x in p), "nonfinite coordinates")
    # For each vertex, the ordered pairs of opposite corners must form one cycle.
    links = [{} for p in v]
    terms = []
    for a, b, c in f:
        require(0 <= min(a, b, c) and max(a, b, c) < len(v), "bad index")
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            require(j not in links[i], "repeated directed edge")
            links[i][j] = k
        x, y, z = v[a]
        p, q, r = v[b]
        s, t, u = v[c]
        p, q, r, s, t, u = p - x, q - y, r - z, s - x, t - y, u - z
        nx, ny, nz = q * u - r * t, r * s - p * u, p * t - q * s
        require(hypot(nx, ny, nz) > 0, "flat triangle")
        terms.append(x * nx + y * ny + z * nz)
    for i, ring in enumerate(links):
        require(ring and all(i in links[j] for j in ring), "open edge")
        first = next(iter(ring))
        j = first
        seen = set()
        while j in ring and j not in seen:
            seen.add(j)
            j = ring[j]
        require(j == first and len(seen) == len(ring), "pinched vertex")
    seen = {0}
    todo = [0]
    while todo:
        more = links[todo.pop()].keys() - seen
        seen.update(more)
        todo.extend(more)
    require(len(seen) == len(v), "multiple shells")
    chi = len(v) - len(f) // 2
    volume = fsum(terms) / 6
    require(volume > 0 and isfinite(volume), "winding or volume")
    return dict(
        vertices=len(v),
        triangles=len(f),
        edges=3 * len(f) // 2,
        euler=chi,
        volume_mm3=volume,
        shells=1,
        boundary_edges=0,
    )


def check(path, data):
    profile, count, shown, roof, throat = data
    v, f = reopen(path)
    info = topology(v, f)
    info.update(
        z_mm=[profile[0][0], profile[-1][0]],
        count=count,
        sector_count=shown,
        degrees=360 * shown / count,
        stations=len(profile),
    )
    require(info["euler"] == 2 - (2 * shown if roof else 0), "wrong number of passages")
    half = pi * shown / count
    polar = [(hypot(x, y), atan2(y, x), z) for x, y, z in v]
    require(all(abs(a) <= half + 1e-10 for r, a, z in polar), "outside sector")
    require(
        min(z for _, _, z in v) == profile[0][0] and max(z for _, _, z in v) == profile[-1][0],
        "axial extent",
    )
    # A depthwise edge on a longitudinal triangle marks a side wall or a sector cut.
    # Ignore triangles on the end caps, where extra radial edges are expected.
    radials = {p[0]: set() for p in profile}
    cut = [0.0, 0.0]
    end = {profile[0][0]: 0.0, profile[-1][0]: 0.0}
    for tri in f:
        a, b, c = [polar[i] for i in tri]
        if a[2] == b[2] == c[2]:
            require(a[2] in end, "unexpected interior cap")
            (x, y, _), (u, t, _), (h, k, _) = (v[i] for i in tri)
            signed = ((u - x) * (k - y) - (t - y) * (h - x)) / 2
            require((signed < 0) == (a[2] == profile[0][0]), "cap normal")
            end[a[2]] += abs(signed)
            continue
        for p, q in ((a, b), (b, c), (c, a)):
            if p[2] in radials and p[2] == q[2] and not close(p[0], q[0]):
                radials[p[2]].add(tuple(sorted((p, q))))
        for idx, angle in enumerate((-half, half)):
            if all(close(p[1], angle) for p in (a, b, c)):
                cut[idx] += abs((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])) / 2
    expected = fsum(
        (q[0] - p[0]) * (p[2] + p[3] + q[2] + q[3] + 2 * roof) / 2 for p, q in zip(profile, profile[1:])
    )
    require(all(close(c, expected) for c in cut), "sector cut area")
    info["cut_faces_mm2"] = cut
    info["measured_mm"] = []
    for z, r, t, d, w, rib in profile:
        walls = sorted((p[1], p[0], q[0]) for p, q in radials[z] if not close(abs(p[1]), half))
        require(len(walls) == 2 * shown, "side wall count")
        root = r + t
        require(all(close(lo, root) and close(hi - lo, d) for a, lo, hi in walls), "depth")
        edges = [-half] + [a for a, lo, hi in walls] + [half]
        lengths = [(b - a) * root for a, b in zip(edges, edges[1:])]
        actual = 2 * root * asin(w/(2*root))
        actual_rib = tau * root / count - actual
        lengths[0] *= 2
        lengths[-1] *= 2
        require(
            all(close(length, actual if j % 2 else actual_rib) for j, length in enumerate(lengths)), "width or rib"
        )
        for side in (-half, half):
            rr = [u[0] for p, q in radials[z] if close(p[1], side) for u in (p, q)]
            require(rr and close(min(rr), r) and close(max(rr), root + d + roof), "cut radii")
        lo, hi = walls[0][1:]
        measured = dict(
            z=z,
            inner_radius=min(rr),
            wall=lo - min(rr),
            width=2*lo*sin(lengths[1]/(2*lo)),
            rib=lengths[0],
            depth=hi - lo,
            floor_chord=2 * lo * sin(lengths[1] / (2 * lo)),
        )
        info["measured_mm"].append(measured)
        if z == throat:
            info["throat_mm"] = measured

    # Integrate the ideal curved section independently of all mesh subdivisions.
    def area(u):
        z, r, t, d, w, b = u
        def strip(R):
            x=w/2
            return x*sqrt(R*R-x*x)+R*R*asin(x/R)
        return shown * (
            pi / count * ((r + t + d + roof) ** 2 - r * r) - strip(r+t+d) + strip(r+t)
        )

    for section in (profile[0], profile[-1]):
        require(abs(end[section[0]] / area(section) - 1) < 0.001, "end cap area")
    info["end_faces_mm2"] = list(end.values())

    def samples(p, q):
        for j in range(33):
            weight = 1 if j in (0, 32) else 4 if j % 2 else 2
            yield weight * area([a + (b - a) * j / 32 for a, b in zip(p, q)])

    ref = fsum((q[0] - p[0]) * fsum(samples(p, q)) / 96 for p, q in zip(profile, profile[1:]))
    info["integral_mm3"] = ref
    info["relative_error"] = abs(info["volume_mm3"] / ref - 1)
    require(info["relative_error"] < 0.001, "volume error >= 0.1%, raise --resolution")
    return info


def generate(source, output, resolution=1, verify=False):
    import hashlib
    raw=Path(source).read_bytes()
    data = layout(json.loads(raw))
    require(type(resolution) is int and resolution >= 1, "resolution")
    target = Path(output)
    require(target.suffix.lower() == ".3mf" and target.resolve() != Path(source).resolve(), "output")
    if verify:
        return check(target, data)
    with TemporaryDirectory(dir=target.parent) as directory:
        tmp = Path(directory) / "study.3mf"
        package(tmp, *surface(*grid(data, resolution)), geometry=hashlib.sha256(raw).hexdigest())
        info = check(tmp, data)
        tmp.replace(target)
    return info


def fixture():
    # Guessed synthetic dimensions for tests only.
    return dict(
        unit="mm",
        count=24,
        sector_count=3,
        z=[-5, 0, 7],
        r=[13, 10, 12],
        wall=1,
        depth=[1, 1.5, 2],
        width=[2, 1.25, None],
        rib=[None, None, 1.4],
    )


def test(source):
    def rejected(fn, reason):
        try:
            fn()
        except ValueError as err:
            print("Rejected", reason, str(err))
            return
        raise AssertionError(reason)

    with TemporaryDirectory() as folder:
        src = Path(folder) / "geometry.json"
        dst = Path(folder) / "sector.3mf"
        g = fixture()
        for count, shown, roof in [(24, 3, 0), (32, 1, 1), (28, 2, 0.5)]:
            g.update(count=count, sector_count=shown, roof_mm=roof)
            src.write_text(json.dumps(g))
            a = generate(src, dst)
            b = generate(src, dst, 2)
            require(b["relative_error"] < a["relative_error"], "convergence")
            print(count, shown, roof, a["relative_error"], b["relative_error"])
        # A plausible wrong width still produces a perfectly watertight object.
        other = dict(g, width=[2, 1.26, None])
        rejected(lambda: check(dst, layout(other)), "closed body, wrong throat width")
        v, f = reopen(dst)
        package(dst, v, f[1:])
        rejected(lambda: check(dst, layout(g)), "missing triangle")
        package(dst, v, [tuple(reversed(f[0]))] + f[1:])
        rejected(lambda: check(dst, layout(g)), "reversed triangle")
        g["rib"][1] = 9
        rejected(lambda: layout(g), "inconsistent throat")
        rejected(lambda: layout(dict(fixture(), count=3.5)), "fractional count")
        rejected(lambda: layout(dict(fixture(), r=[9, 10, 12])), "wrong throat")
        rejected(lambda: layout(dict(fixture(), depth=0)), "zero depth")
        rejected(lambda: layout(dict(fixture(), count=[24, 30, 24])), "isolated throat")
        rejected(lambda: layout(dict(fixture(), rib=0, width=None)), "zero rib")
        rejected(lambda: layout(dict(fixture(), z=[0, 0, 1])), "repeated station")
        a = generate(source, dst)
        b = generate(source, dst, 2)
        print("Input volume errors", a["relative_error"], b["relative_error"])
        print(json.dumps(b, indent=2))
        print("PASS")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", nargs="?", default="geometry.json")
    cli.add_argument("output", nargs="?", default="sector.3mf")
    cli.add_argument("--test", action="store_true")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--resolution", type=int, default=1)
    args = cli.parse_args()
    if args.test:
        test(args.source)
    else:
        print(json.dumps(generate(args.source, args.output, args.resolution, args.check), indent=2))
