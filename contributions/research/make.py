"""Host-side entry point. All Blender saves and checks go through studio.py."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from assets.fetch import ensure
from pipeline.resources import exclusive
from modules.campus import model, palette

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NORTH = "299961623"
SOUTH = "299961609"
LANDMARKS = (NORTH, SOUTH, "299961621", "300030310", "300176520", "630686700")
SITE = ROOT / "assets/九龙湖场地.json"
CAMPUS = ROOT / "modules/campus"
PORTICO = ROOT / "modules/portico"


def location():
    ways = json.loads(SITE.read_text("utf8"))["ways"]
    north = ways[NORTH][4]
    tower = ways[SOUTH][4][6]
    if ways[NORTH][1] != "计算机楼" or ways[SOUTH][1] != "软件楼":
        raise ValueError("场地数据已更新，请复核两翼关系")
    dx, dy = (b-a for a, b in zip(north[0], north[1]))
    return dict(anchor=[*tower, model.G], angle=math.atan2(dy, dx),
                ways={k: ways[k] for k in LANDMARKS})


def lettering():
    """Triangulate both faces of each inscription, respecting stroke counters.
    Using the campus tessellator avoids the zero-area triangles created by
    filling a Blender text curve with many collinear points.
    """
    from shapely.geometry import Polygon
    paths = json.loads((HERE/"inscriptions.json").read_text("utf8"))
    model.reset()
    for name, loops in paths.items():
        outline = Polygon()
        for loop in loops:
            outline = outline.symmetric_difference(Polygon(loop))
        model.paving(name, outline, .5, 1.)
    return {key: [v, f] for key, v, f in model.batch["surface"]}


def previous(preview=False):
    # Reproduce grounds.run through neighbors, including its RNG history. No edits
    # to the shared way list, no guessing the storey counts or wall materials.
    from modules.campus import grounds
    model.reset()
    grounds.tree_pts = []
    model.rng.seed(20060820)
    grounds.south()
    grounds.pond()
    grounds.lawn()
    lawn = model.world["groups"]["09 水岸与草坪/扇形草坪和辐射步道"]
    grounds.waterfront()
    grounds.north()
    grounds.courtyard_paths()
    grounds.neighbors()
    src = model.world["groups"]["12 周边建筑/教学楼群与科研楼群"]
    bounds = grounds.area(NORTH).union(grounds.area(SOUTH)).buffer(1.8)

    def included(x, y):
        return bounds.contains(model.Point(x, y))

    parts = [p for p in src["parts"] if included(p[1], p[2])]
    faces = [f for f in src["surface"] if all(included(x, y) for x, y, z in f[1])]
    if len(faces) != 6 or len(parts) != 291:
        raise ValueError("旧体块已变更，需重新核实截取范围")

    def component(solids, surfaces):
        keys = {x[0] for x in solids+surfaces}
        return dict(parts=solids, surface=surfaces,
                    palette={k: palette.P[k] for k in sorted(keys)})

    original = component(parts, faces)
    if not preview:
        return original, None
    # Exclude exactly the two replaced masses, preserving the RNG order used
    # for all other blocks. The lawn and distant context are for review only.
    removed = {id(item) for item in parts+faces}
    near = [p for p in src["parts"] if id(p) not in removed]
    retained = [f for f in src["surface"] if id(f) not in removed]
    from modules.campus import horizon
    model.reset()
    ways = json.loads((ROOT/"assets/校园远景.json").read_text("utf8"))["ways"]
    blocked, parks = [], []
    for way, (typ, _, kind, level, points) in ways.items():
        if typ == "lane":
            blocked.append(model.LineString(points).buffer(3.4, quad_segs=2))
            continue
        poly = model.Polygon(points).buffer(0).simplify(.388)
        (parks if typ == "park" else blocked).append(poly)
        if typ == "block" and way not in (NORTH, SOUTH) and poly.distance(bounds) < 870:
            horizon.building(poly, kind, level, way)
    for group in model.world["groups"].values():
        near.extend(group["parts"])
        retained.extend(group["surface"])
    context = component(near, retained + lawn["surface"])
    context["lawn_trees"] = [tree[1:3] for tree in lawn["puts"]]
    horizon.woods(model.unary_union(blocked), model.unary_union(parks))
    belt = model.world["groups"]["12 校园远景/河谷与林缘"]["puts"]
    x, y = bounds.centroid.coords[0]
    context["belt"] = [p for p in belt if 335 < math.hypot(p[1]-x, p[2]-y) < 825]
    context["groves"] = model.world["lib"]
    return original, context


def proof_sources(directory, state, fetch):
    manifests = [ROOT / "assets" / name for name in ("CC0.json", "全馆素材.json")]
    items = [a for a in json.loads(manifests[0].read_text("utf8"))
             if a["name"] != "granite_tile_03_diff_4k.jpg"]
    extra = {"asphalt_02_diff_1k.jpg", "grass_ground_diff_1k.jpg"}
    items += [a for a in json.loads(manifests[1].read_text("utf8")) if a["name"] in extra
              or a["name"].split("/")[-1].startswith(("shrub_02", "grass_medium_01"))]
    required = state / "preview_inputs.json"
    required.write_text(json.dumps(items, ensure_ascii=False, indent=2), "utf8")
    with exclusive():
        ensure(directory, fetch=fetch, manifest=required)
    return manifests + [required, ROOT/"assets/fetch.py"] + [directory/a["name"] for a in items]


def paving(spec):
    """Crop OSM centrelines for the detached proof rig, in the building's frame."""
    from shapely.affinity import translate, rotate
    from shapely.geometry import LineString, box
    from shapely.ops import unary_union
    lines = json.loads(SITE.read_text("utf8"))["ways"]
    x, y, _ = spec["anchor"]
    roads, walks, white, gold = [], [], [], []
    patch = box(-520, -306, 520, 552)
    for k, (typ, name, kind, lvl, pts) in lines.items():
        if typ != "road" or k in ("630436309", "936597192", "633558642",
                                   "300030303", "630100649", "630652869"):
            continue
        road = rotate(translate(LineString(pts), -x, -y), -spec["angle"],
                      (0, 0), use_radians=True).intersection(patch)
        if road.is_empty:
            continue
        if kind in ("footway", "cycleway", "pedestrian", "steps", "path", "track"):
            walks.append(road.buffer(1.87, quad_segs=4))
            continue
        width = 6.372 if kind == "service" else 11.312
        roads.append(road.buffer(width/2, quad_segs=6))
        if k == "300176520":
            gold.append(road.buffer(.072))
            for side in (-1, 1):
                white.append(road.offset_curve((width/2-.468)*side).buffer(.078))
                for i in range(4, int(road.length)-3, 8):
                    p, q = road.interpolate(i), road.interpolate(i+3)
                    white.append(LineString([p, q]).offset_curve(2.766*side).buffer(.061, cap_style=2))
    roads = unary_union(roads)
    walks += [box(12.34, -156, 15.71, 71), box(-77., -19.78, 12.36, -17.48),
              box(-78.61, -19.78, -76.6, 62.11), box(-78., 60., 12.36, 62.11),
              box(-85.74, 23.39, -20.01, 25.86), box(-78.42, 23.11, -74., 27.21),
              box(-52., 11.08, -50., 35.31), box(-33., 24., -31., 35.33),
              box(26., -26.15, 57.15, -23.74),
              box(26., -140., 29.5, 65.), box(54.8, -99.6, 57.26, -20.),
              box(61.69, -99.6, 64.23, -20.), box(89.58, -122., 92.89, 64.)]
    for north in (-99.6, -79.67, -60.39, -37.88, -19.1, .25, 17.33, 49.01):
        walks.append(box(27., north, 91., north+2.13))
    approach = box(-2.16, 7.54, 15.72, 22.96).difference(roads)
    border = roads.buffer(.164).difference(roads.union(approach))
    model.reset()
    model.paving("asphalt", roads, -.023, .183)
    model.paving("kerb", border, .071, .204)
    model.paving("line", unary_union(white), -.017)
    model.paving("ochre", unary_union(gold), -.015)
    model.paving("walk", unary_union(walks).difference(roads.union(approach)), -.006, .17)
    model.paving("brick", approach, -.003, .174)
    return model.batch["surface"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["asset", "baseline", "study", "before", "bay"])
    cli.add_argument("--fetch", action="store_true", help="download missing verified CC0 preview assets")
    cli.add_argument("--assets", type=Path, default=Path(os.getenv("STUDIO_ASSETS") or ROOT/"assets/CC0"))
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    work = ROOT/".runtime/research"
    work.mkdir(exist_ok=True, parents=True)
    target = args.output.resolve() if args.output else work/(args.mode+".blend")
    spec = dict(mode=args.mode, **location())
    inputs = [SITE, ROOT/"assets/校园远景.json", CAMPUS/"model.py", CAMPUS/"palette.py",
              PORTICO/"kit.py", PORTICO/"material.py", HERE/"inscriptions.json",
              HERE/"make.py", *sorted(HERE.glob("jlh_*.py"))]
    if args.mode in {"study", "asset"}:
        spec["lettering"] = lettering()
    preview = args.mode in {"study", "before"}
    if preview or args.mode == "baseline":
        old, context = previous(preview)
        if args.mode != "study":
            spec["old"] = old
        inputs += [CAMPUS/"grounds.py", CAMPUS/"envelope.py"]
    if preview:
        from modules.campus import garden
        spec["context"] = context
        spec["assets"] = str(args.assets.resolve())
        spec["paving"] = paving(spec)
        model.reset()
        garden.hedgerows()
        spec["beds"] = model.world["lib"]
        inputs += [CAMPUS/"garden.py", CAMPUS/"horizon.py"]
        inputs += proof_sources(args.assets.resolve(), work, args.fetch)
    config = work/(args.mode+".json")
    config.write_text(json.dumps(spec, ensure_ascii=False, sort_keys=True), "utf8")
    cmd = [sys.executable, "-B", "studio.py", "build", str(HERE/"build.py"), str(target),
           "--options", str(config)]
    if args.mode in {"asset", "baseline"}:
        cmd += ["--kind", "asset"]
    for item in inputs:
        cmd += ["--input", str(item)]
    subprocess.run(cmd, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
