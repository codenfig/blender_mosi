"""Install the named local add-ons and register their reusable assets."""
import filecmp
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

import addon_utils
import bpy

DOWNLOADS = Path(sys.argv[sys.argv.index("--") + 1]).expanduser().resolve()
USER_DATA = Path(bpy.utils.user_resource("DATAFILES", path="mosi_download_assets", create=True))
DUPLICATE = re.compile(r"\s*\(\d+\)(?=\.[^.]+$)")
ISSUES = []
PREFERENCES = bpy.context.preferences


def report(message):
    print(message, flush=True)


def issue(message):
    ISSUES.append(message)
    report(f"Skipped or failed: {message}")


def filename(path):
    return DUPLICATE.sub("", path.name).casefold()


def find(match):
    files = [p for p in DOWNLOADS.iterdir() if p.is_file() and match(filename(p))]
    return max(files, key=lambda p: (p.stat().st_mtime_ns, p.name), default=None)


def exact(name):
    return find(lambda n: n == name.casefold())


def checked_zip(path):
    with ZipFile(path) as archive:
        broken = archive.testzip()
        if broken:
            raise ValueError(f"corrupt ZIP entry: {broken}")
        for entry in archive.infolist():
            member = PurePosixPath(entry.filename)
            if member.is_absolute() or ".." in member.parts or "\\" in entry.filename:
                raise ValueError(f"unsafe ZIP path: {entry.filename}")


def enable_legacy(zip_path, module):
    checked_zip(zip_path)
    current = next((a for a in addon_utils.modules() if a.__name__ == module), None)
    if current is None:
        result = bpy.ops.preferences.addon_install(filepath=str(zip_path), overwrite=False)
        if "FINISHED" not in result:
            raise RuntimeError("legacy add-on installation did not finish")
    loaded = addon_utils.enable(module, default_set=True, persistent=True)
    if loaded is None or module not in PREFERENCES.addons:
        raise RuntimeError(f"{module} did not enable")
    report(f"Enabled {loaded.bl_info.get('name', module)} {loaded.bl_info.get('version', '')}")


def install_cleaning(zip_path):
    checked_zip(zip_path)
    key = "bl_ext.user_default.cleaning_blender_file"
    if key in PREFERENCES.addons:
        report("Cleaning Blender File is already enabled.")
        return
    # Run the extension CLI separately so it can manage Blender's Extensions repository.
    # Save before launching and restart this process so the final preferences include both add-ons.
    bpy.ops.wm.save_userpref()
    subprocess.run([bpy.app.binary_path, "--background", "--command", "extension",
                    "install-file", "-r", "user_default", "-e", str(zip_path)], check=True)


def library(name, folder):
    libs = PREFERENCES.filepaths.asset_libraries
    item = libs.get(name)
    if not item:
        libs.new(name=name, directory=str(folder))
    else:
        item.path = str(folder)
    report(f"Registered Asset Browser library: {name}")


def install_countryside_assets(road, fabric):
    if not (road or fabric):
        issue("Procedural Road.blend and superhero_fabric.blend were not found.")
        return
    assets = set()
    if road:
        with bpy.data.libraries.load(str(road)) as (src, dst):
            if "RoadCurve" not in src.objects:
                raise ValueError("RoadCurve is missing")
            dst.objects = ["RoadCurve"]
        obj = dst.objects[0]
        obj.name = "Procedural Road"
        obj.asset_mark()
        obj.asset_data.description = "Editable road curve with Geometry Nodes."
        assets.add(obj)
    if fabric:
        with bpy.data.libraries.load(str(fabric)) as (src, dst):
            dst.materials = [n for n in src.materials if n.startswith("superhero_")]
        if not dst.materials:
            raise ValueError("No superhero fabric materials found")
        for mat in dst.materials:
            mat.name = "Superhero Fabric " + mat.name.split("_", 1)[1]
            mat.asset_mark()
            assets.add(mat)
    folder = USER_DATA / "Countryside"
    folder.mkdir(exist_ok=True)
    bpy.data.libraries.write(str(folder / "Countryside_Assets.blend"), assets, compress=True)
    library("Countryside Assets", folder)


def install_caustics(path):
    with bpy.data.libraries.load(str(path)) as (src, dst):
        dst.materials = list(src.materials)
        dst.node_groups = list(src.node_groups)
        dst.objects = list(src.objects)
    assets = set()
    for block in [*dst.materials, *dst.node_groups, *dst.objects]:
        if not block or isinstance(block, bpy.types.Object) and block.type == "CAMERA":
            continue
        assets.add(block)
        if hasattr(block, "asset_mark"):
            try:
                block.asset_mark()
            except RuntimeError:
                pass
    if not assets:
        raise ValueError("The caustics file has no reusable assets")
    folder = USER_DATA / "Caustics"
    folder.mkdir(exist_ok=True)
    bpy.data.libraries.write(str(folder / "Underwater_Caustics.blend"), assets, compress=True)
    library("Underwater Caustics", folder)


