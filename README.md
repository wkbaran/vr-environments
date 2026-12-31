<div align="center">

# VR Environments

**A rainy rooftop, a perch above the surf, a lounge above the clouds, a forest retreat, a ravine apartment, a city suite on floor 68, a repair shop beside the night train and private quarters aboard an interstellar survey ship.**

![Unreal Engine](https://img.shields.io/badge/Unreal_Engine-5.8_%C2%B7_5.9-31333B?logo=unrealengine&logoColor=white)
![OpenXR](https://img.shields.io/badge/VR-OpenXR-137D85)
![SteamVR](https://img.shields.io/badge/runtime-SteamVR-1B4267?logo=steam&logoColor=white)
![Blender](https://img.shields.io/badge/art-Blender-E87D0D?logo=blender&logoColor=white)
![Git LFS](https://img.shields.io/badge/assets-Git_LFS-6854AA?logo=git&logoColor=white)

[Environments](#environments) · [Getting started](#getting-started) · [Controls](#controls) · [Development](#development) · [Asset credits](docs/ASSETS.md)

</div>

## Environments

Rain City 2 revisits the original rooftop in UE 5.9. The original Rain City, Tideglass2 and Xpedition draw on videos by [Retrocausal Memories](https://www.youtube.com/channel/UC1JtuuVpw66uHXDVhZpQ1qA). Aura Flow Ambience inspired Amayadori. Verdant draws on a rainy cityscape by VantaBliss. Select a preview to enlarge it or a video still to watch the original on YouTube. Solenne, Undercroft and Sidereal have looping tours with a few seconds at each viewpoint. The stills below each tour open at full resolution.

| Unreal Engine preview | YouTube inspiration |
| :---: | :---: |
| [<img src="docs/images/RainCityLounge.png" alt="Two red sofas flank a lantern-lit table overlooking Rain City's neon skyline" width="480">](docs/images/RainCityLounge.png)<br>**Rain City** | [<img src="https://i.ytimg.com/vi/fxTH-zfnW-Y/maxres2.jpg" alt="A lantern-lit terrace above a rainy neon skyline" width="480">](https://www.youtube.com/watch?v=fxTH-zfnW-Y)<br>[▶ Neo Bangkok 2078](https://www.youtube.com/watch?v=fxTH-zfnW-Y) |
| [<img src="docs/images/RainCity2.png" alt="Red sofas and a gas fire above the rainy blue skyline of Neon Basin" width="480">](docs/images/RainCity2.png)<br>**Rain City 2** | [<img src="https://i.ytimg.com/vi/fxTH-zfnW-Y/maxres2.jpg" alt="Neo Bangkok at night" width="480">](https://www.youtube.com/watch?v=fxTH-zfnW-Y)<br>[Neo Bangkok 2078](https://www.youtube.com/watch?v=fxTH-zfnW-Y) |
| [<img src="docs/images/Tideglass2.png" alt="The Tideglass2 couch view with glowing cliff homes on the left, surf on the right and a fire beside the tea table" width="480">](docs/images/Tideglass2.png)<br>**Tideglass2** | [<img src="https://i.ytimg.com/vi/QfgOFJ8PJ1s/maxres2.jpg" alt="Cliffside homes and surf in Neo Atlantic" width="480">](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=452s)<br>[▶ Neo Atlantic at 7:32](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=452s) |
| [<img src="docs/images/Xpedition.png" alt="Xpedition’s ivory cabin, sofas and reflecting pool overlooking the clouds" width="480">](docs/images/Xpedition.png)<br>**Xpedition** | [<img src="https://i.ytimg.com/vi/WjY0s0ALnRU/maxres2.jpg" alt="A spacecraft lounge and reflecting pool above the clouds" width="480">](https://www.youtube.com/watch?v=WjY0s0ALnRU)<br>[▶ Stasis](https://www.youtube.com/watch?v=WjY0s0ALnRU) |
| [<img src="docs/images/Amayadori.png" alt="A quilted daybed and celadon tea set facing a window seat and rain in the cedars" width="480">](docs/images/Amayadori.png)<br>**Amayadori** | [<img src="https://i.ytimg.com/vi/PxA1NnGunMY/maxresdefault.jpg" alt="A lamp beside a forest window in the original video" width="480">](https://www.youtube.com/watch?v=PxA1NnGunMY)<br>[Cozy Bedroom Ambience for Night time Relaxation](https://www.youtube.com/watch?v=PxA1NnGunMY) |
| [<img src="docs/images/Verdant.png" alt="A passenger airship crossing the ravine between garden towers and a waterfall, seen from the daybed" width="480">](docs/images/Verdant.png)<br>**Verdant** · [Airship detail](docs/images/VerdantFerry.png) | [<img src="https://i.ytimg.com/vi/wBDbar0uGXY/hqdefault.jpg" alt="VantaBliss’s rainy solarpunk bedroom overlooking a tropical city" width="480">](https://www.youtube.com/watch?v=wBDbar0uGXY)<br>[Cozy Solarpunk Bedroom Ambience by VantaBliss](https://www.youtube.com/watch?v=wBDbar0uGXY) |
| [<picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/images/Solenne.png"><img src="docs/images/Solenne.webp" alt="Solenne’s rain-streaked skyline, tea service, daybed and listening shelf" width="480"></picture>](docs/images/Solenne.webp)<br>**Solenne** · [Still](docs/images/Solenne.png) · [Daybed](docs/images/SolenneDaybed.png) | [<img src="https://i.ytimg.com/vi/v2NjCGVxA8I/hqdefault.jpg" alt="One of the four city apartment references" width="480">](https://www.youtube.com/watch?v=v2NjCGVxA8I)<br>[All four references](Solenne/README.md) |
| [<picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/images/Undercroft.png"><img src="docs/images/Undercroft.webp" alt="Undercroft’s galley, electronics bench, transit map, exposed ceiling pipes and passing night train" width="480"></picture>](docs/images/Undercroft.webp)<br>**Undercroft** · [Still](docs/images/Undercroft.png) | [<img src="https://i.ytimg.com/vi/t5-ioZq_FU0/hqdefault.jpg" alt="Rainy rail district in Away From Everything" width="480">](https://www.youtube.com/watch?v=t5-ioZq_FU0)<br>[Away From Everything](https://www.youtube.com/watch?v=t5-ioZq_FU0) |
| [<picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/images/Sidereal.png"><img src="docs/images/Sidereal.webp" alt="Sidereal’s observation window, workstation, field journal and four nebulae before lights out" width="480"></picture>](docs/images/Sidereal.webp)<br>**Sidereal** · [Still](docs/images/Sidereal.png) | [<img src="https://i.ytimg.com/vi/bjQUCecur3w/hqdefault.jpg" alt="The dark observation bedroom that inspired Sidereal" width="480">](https://www.youtube.com/watch?v=bjQUCecur3w)<br>[Observation bedroom](https://www.youtube.com/watch?v=bjQUCecur3w) · [Cabin design and lights out](https://www.youtube.com/watch?v=ZEPQDxEXRBU) |

**[Rain City 2](RainCity2/README.md)** returns to Neon Basin with gusts sweeping across the terrace, runoff falling into the channel below the rail, a blue glass gas ring and a speckled celadon tea service. See the [rain, fire and tea guide](VRWorkflow/rain-fire-tea.md) for the settings and comparisons.

**Rain City** places you on a sheltered terrace overlooking Neon Basin. Watch air taxis cross the skyline, turn down the traffic, or listen to rain hitting the canopy and running through the gutters.

**[Tideglass2](Tideglass2/README.md)** overlooks the coast from a sheltered couch beside a fire bowl. Warm windows follow the cliff down to the sea. Watch swells curl over the rocks and water trickle back off the ledges.

**Xpedition** is a passenger lounge above the clouds. Sit by the reflecting pool, walk up to the bridge, or settle into the pilot’s seat and watch the cloud banks drift past.

**[Amayadori](Amayadori/README.md)** looks into a Japanese cedar forest. Settle on the daybed or pull a pillow onto the window seat. Turn down the rain and watch the last drops roll off the eaves.

**[Verdant](Verdant/README.md)** overlooks a tropical ravine from a glass corner. From the daybed, watch a three-deck airship pass between garden towers as waterfalls descend into the mist.

**[Solenne](Solenne/README.md)** looks across a residential district toward the city center. Watch aircraft pass below the glass, follow the rain on the weather console or settle in beside the listening shelf. The gallery shows the enhanced local edition. The public project uses the included pillows and procedural room interiors.

**[Undercroft](Undercroft/README.md)** is a former relay shop beside the elevated line. Watch the express pass the window, check the component listings at the workbench or step up to the railing above the noodle shop. The gallery shows the enhanced local edition. The public edition includes its own workshop props, cushions and procedural window interiors.

**[Sidereal](Sidereal/README.md)** is the last stop in the collection. Watch the dust drift across four nebulae, compare the surveyor’s notes with the view, or turn off the cabin lights and listen to the ship. The public edition uses a synthetic star catalog and original cushions.

| Environment | Unreal Engine | Project | Editor map |
| --- | --- | --- | --- |
| Rain City | 5.8 | `RainCity/AmbientRetreat.uproject` | `L_RainCity_V2` |
| Rain City 2 | 5.9 | `RainCity2/RainCity2.uproject` | `L_RainCity_V2` |
| Tideglass2 | 5.9 | `Tideglass2/Tideglass2.uproject` | `L_Tideglass2` |
| Xpedition | 5.9 | `Xpedition/Xpedition.uproject` | `L_Xpedition` |
| Amayadori | 5.9 | `Amayadori/Amayadori.uproject` | `L_Amayadori` |
| Verdant | 5.9 | `Verdant/Verdant.uproject` | `L_Verdant` |
| Solenne | 5.9 | `Solenne/Solenne.uproject` | `L_Solenne` |
| Undercroft | 5.9 | `Undercroft/Undercroft.uproject` | `L_Undercroft` |
| Sidereal | 5.9 | `Sidereal/Sidereal.uproject` | `L_Sidereal` |

## Getting started

Each world opens independently on Windows. Install the matching Unreal Engine version, Visual Studio C++ build tools with a Windows SDK, and [Git LFS](https://git-lfs.com/).

### Download one environment

For a smaller checkout, use the commands below in PowerShell. This example downloads Xpedition and the shared tools, documentation and asset catalog. To choose another world, replace `Xpedition` in **both** commands that name it with `RainCity`, `RainCity2`, `Tideglass2`, `Amayadori`, `Verdant`, `Solenne`, `Undercroft` or `Sidereal`. Use the folder name exactly as shown.

```powershell
git lfs install
git clone --sparse --filter=blob:none https://github.com/wkbaran/vr-environments.git
cd vr-environments
git config --local lfs.fetchinclude "Xpedition/**"
git sparse-checkout set Xpedition VRWorkflow AssetLibrary docs
git lfs pull
```

Sparse checkout selects the folders on disk. The local LFS filter keeps future pulls scoped to the chosen world. If the map is missing or a texture file contains a few lines of text, check `git sparse-checkout list` and `git config --get lfs.fetchinclude`, then run `git lfs pull` again.

To add Tideglass2 to the Xpedition checkout later, expand both selections.

```powershell
git config --local lfs.fetchinclude "Xpedition/**,Tideglass2/**"
git sparse-checkout add Tideglass2
git lfs pull
```

### Download all environments

For a fresh checkout of the full collection, use the following commands instead.

```powershell
git lfs install
git clone https://github.com/wkbaran/vr-environments.git
cd vr-environments
git lfs pull
```

### Open the environment

1. Open the project with the engine version in the table. Allow Unreal to build the native movement plugin (`SiderealRoom` in Sidereal, `UndercroftRoom` in Undercroft, `SolenneRoom` in Solenne, `VerdantRoom` in Verdant, `AmayaRoom` in Amayadori, `TerraceMotion` in the other worlds) and finish compiling shaders.
2. Check that the editor opens the map listed for your environment.
3. Choose **Play** for a desktop preview. For **VR Preview**, start SteamVR with the headset connected and SteamVR selected as the OpenXR runtime. Run one environment at a time.

## Controls

Press **M** or Menu on either Vive wand to open or close settings. Point and squeeze the trigger to select or drag. On desktop use Tab or ↑/↓ to focus, ←/→ to adjust and Enter to select. Close the panel and release held buttons before moving.

| Action | Vive | Desktop |
| --- | --- | --- |
| Glide when enabled | Click and hold the left pad off center | WASD |
| Teleport when enabled | Hold the top of the right pad, then release over a valid target | Use a view shortcut or WASD |
| Snap turn | Right pad left or right | Q / E |
| Cycle views or go home | Right pad center or bottom | C or Home |
| Recenter the selected view where available | Recenter in settings | F |
| Move or reset loose pillows where available | Hold a trigger near a pillow, then release to drop | P resets pillows in the newer worlds |

**Rain intensity** changes the storm. **Rain volume** and its individual layers change what you hear. To watch silent rain, mute the rain channels and leave intensity up. In the original Rain City and both Tideglass projects the rain switch is on/off and the slider controls sound. See the [per-world controls table](VRWorkflow/controls.md#current-implementations) for fire, lighting, movement and audio differences.

| World | Shortcuts with settings closed |
| --- | --- |
| Rain City 2 | F1–F4 select Home, Left sofa, Rail and Right sofa. R toggles rain and N toggles lamps. 1/2 adjust the three rain volumes together, 3/4 fire and 5/6 breeze. Mix Roof rain, Exterior rain, Eaves & runoff, City ambience and Cab motors separately in [settings](RainCity2/README.md#player-controls). |
| Rain City, both Tideglass projects and Xpedition | Number pairs adjust sound channels. Use C and Home for views. |
| Amayadori, Verdant and Solenne | 1–4 select seats. R pauses and restores rain. Verdant and Solenne start in Teleport mode on a fresh VR profile. |
| Undercroft | 1–4 select seats, 5 selects the fixed railing view and R toggles rain. |
| Sidereal | 1–5 select views including the fixed Port position. B cycles locations, N toggles Lights out and 6–9 toggle ship audio layers. |

If a dashboard interrupts a gesture, release the controls before resuming. The TerraceMotion projects look for the Beyond Audio Strap in VR and fall back to the default output. Windows playback settings stay unchanged.

## Development

Each project keeps its own configuration, content, tools and copy of the movement plugin. The floor boundaries, seat locations and sound controls vary by environment. Test shared input changes in each affected world.

Use `python VRWorkflow/inspect_project.py Tideglass2` from the repository root to check a project’s engine, maps and renderer settings. Substitute `RainCity`, `RainCity2`, `Xpedition`, `Amayadori`, or `Verdant` to inspect another world. The inspection runs without opening Unreal.

The [asset library](AssetLibrary/README.md) catalogs reusable materials and can restore verified source files for authoring. The existing environments include their imported Unreal assets and open without a separate library download.

Keep generated builds, local settings, shader caches and profiling captures out of Git. Use Git LFS for distributable project binaries, including Unreal packages, Blender scenes, mesh exports and audio.
