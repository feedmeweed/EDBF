Elite Dangerous Blackhole Fix 0.3.9 by CMDR FEEDMEWEED
========================================================

- 0.3.9 adds interactions of objects with the ship and camera and ED-UP fixes.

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

## Install

Close Odyssey and back up your existing DLL and presets. On a fresh install,
copy `xinput9_1_0.dll`, `edbf_disc.ini` and `real_bodies` into the folder
containing `EliteDangerous64.exe`. To upgrade, replace the DLL and add
only missing presets. Edit the INIs to tune the effects in flight.

See [INSTALL.txt](INSTALL.txt) for Proton launch options, ED-UP compatibility
and removal instructions. This build supports flat mode and ships without
the tuner.

Happy exploration CMDRs o7
