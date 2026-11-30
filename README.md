Elite Dangerous Blackhole Fix 0.2.5 by CMDR FEEDMEWEED
======================================================

THIS RELEASE
Disc cloud noise affects opacity only. The outer opacity now follows the
brightness fade to soften dark rims over bright stars. Existing settings work.

INSTALL GUIDE

1. Close the game and open its .exe location: ...\Elite Dangerous\Products\elite-dangerous-odyssey-64\
2. Back up xinput9_1_0.dll if present. (e.g. rename it to xinput9_1_0.dll.bak)
3. Copy modified xinput9_1_0.dll and, for a new installation, edbf_disc.ini.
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
Not compatible with EDUP as for today. Confirmed working with EDHM and EDCAS.
Compatibility with other mods is not tested. VR is confirmed not working for now.

A WORD OF CAUTION

This mod was developed and tested on Linux,  
Windows Defender might quarantine the DLL as it is unsigned.

Happy exploration CMDRs o7
