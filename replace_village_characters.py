"""Replace low-poly villagers with the supplied FBX/GLB/OBJ models in five Blender scenes.

Run: blender -b --python-exit-code 1 --python replace_village_characters.py -- \
  --assets-dir character_assets --output-dir character_scenes

Original .blend scenes are never overwritten. Blender 4.x recommended.
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from mathutils import Vector
import bpy

CAST = {
    "Tanzanian_Highland_Village": ["boy-male-character", "sister-lingling", "emma-watson-3d-model-free-to-use"],
    "Tanzanian_Village_Flyover": ["remo-cartoon-character", "child-cartoon-free-3d-model(1)", "boy(2)"],
    "Tanzanian_Village_High_Detail": ["sister-lingling-03", "molly-mc-gee", "boy-male-character"],
    "Tanzanian_Village_House_Tour": ["emma-watson-3d-model-free-to-use", "sister-lingling", "molly-mc-gee"],
    "Tanzanian_Village_Realism": ["boy(2)", "remo-cartoon-character", "sister-lingling-03"],
}
HEIGHTS = {
    "boy-male-character": 1.65, "boy(2)": 1.65,
    "child-cartoon-free-3d-model(1)": 1.25,
    "emma-watson-3d-model-free-to-use": 1.68,
    "molly-mc-gee": 1.45, "remo-cartoon-character": 1.72,
    "sister-lingling": 1.63, "sister-lingling-03": 1.63,
}
GROUP_WORDS = re.compile(r"low[ _-]?poly|blockout|villager|character|npc|pedestrian|human|dancer|walker|(^|[ _.])person([ _.]|$)|(^|[ _.])people([ _.]|$)", re.I)
OBJECT_WORDS = re.compile(r"low[ _-]?poly|blockout|villager|character|npc|pedestrian|human|dancer|walker|(^|[ _.])(person|woman|man|boy|girl)([ _.]|$)", re.I)
BODY_WORDS = re.compile(r"(^|[ _.])(head|torso|neck|hair|face|eye|ear|nose|mouth|arm|hand|leg|knee|foot|hip|shoulder|elbow|shoe|boot)([ _.]|$)", re.I)
TERRAIN_WORDS = re.compile(r"terrain|ground|landscape|earth|field|road|path|soil", re.I)

def args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--assets-dir", required=True, type=Path)
    p.add_argument("--scene-dir", type=Path, default=Path.cwd())
    p.add_argument("--output-dir", type=Path, default=Path.cwd() / "character_scenes")
    p.add_argument("--inspect", action="store_true", help="List likely old villagers; save nothing")
    p.add_argument("--purge-lowpoly", action="store_true", help="Delete recognized old characters in generated scenes")
    p.add_argument("--no-pack", action="store_true", help="Do not pack textures into generated .blend files")
    p.add_argument("--only", choices=list(CAST), help="Process only one of the five scenes")
    return p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

def extract_zip(archive, out):
    out = out.resolve()
    with ZipFile(archive) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            name = PurePosixPath(info.filename.replace("\\", "/"))
            if name.is_absolute() or ".." in name.parts:
                raise ValueError("Unsafe archive member: " + info.filename)
            dest = (out / Path(*name.parts)).resolve()
            if not dest.is_relative_to(out):
                raise ValueError("Unsafe extraction destination")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, dest.open("wb") as dst:
                import shutil
                shutil.copyfileobj(src, dst)

def unpack(zip_path, destination):
    extract_zip(zip_path, destination)
    for inner in list(destination.rglob("*.zip")):
        folder = inner.with_suffix("")
        folder.mkdir(exist_ok=True)
        extract_zip(inner, folder)
    models = [p for p in destination.rglob("*") if p.is_file() and p.suffix.lower() in {".glb", ".gltf", ".fbx", ".obj"}]
    if not models:
        raise RuntimeError("No supported model found in " + str(zip_path))
    priorities = {".glb": 0, ".gltf": 1, ".fbx": 2, ".obj": 3}
    return min(models, key=lambda p: (priorities[p.suffix.lower()], len(p.parts)))

def root(obj):
    while obj.parent:
        obj = obj.parent
    return obj

def old_characters(scene):
    old = set()
    for col in bpy.data.collections:
        if col.name.startswith("MOSi |") or not GROUP_WORDS.search(col.name):
            continue
        members = [obj for obj in col.all_objects if obj.name in scene.objects and obj.type in {"MESH", "EMPTY", "ARMATURE", "CURVE"}]
        if members:
            print("[OLD COLLECTION]", col.name, len(members))
            old.update(members)
    for obj in scene.objects:
        if obj in old or obj.type not in {"MESH", "ARMATURE", "EMPTY"} or obj.name.startswith("MOSi |"):
            continue
        if OBJECT_WORDS.search(obj.name):
            parent = root(obj)
            members = [parent] + list(parent.children_recursive)
            if parent.type in {"MESH", "EMPTY", "ARMATURE"} and not any(x.type in {"CAMERA", "LIGHT"} for x in members):
                print("[OLD OBJECT]", obj.name)
                old.update(x for x in members if x.name in scene.objects)
    loose = [obj for obj in scene.objects if obj not in old and obj.parent is None and obj.type == "MESH" and BODY_WORDS.search(obj.name)]
    if len(loose) >= 5 and any("head" in o.name.lower() for o in loose) and any("torso" in o.name.lower() for o in loose):
        print("[OLD BODY PARTS]", len(loose))
        old.update(loose)
    return old

def anchors_from(old):
    points = []
    for obj in sorted({root(o) for o in old}, key=lambda o: o.name):
        p = obj.matrix_world.translation.copy()
        if all((p - q).length > .6 for q in points):
            points.append(p)
    return points

def locations(count, old):
    spots = list(old)
    for x, y in [(0, -3.5), (3, -4), (-3.2, -4.5), (5.5, -5), (-5.3, -6)]:
        if len(spots) >= count:
            break
        p = Vector((x, y, 0))
        if all((p - q).length > 1.5 for q in spots):
            spots.append(p)
    return spots[:count]

def ground_height(scene, spot):
    for terrain in scene.objects:
        if terrain.type != "MESH" or terrain.hide_render or not TERRAIN_WORDS.search(terrain.name):
            continue
        try:
            inv = terrain.matrix_world.inverted_safe()
            origin = inv @ Vector((spot.x, spot.y, spot.z + 100))
            ray = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
            hit, where, _, _ = terrain.ray_cast(origin, ray)
            if hit:
                return (terrain.matrix_world @ where).z
        except (RuntimeError, ValueError, ZeroDivisionError):
            pass
    return spot.z

def import_model(path):
    before = set(bpy.data.objects)
    kind = path.suffix.lower()
    if kind in {".glb", ".gltf"}:
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif kind == ".fbx":
        if hasattr(bpy.ops.wm, "fbx_import"):
            bpy.ops.wm.fbx_import(filepath=str(path))
        else:
            bpy.ops.import_scene.fbx(filepath=str(path))
    elif kind == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(path))
        else:
            bpy.ops.import_scene.obj(filepath=str(path))
    imported = list(set(bpy.data.objects) - before)
    if not any(o.type == "MESH" for o in imported):
        raise RuntimeError("No mesh imported: " + str(path))
    return imported

def relink_textures(objects, asset_dir):
    image_files = {p.name.lower(): p for p in asset_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}}
    for obj in objects:
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            mat = slot.material
            if not mat or not mat.use_nodes:
                continue
            for node in mat.node_tree.nodes:
                if node.type != "TEX_IMAGE" or not node.image or node.image.packed_file:
                    continue
                img = node.image
                file = image_files.get(Path(bpy.path.basename(img.filepath)).name.lower()) or image_files.get(img.name.lower())
                if file:
                    img.filepath = str(file)
                    try:
                        img.reload()
                    except RuntimeError:
                        pass

def bounding_box(objects):
    pts = [o.matrix_world @ Vector(v) for o in objects if o.type == "MESH" for v in o.bound_box]
    if not pts:
        raise RuntimeError("No imported mesh bounds")
    return (
        Vector(tuple(min(p[k] for p in pts) for k in range(3))),
        Vector(tuple(max(p[k] for p in pts) for k in range(3))),
    )

def place(scene, label, source, asset_dir, where, number):
    imported = import_model(source)
    relink_textures(imported, asset_dir)
    holder = bpy.data.objects.new("MOSi | " + label + " | " + str(number + 1), None)
    holder.empty_display_type = "CIRCLE"
    holder.empty_display_size = .35
    scene.collection.objects.link(holder)
    for o in imported:
        if o.parent not in imported:
            world = o.matrix_world.copy()
            o.parent = holder
            o.matrix_world = world
    bpy.context.view_layer.update()
    low, high = bounding_box(imported)
    if high.z - low.z < .0001:
        raise ValueError("Invalid model dimensions: " + label)
    holder.scale = (HEIGHTS[label] / (high.z - low.z),) * 3
    bpy.context.view_layer.update()
    low, high = bounding_box(imported)
    holder.location += Vector((where.x - (low.x + high.x) / 2, where.y - (low.y + high.y) / 2, where.z - low.z))
    holder.rotation_euler.z = [-.25, .38, .1, -.45][number % 4]
    print("[NEW]", label, "at", tuple(round(x, 2) for x in where))
    return holder

def main():
    cfg = args()
    if not cfg.assets_dir.is_dir() or not cfg.scene_dir.is_dir():
        raise SystemExit("Missing --assets-dir or --scene-dir")
    scenes = [(name, cfg.scene_dir / (name + ".blend")) for name in CAST if not cfg.only or cfg.only == name]
    for name, file in scenes:
        if not file.is_file():
            raise SystemExit("Missing scene: " + str(file))
    asset_names = sorted({name for cast in CAST.values() for name in cast})
    archives = {name: cfg.assets_dir / (name + ".zip") for name in asset_names}
    for name, file in archives.items():
        if not file.is_file():
            raise SystemExit("Missing model archive: " + str(file))
    if not cfg.inspect:
        cfg.output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mosi_characters_") as temp:
        models = {}
        if not cfg.inspect:
            for name, archive in archives.items():
                folder = Path(temp) / name
                folder.mkdir()
                models[name] = unpack(archive, folder)
                print("[ASSET]", name, models[name])
        for name, file in scenes:
            print("\n[SCENE]", name)
            bpy.ops.wm.open_mainfile(filepath=str(file.resolve()))
            scene = bpy.context.scene
            old = old_characters(scene)
            positions = locations(len(CAST[name]), anchors_from(old))
            print("[SCAN] Recognized", len(old), "old objects")
            if cfg.inspect:
                continue
            for obj in list(old):
                if cfg.purge_lowpoly:
                    if obj.name in bpy.data.objects:
                        bpy.data.objects.remove(obj, do_unlink=True)
                else:
                    obj.hide_render = True
                    obj.hide_set(True)
            if not old:
                print("[WARNING] No character names matched; generic low-poly meshes are left untouched")
            for index, character in enumerate(CAST[name]):
                spot = positions[index].copy()
                spot.z = ground_height(scene, spot)
                place(scene, character, models[character], Path(temp) / character, spot, index)
            scene.frame_set(scene.frame_start)
            if not cfg.no_pack:
                bpy.ops.file.pack_all()
            output = cfg.output_dir / (name + "_Characters.blend")
            bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
            print("[SAVED]", output)
    print("[DONE] Original scenes unchanged")

if __name__ == "__main__":
    main()
