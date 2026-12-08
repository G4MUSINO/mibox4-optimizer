MiBOX4 OPTIMIZER  -  version 1.5
Author: GAMUSINO
================================

Removes ads, tracking and unneeded apps from a Xiaomi Mi Box S / "Mi Box 4" with Android TV 9,
using adb from a Windows 10/11 PC. Nothing needs to be installed and the TV does not need root.
Everything the app does can be undone, except where stated.


*******************************************************************************
  SECURITY WARNING: CHECK YOUR MODEL AND ANDROID VERSION BEFORE USING IT
*******************************************************************************

COMPATIBLE (built and tested for this one):
  - Xiaomi Mi Box S, reference MDZ-22-AB or MDZ-22-AG.
    In some markets it is sold as "Mi Box 4".
    With Android TV 9.
    The system identifies it as model MIBOX4 (internal name "oneday").

PARTLY COMPATIBLE:
  - The same box with Android TV 8.1 (not updated).
    Everything works except AdGuard private DNS, which does not exist in Android 8.1:
    the app checks whether ads are really blocked and, if not, undoes it automatically.
    It is better to update first: Settings > Device Preferences > About > System update.

NOT COMPATIBLE (do not use it):
  - Chinese Mi Box 4 (MDZ-16-AA), with Chinese firmware and no Google.
  - Xiaomi TV Box S 2nd and 3rd generation, and any box with Google TV
    (Android 11 or later).
  - Any other model or brand (TV Stick, TV sets, other Android boxes).

HOW TO CHECK ON THE TV:
  Settings > Device Preferences > About
    - "Model" must say:                 MIBOX4
    - "Android TV OS version" must be:  9
  The reference (MDZ-22-AB / MDZ-22-AG) is on the label under the box.

THE APP ALSO CHECKS IT:
  - When it opens, it shows this warning and you must accept it to continue.
  - When connecting, it reads the model (MIBOX4), the internal name (oneday) and the Android
    version (9). If anything does not match, it explains what and blocks changes unless you
    decide to continue at your own risk.

Using the app on an incompatible model may leave the TV without a home screen or without
internet. The app makes a backup before changing anything and almost everything can be
undone, but you use it at your own risk.


LANGUAGES
---------
When the app opens, the security warning lets you choose the language: the warning changes immediately and the app opens in that language.

The app is available in Spanish, English, German, French, Italian, Portuguese, Romanian,
Polish, Turkish, Russian and Arabic. Choose the language in the "Language" list at the top
right: it changes immediately and is remembered for next time. The first time, it uses the
Windows language. "Open manual" (top left) opens this manual in the chosen language.
The OK / Cancel buttons of the message boxes appear in the Windows language.


BEFORE YOU START (on the TV, with the remote)
---------------------------------------------
1. Check the model and Android version (see above).
2. Settings > Device Preferences > About: press "Build" 7 times until it says you are a developer.
3. Settings > Device Preferences > Developer options: turn on "USB debugging".
4. Write down the TV's IP: Settings > Device Preferences > About > Status.
5. To remove the sponsored banner from the home screen, install "Projectivity Launcher"
   from Play Store (the app also has a button that opens its page on the TV).

On the PC: disconnect any VPN while you use the app (VPNs block the connection to the TV).


HOW TO USE
----------
1. Double-click MiBOX4 Optimizer (.exe / .bat) and read the security warning.
2. If you do not have adb, click "Download adb from Google" (official download from
   dl.google.com, ~7 MB).
3. Type the TV's IP (or click "Search network") and click "Connect".
   The first time, the TV asks whether to allow debugging: tick "Always allow" and accept.
4. Tick the steps you want. When you select one, the right side shows which packages it touches
   and which commands it uses. To see everything without changing anything, turn on
   "Simulation mode".
5. Click "Apply ticked steps". An automatic backup is made first.
   In the log at the bottom, each command is explained (# ...) before it runs (> ...).


THE STEPS
---------
Within each step, every app has its own checkbox: the recommended ones come ticked and you can untick any you want to keep.

- Ads and sponsored content: recommendation rows, PatchWall, Mi Channel and the automatic

  installation of promoted apps. The free channels Mi TV+ and Pluto TV are kept.
- Tracking and analytics: Xiaomi statistics, Alphonso (recognizes what you watch) and reports
  to Google.
- Preinstalled apps: Play Movies, Play Games, YouTube Music, Xiaomi video player, Camera,
  printing, ambient mode, MiLink and TalkBack.
- Optional (unticked): Chromecast and voice search. Tick it only if you do not use them.
- Replace the launcher: opens Projectivity and checks that it works; only then does it set it
  as the home screen and disable the Google one. If anything fails, it is undone automatically.
- AdGuard private DNS: blocks ad domains on the whole TV. Checks that there is still internet
  and that ads are really blocked; if not, it is undone automatically.
- Advertising ID: opens the Ads screen on the TV and you choose "Delete advertising ID".

The app NEVER touches: system UI, Settings, TV inputs, Bluetooth and remote, package installer,
Play Store or Google Play Services. If a package does not exist on your TV, it is skipped.


UNDO
----
- "Undo last step": reverts only the last applied step.
- "Undo everything": reverts all the changes made with the app on that TV, in reverse order.
Changes are stored per TV (by serial number), so it does not matter if the IP changes.
Cannot be undone: the deleted advertising ID (you can generate a new one on that screen).
When undoing the DNS, Android caches the answers: ad blocking may continue for a few minutes
(or until the TV restarts) even though the setting has been removed.


WHERE EVERYTHING IS STORED
--------------------------
Documents\MiBOX4 Optimizer\<MODEL>_<SERIAL NUMBER>\
  diario.json   changes made (what Undo uses)
  copias\       backup of each session: paquetes.csv, estado.txt, captura.png
Documents\MiBOX4 Optimizer\config.json   last IP and chosen language


IF SOMETHING GOES WRONG
-----------------------
- Windows blocks MiBOX4 Optimizer.exe ('Smart App Control'): the .exe is not digitally signed.
  Use the MiBOX4 Optimizer.bat version (MiBOX4 Optimizer.zip), which does exactly the same.
- It does not connect: check the IP, that the TV is on, that debugging is enabled and that the
  VPN is off. If adb gets stuck "offline", the app restarts its service on the PC by itself.
- The TV has no internet: click "Undo last step" if it was the DNS, or from a PC with adb:
    adb shell settings delete global private_dns_mode
- No home screen: on the TV, Settings > Apps > See all apps > Show system apps >
  Android TV Launcher > Enable. Or "Undo everything" from the app.


FILES
-----
  MiBOX4 Optimizer.bat     opens the app
  MiBOX4Optimizer.ps1      the window
  MiBOX4Optimizer.Core.ps1 the steps, the adb commands and the undo log (readable)
  lang\*.json              the app texts in each language
  README_es.txt            the manual in Spanish
  README_xx.txt            the manual in the other languages (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     single-file version (contains everything above)


--
MiBOX4 Optimizer v1.5
Author: GAMUSINO
Use it at your own risk.
