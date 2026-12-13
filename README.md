# Elite Dangerous Blackhole Fix 0.3.7
By CMDR FEEDMEWEED

## What changed

- With **Use system conditions** enabled, automatic canopy exposure makes
  faint gas visible in the cockpit and external camera. Saving **Disc light gain**
  for an individual body keeps that body's gain manual.
- Stars illuminate nearby discs more strongly. Discs farther from a star
  get more light from their own emission. The flare and the light cast on
  your ship follow the colour of the hottest visible gas.
- Tenuous discs have cooler, broader clouds that turn more slowly when
  **Vary appearance** is enabled. Cloud frequency follows disc size.
- Volumetric clouds are on in the shared preset. **Performance → Cloud ray
  budget (MP)** starts at 2. Try 1 for speed or 0 for native resolution.

The [condition guide](CONDITION_PARAMETERS.md) lists the settings adjusted
from the local journal and bundled community survey. A multi-hole system
uses the nearest eligible donor for each hole. Isolated holes and incomplete
surveys show only a horizon unless you supply a preset.

## Install guide

1. Close the game and open the Odyssey folder at ...\Elite Dangerous\Products\elite-dangerous-odyssey-64\
2. Back up xinput9_1_0.dll if present. (e.g. rename it to xinput9_1_0.dll.bak)
3. On a fresh install, copy the DLL, edbf_disc.ini, real_bodies and tuner beside
   the game executable. When upgrading, replace the DLL and tuner. Back up
   your INIs before copying the shared preset and body profiles. Keep your
   own INIs wherever you prefer your edits.
4. Start the game and visit a black hole such as Maia B.

## Tuner app
The tuner opens the shared preset and individual files in real_bodies.
See INSTALL.txt for the launch commands.

## Volumetric disc
The Clouds page controls gas depth, coverage and motion. The shared preset
uses 3D clouds. HIP 63835 B has its own cloud budget of 1 MP and manual
light gains. Its jets are switched off.

## Bloom and canopy reflections
Bright parts of the accretion disc and flare cast a soft glow.

The flare reflects from the glass in the external camera. Elite’s Bloom
setting controls glow on canopy reflections and ship surfaces lit in the HDR
scene.

## Ship lighting
The bright side of the accretion disc lights the cockpit and external hull.
Cockpit panels pick up the color of their paint. Each fitting’s material
roughness, surface normals and reflectance shape its highlight. Contact shadows
follow nearby geometry. If cockpit material data is incomplete, the lighting
uses the existing depth-based cockpit shading.

External-camera lighting follows the ship’s material normals for curved panels,
paint detail and sharp seams. When the game renders without a recognized hull
material buffer, lighting estimates the surface orientation from scene depth.
The exterior light uses the hull’s diffuse and specular paint colors where
available. Its reflection moves as you orbit the ship.

## Tuning
Live disc settings apply within about a second of moving a knob in the UI.

## Uninstall
Close the game and restore your backup DLL, or remove the mod DLL if no
original DLL was present.

## Compatibility

EDBF supports flat mode on Proton. If you also use ED-UP, keep its d3d11.dll
in the game folder. See [INSTALL.txt](INSTALL.txt) for the Proton launch
option and tuner commands. VR is unsupported.

Happy exploration CMDRs o7
