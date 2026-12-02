#!/usr/bin/env python3
"""Preview or install local Blender add-on ZIPs on macOS."""
import argparse
import shutil
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

LEGACY = """
import bpy, sys
path = sys.argv[sys.argv.index('--') + 1]
result = bpy.ops.preferences.addon_install(filepath=path, overwrite=False, enable_on_install=True)
if 'FINISHED' not in result:
    raise RuntimeError('Blender did not install this add-on')
if 'FINISHED' not in bpy.ops.wm.save_userpref():
    raise RuntimeError('Blender did not save its preferences')
"""


def archive_type(path):
    with ZipFile(path) as archive:
        files = {PurePosixPath(info.filename) for info in archive.infolist() if not info.is_dir()}
        if any(item.is_absolute() or '..' in item.parts for item in files):
            raise ValueError('unsafe archive path')
        if PurePosixPath('blender_manifest.toml') in files:
            return 'extension'
        modules = [item for item in files if item.name == '__init__.py' and len(item.parts) == 2
                   and item.parts[0].isidentifier()]
        if modules or any(len(item.parts) == 1 and item.suffix == '.py' and item.stem.isidentifier() for item in files):
            return 'legacy'
    raise ValueError('expected a Blender extension or legacy add-on ZIP')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=Path.home() / 'Documents' / 'blender-plugins')
    parser.add_argument('--blender', default='/Applications/Blender.app/Contents/MacOS/Blender')
    parser.add_argument('--install', action='store_true', help='Install and enable the listed archives')
    parser.add_argument('archives', nargs='*', help='Optional ZIP filenames from the folder')
    args = parser.parse_args()
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        parser.error(f'Folder does not exist: {folder}')
    if any(Path(name).name != name or Path(name).suffix.lower() != '.zip' for name in args.archives):
        parser.error('Provide ZIP filenames from the selected folder')
    candidates = [folder / name for name in args.archives] if args.archives else sorted(
        path for path in folder.iterdir() if path.is_file() and path.suffix.lower() == '.zip')
    if not candidates:
        parser.error(f'No ZIP files in {folder}')
    blender = shutil.which(args.blender)
    if args.install and not blender:
        parser.error('Blender executable not found. Use --blender with its full path.')
    failed = False
    for path in candidates:
        try:
            if path.resolve().parent != folder:
                raise ValueError('archive points outside the selected folder')
            kind = archive_type(path)
            print(f'{kind}: {path.name}', flush=True)
            if not args.install:
                continue
            if kind == 'extension':
                command = [blender, '--command', 'extension', 'install-file', '-r', 'user_default', '--enable', str(path)]
            else:
                command = [blender, '--background', '--python-exit-code', '1', '--python-expr', LEGACY, '--', str(path)]
            subprocess.run(command, check=True)
        except (BadZipFile, OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f'Skipped or failed: {path.name}: {error}', flush=True)
            failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
