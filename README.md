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

## Replace low-poly villagers with supplied 3D models

Use the new [character replacement guide](CHARACTER_REPLACEMENT.md) to add the eight supplied FBX/GLB/OBJ characters to all five Tanzanian village scenes. The Blender batch runner produces separate character-enhanced .blend files, keeps the originals intact, and removes recognized low-poly characters from the rendered output. The third-party model ZIPs must be supplied locally.