def install_arp_library(path):
    enabled = next((a.module for a in PREFERENCES.addons
                    if a.module.split(".")[-1] == "auto_rig_pro"), None)
    with ZipFile(path) as archive:
        expected = {f"Animation Library for {pose} Pose Character.blend" for pose in ("A", "T")}
        items = [info for info in archive.infolist() if PurePosixPath(info.filename).name in expected]
        if {PurePosixPath(info.filename).name for info in items} != expected or len(items) != 2:
            raise ValueError("the archive must contain one A-pose and one T-pose library")
        if not enabled:
            issue("Auto Rig Pro A/T-pose library found. Enable Auto-Rig Pro and rerun to install its presets.")
            return
        spec = importlib.util.find_spec(enabled)
        presets = Path(spec.origin).parent / "armature_presets" if spec and spec.origin else None
        if not presets or not presets.is_dir():
            issue("Auto-Rig Pro's armature_presets folder was unavailable.")
            return
        for info in items:
            name = PurePosixPath(info.filename).name
            target = presets / name
            if target.exists() and target.stat().st_size != info.file_size:
                issue(f"Kept existing different preset: {target}")
                continue
            with tempfile.TemporaryDirectory(dir=presets) as temp:
                staging = Path(temp) / name
                with archive.open(info) as source, staging.open("wb") as dest:
                    shutil.copyfileobj(source, dest)
                with bpy.data.libraries.load(str(staging)) as (src, dst):
                    if not src.objects:
                        raise ValueError(f"No armature objects found in {name}")
                if target.exists():
                    if not filecmp.cmp(staging, target, shallow=False):
                        issue(f"Kept existing different preset: {target}")
                        continue
                else:
                    staging.replace(target)
                report(f"Available Auto-Rig Pro preset: {name}")

def install_octane_plants(path):
    # Keep relative texture paths intact. macOS tar uses libarchive for RAR files.
    tar = shutil.which("bsdtar") or shutil.which("tar")
    if not tar:
        raise RuntimeError("a RAR-capable bsdtar executable is required")
    names = subprocess.check_output([tar, "-tf", str(path)], text=True).splitlines()
    if not any(n.casefold().endswith(".blend") for n in names):
        raise ValueError("No .blend asset library found in the RAR")
    folder = USER_DATA / "Octane Plants"
    with tempfile.TemporaryDirectory(dir=USER_DATA) as temp:
        staging = Path(temp)
        for name in names:
            item = PurePosixPath(name)
            if item.is_absolute() or ".." in item.parts or "\\" in name or name.startswith("-"):
                raise ValueError(f"unsafe RAR path: {name}")
            if item.suffix.casefold() not in {".blend", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".tga", ".dds", ".txt"}:
                continue
            dest = staging.joinpath(*item.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("wb") as out:
                subprocess.run([tar, "-xOf", str(path), name], stdout=out, check=True)
        for blend in staging.rglob("*.blend"):
            with bpy.data.libraries.load(str(blend)):
                pass
        shutil.copytree(staging, folder, dirs_exist_ok=True)
    library("Octane Plants", folder)
    report("The plant library uses Octane materials.")


def job(label, path, fn, partial=None):
    if not path:
        issue(f"{label}: incomplete download {partial.name}" if partial else f"{label}: not found")
        return
    try:
        fn(path)
    except (BadZipFile, OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        issue(f"{label}: {exc}")


def main():
    if bpy.app.version < (4, 2, 0):
        raise RuntimeError("Use Blender 4.2 or later.")
    if "--after-extension" not in sys.argv:
        cleaning = find(lambda n: n.startswith("cleaning_blender_file_") and n.endswith(".zip"))
        if cleaning and "bl_ext.user_default.cleaning_blender_file" not in PREFERENCES.addons:
            installed = False
            try:
                install_cleaning(cleaning)
                installed = True
            except (BadZipFile, OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
                issue(f"Cleaning Blender File: {exc}")
            if installed:
                cmd = [bpy.app.binary_path, "--background", "--disable-autoexec", "--python-exit-code",
                       "1", "--python", str(Path(__file__).resolve()), "--", str(DOWNLOADS), "--after-extension"]
                if subprocess.run(cmd).returncode:
                    raise RuntimeError("Asset setup failed in the restarted Blender process.")
                return
        elif not cleaning:
            issue("Cleaning Blender File ZIP was not found.")
        else:
            report("Cleaning Blender File is already enabled.")
    else:
        assert "bl_ext.user_default.cleaning_blender_file" in PREFERENCES.addons
        report("Verified Cleaning Blender File after restart.")

    job("Auto Dance Camera", find(lambda n: n.startswith("autodancecamera_") and n.endswith(".zip")),
        lambda path: enable_legacy(path, "AutoDanceCamera"))
    try:
        install_countryside_assets(exact("Procedural Road.blend"), exact("superhero_fabric.blend"))
    except (OSError, RuntimeError, ValueError) as exc:
        issue(f"Countryside Assets: {exc}")
    job("Auto Rig Pro Animation Library",
        find(lambda n: "auto rig pro animation library" in n and n.endswith(".zip")), install_arp_library)
    job("Underwater Caustics", find(lambda n: "underwater caustics" in n and n.endswith(".blend")),
        install_caustics, find(lambda n: "underwater caustics" in n and n.endswith(".part")))
    job("Octane plant library", find(lambda n: "plant_library" in n and n.endswith(".rar")),
        install_octane_plants, find(lambda n: "plant_library" in n and n.endswith(".part")))
    if "FINISHED" not in bpy.ops.wm.save_userpref():
        raise RuntimeError("Blender did not save preferences.")
    report(f"Setup complete. {len(ISSUES)} items need attention.")


if __name__ == "__main__":
    main()
