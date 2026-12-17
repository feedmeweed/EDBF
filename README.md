Elite Dangerous Blackhole Fix 0.3.814 by CMDR FEEDMEWEED
========================================================

- 0.3.814 is an unexpected/expected compatibility hotfix for Odyssey build 337764 with experimental new hull and canopy particle effects.

- 0.3.8 adds stellar feeding streams and tails, faster disc rendering, steadier starlight and smoother transitions in supercruise.
- 0.3.7 Further improvements to the new clouds and their light and proper LOD with automatic switch
  plus close distance FOV LOD for large or closeup discs.
- 0.3.6 uses local journal scans and the bundled community survey to choose each
  black hole’s nearest feeding body.Also improves on cloud rendering
- 0.3.5-cloudfix follows Elite Dangerous build 337337, which moved the game's scene
  constants and recompiled the shaders the mod used to identify them. That release also
  contains improvements to the volumetric disc and fixes to the trail buffer.
- 0.3.4 packaged the current tuned INIs and the star/flare fixes.
- 0.3.3 added the MIT-licensed Python tuner.
- 0.3.2 restored ED-UP flat-mode AA.
- 0.3.1 added per-body presets and temperature-coloured stellar flares.
- 0.3.0 added disc and flare bloom plus canopy reflection.

Install guide

1. Close the game and open the Odyssey folder at ...\Elite Dangerous\Products\elite-dangerous-odyssey-64\
2. Back up xinput9_1_0.dll if present. (e.g. rename it to xinput9_1_0.dll.bak)
3. On a fresh install, copy the DLL, edbf_disc.ini, real_bodies and tuner beside
   the game executable. When upgrading, replace the DLL and tuner. Back up
   your INIs before copying the shared preset and body profiles. Keep your
   own INIs wherever you prefer your edits.
4. Start the game and visit a black hole such as Maia B.

Tuner app
The tuner opens the shared preset and individual files in real_bodies.
See INSTALL.txt for the launch commands.

Tuning
Live disc settings apply within about a second of moving a knob in the UI.

Uinstall
Close the game and restore your backup DLL, or remove the mod DLL if no
original DLL was present.

Compatibility

EDBF supports flat mode on Proton. If you also use ED-UP, keep its d3d11.dll
in the game folder. See [INSTALL.txt](INSTALL.txt) for the Proton launch
option and tuner commands. VR is unsupported.

Happy exploration CMDRs o7
