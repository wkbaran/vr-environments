# Meridian for Solenne

Open `MeridianSignal.blend` with Blender 5.3.1. The file contains 151 marked mesh objects and their collections, totaling 1,626,873 triangles. It has no linked Blender libraries. Use the [contact sheet](CollectionSignal.png) to locate a model and [manifest](CollectionSignal.json) for dimensions in metres, triangles and material slots.

Append the desired `NL_<name>` collection or `SM_<name>` object. Check the origin and reset the catalog display transform before placing the object in a new room. Preserve the UVs and material order. Unreal measures distances in centimetres. The imported meshes and final shaders for Solenne already live in [Content](../../Solenne/Content/Solenne). Blender is optional for playing the scene.

The source and FBX fields record the original authoring and intermediate export filenames. These intermediates are not required. The Python recipes retain design history. The public collection excludes purchased linen and Fab source assets.

From this directory, run the following to check the Blender file against the manifest, the gallery backing, seating clearance and the individual rain streak IDs.

```sh
blender -b --factory-startup MeridianSignal.blend --python-exit-code 8 -P checkSignal.py
```
