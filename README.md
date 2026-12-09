 # Due to recent game update the mod is currently broken, fix is underway. 


Elite Dangerous Blackhole Fix 0.3.1 by CMDR FEEDMEWEED
======================================================

0.3.1 adds per-body accretion discs and temperature-coloured stellar flares. [Installation](INSTALL.txt)

BLOOM AND CANOPY REFLECTIONS
Bright parts of the accretion disc and flare cast a soft glow. To adjust it,
set EDPROBE_DISC_BLOOM in edbf_disc.ini from 0 to 1 (default 0.19). Zero
turns off EDBF bloom. Raise EDPROBE_DISC_BLOOM_THRESHOLD (default 0.75) to
limit it to brighter highlights. These settings also apply when the mod adds
ship lighting during its final composite.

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
available. Its reflection moves as you orbit the ship. Exterior strength defaults
to 0.5. Adjust EDPROBE_DISC_LIGHT_EXTERIOR to change its brightness or lower
EDPROBE_DISC_LIGHT_ROUGHNESS for a tighter reflection. Nearby geometry casts
contact shadows with edges set by EDPROBE_DISC_LIGHT_SHADOW_SOFTNESS.
Set EDPROBE_DISC_LIGHT=0 in edbf_disc.ini to turn surface lighting off.

INSTALL GUIDE

1. Close the game and open its .exe location: ...\Elite Dangerous\Products\elite-dangerous-odyssey-64\
2. Back up xinput9_1_0.dll if present. (e.g. rename it to xinput9_1_0.dll.bak)
3. Copy xinput9_1_0.dll and the real_bodies folder beside the game executable. For a fresh install, also copy edbf_disc.ini.
   Keep your existing edbf_disc.ini when upgrading to preserve your settings.
4. Start the game and visit any black hole, such as Maia B and enjoy the views.

TUNING
Live disc settings apply within about a second of saving edbf_disc.ini.
Startup environment options require a restart.
If the game folder is read-only (the usual Program Files case) do not try to
edit the ini there. Copy edbf_disc.ini into
%LOCALAPPDATA%\EDBF\
(Proton:
steamapps/compatdata/359320/pfx/drive_c/users/steamuser/AppData/Local/EDBF/ )
and edit that copy. It is loaded in preference to the copy beside the game
exe, and the "DISC cfg:" log line prints the full path of the file that won.
Since Elite isn't providing black hole mass in the system data so the appearance seeds
follow the current system name in the Player Journal (it's a buggy behavior,
this will change to seeding from body name in future updates). This is a tradeoff between variation
and visual stability. Saved Game is detected automatically; a custom journal directory
can be selected with the startup environment variable EDPROBE_JOURNAL_DIR.

UNINSTALL
Close the game and restore your backup DLL, or remove the mod DLL if no
original DLL was present.

COMPATIBILITY
EDBF's black-hole shader works alongside EDUP 0.23.0 in flat mode on Proton. Confirmed working with EDHM and EDCAS.
Compatibility with other mods is not tested. VR is confirmed not working for now.

A WORD OF CAUTION

The mod looks for it's configuration ini file specifically in the game exe location. 
This mod was developed and tested on Linux,  
Windows Defender might quarantine the DLL as it is unsigned.

Happy exploration CMDRs o7
