Elite Dangerous Blackhole Fix 0.3.5-cloudfix by CMDR FEEDMEWEED
==============================================================

- 0.3.5-cloudfix follows Elite Dangerous build 337337, which moved the game's scene
  constants and recompiled the shaders the mod used to name them hash.This fix also
  contains improvements to the volumetric disc and fixes to the trail buffer.

- 0.3.4 packaged the current tuned INIs and the star/flare fixes.
- 0.3.3 added the MIT-licensed Python tuner.
- 0.3.2 restored ED-UP flat-mode AA.
- 0.3.1 added per-body presets and temperature-coloured stellar flares.
- 0.3.0 added disc and flare bloom plus canopy reflection.

INSTALL GUIDE

1. Close the game and open its .exe location: ...\Elite Dangerous\Products\elite-dangerous-odyssey-64\
2. Back up xinput9_1_0.dll if present. (e.g. rename it to xinput9_1_0.dll.bak)
3. Copy xinput9_1_0.dll and the real_bodies folder beside the game executable.
   For a fresh install, also copy edbf_disc.ini.
   Keep your existing edbf_disc.ini when upgrading to preserve your settings.
4. Start the game and visit any black hole, such as Maia B and enjoy the views.

TUNER APP
Now you can easily tune bodies to your liking. Four bespoke presets
are already installed. List of tuned bodies soon.

VOLUMETRIC DISC
Discs can be thick now, with optional multiplier from cloud noise.
Performance may vary.

BLOOM AND CANOPY REFLECTIONS
Bright parts of the accretion disc and flare cast a soft glow.

The flare now reflects from the glass in the external camera. Elite’s Bloom
setting controls glow on canopy reflections and ship surfaces lit in the HDR
scene.

SHIP LIGHTING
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

TUNING
Live disc settings apply within about a second of moving a knob in the UI.

UNINSTALL
Close the game and restore your backup DLL, or remove the mod DLL if no
original DLL was present.

COMPATIBILITY
EDBF's black-hole shader works alongside EDUP 0.23.0 in flat mode on Proton. Confirmed working with EDHM and EDCAS.
Compatibility with other mods is not tested. VR is confirmed not working for now.

A WORD OF CAUTION

This mod was developed and tested on Linux,  
Windows Defender might quarantine the DLL as it is unsigned.

Happy exploration CMDRs o7
