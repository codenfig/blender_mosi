# blender_mosi

## Character, clothing, physics and camera setup

Close Blender before running the installer. The script uses the official Blender Extensions repository, which must be enabled in Preferences.

```sh
bash install_character_camera.sh
```

Pass an alternate Blender executable as the first argument if Blender is installed somewhere other than /Applications/Blender.app.

- [MPFB](https://extensions.blender.org/add-ons/mpfb/) creates human base meshes.
- [MakeClothes](https://static.makehumancommunity.org/assets/creatingassets/faq/how_can_i_create_clothes.html) fits modeled clothing to MakeHuman characters. If you have a compatible add-on ZIP, use `python3 install_local_addons.py --install "exact-file-name.zip"`.
- Blender's built-in Cloth, Collision and Rigid Body tools handle fabric and prop movement.
- Use Follow Path for camera travel, then [Camera Shakify](https://extensions.blender.org/add-ons/camera-shakify/) for subtle handheld motion.

The script installs MPFB and Camera Shakify. The physics tools and Follow Path are built into Blender.

## Install add-ons and assets from Downloads

Close Blender, then run:

```sh
bash install_downloads.sh
````

The installer uses Blender 4.2 or later. It looks in `~/Downloads` for the Cleaning Blender File extension, Auto Dance Camera add-on, Procedural Road and Superhero Fabric files, the Auto Rig Pro A/T-pose library, the Underwater Caustics Blender file, and the Octane plant archive. It reports missing files and partial downloads while continuing with the files it can use. The A/T-pose library requires an enabled Auto-Rig Pro installation. The Octane plant materials require Octane.

Pass a different downloads folder as the first argument or set `BLENDER_BIN` to point to a different Blender executable. Find the installed road and fabric materials under **Countryside Assets** in the Asset Browser. The downloads remain on your computer.
