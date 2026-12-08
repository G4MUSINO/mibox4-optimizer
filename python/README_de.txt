MiBOX4 OPTIMIZER  -  Version 1.5
Autor: GAMUSINO
================================

Entfernt Werbung, Tracking und unnötige Apps von einer Xiaomi Mi Box S / "Mi Box 4" mit
Android TV 9, per adb von einem PC mit Windows 10/11. Es muss nichts installiert werden und der
Fernseher braucht kein Root. Alles, was die App tut, lässt sich rückgängig machen, außer wo
angegeben.


*******************************************************************************
  SICHERHEITSHINWEIS: PRÜFE MODELL UND ANDROID-VERSION, BEVOR DU SIE BENUTZT
*******************************************************************************

KOMPATIBEL (dafür entwickelt und getestet):
  - Xiaomi Mi Box S, Typ MDZ-22-AB oder MDZ-22-AG.
    In manchen Ländern als "Mi Box 4" verkauft.
    Mit Android TV 9.
    Im System heißt das Modell MIBOX4 (interner Name "oneday").

TEILWEISE KOMPATIBEL:
  - Dieselbe Box mit Android TV 8.1 (nicht aktualisiert).
    Alles funktioniert außer dem privaten AdGuard-DNS, das es in Android 8.1 nicht gibt:
    Die App prüft, ob Werbung wirklich blockiert wird, und macht es sonst selbst rückgängig.
    Besser vorher aktualisieren: Einstellungen > Geräteeinstellungen > Info > Systemupdate.

NICHT KOMPATIBEL (nicht verwenden):
  - Chinesische Mi Box 4 (MDZ-16-AA) mit chinesischer Firmware und ohne Google.
  - Xiaomi TV Box S der 2. und 3. Generation sowie jede Box mit Google TV
    (Android 11 oder neuer).
  - Jedes andere Modell und jede andere Marke (TV Stick, Fernseher, andere Android-Boxen).

SO PRÜFST DU ES AM FERNSEHER:
  Einstellungen > Geräteeinstellungen > Info
    - "Modell" muss lauten:              MIBOX4
    - "Android TV-Version" muss sein:    9
  Der Typ (MDZ-22-AB / MDZ-22-AG) steht auf dem Etikett unter der Box.

DIE APP PRÜFT ES AUCH SELBST:
  - Beim Öffnen zeigt sie diesen Hinweis, der bestätigt werden muss.
  - Beim Verbinden liest sie das Modell (MIBOX4), den internen Namen (oneday) und die
    Android-Version (9). Wenn etwas nicht passt, erklärt sie was und sperrt Änderungen, es sei
    denn, du entscheidest dich, auf eigene Verantwortung fortzufahren.

Auf einem nicht kompatiblen Modell kann der Fernseher ohne Startbildschirm oder ohne Internet
zurückbleiben. Die App erstellt vor jeder Änderung eine Sicherung und fast alles lässt sich
rückgängig machen, die Nutzung erfolgt jedoch auf eigene Verantwortung.


SPRACHEN
--------
Beim Öffnen der App kannst du die Sprache schon im Sicherheitshinweis wählen: Der Hinweis wechselt sofort und die App startet in dieser Sprache.

Die App gibt es auf Spanisch, Englisch, Deutsch, Französisch, Italienisch, Portugiesisch,
Rumänisch, Polnisch, Türkisch, Russisch und Arabisch. Wähle die Sprache oben rechts in der
Liste "Sprache": Sie wechselt sofort und wird für das nächste Mal gespeichert. Beim ersten
Start wird die Windows-Sprache verwendet. "Anleitung öffnen" (oben links) öffnet diese
Anleitung in der gewählten Sprache. Die Schaltflächen OK / Abbrechen der Meldungen erscheinen
in der Windows-Sprache.


BEVOR DU BEGINNST (am Fernseher, mit der Fernbedienung)
-------------------------------------------------------
1. Prüfe Modell und Android-Version (siehe oben).
2. Einstellungen > Geräteeinstellungen > Info: 7-mal auf "Build" drücken, bis die Meldung
   kommt, dass du Entwickler bist.
3. Einstellungen > Geräteeinstellungen > Entwickleroptionen: "USB-Debugging" einschalten.
4. Notiere die IP des Fernsehers: Einstellungen > Geräteeinstellungen > Info > Status.
5. Um das gesponserte Banner vom Startbildschirm zu entfernen, installiere
   "Projectivity Launcher" aus dem Play Store (die App hat auch eine Schaltfläche, die seine
   Seite am Fernseher öffnet).

Am PC: Trenne jedes VPN, solange du die App benutzt (VPNs blockieren die Verbindung zum TV).


BENUTZUNG
---------
1. Doppelklicke auf MiBOX4 Optimizer (.exe / .bat) und lies den Sicherheitshinweis.
2. Wenn du kein adb hast, klicke auf "adb von Google herunterladen" (offizieller Download von
   dl.google.com, ca. 7 MB).
3. Gib die IP des Fernsehers ein (oder klicke auf "Im Netz suchen") und dann auf "Verbinden".
   Beim ersten Mal fragt der Fernseher, ob Debugging erlaubt werden soll: "Immer zulassen"
   ankreuzen und bestätigen.
4. Markiere die gewünschten Schritte. Wenn du einen auswählst, siehst du rechts, welche Pakete
   er betrifft und welche Befehle er verwendet. Um alles ohne Änderungen zu sehen, schalte den
   "Simulationsmodus" ein.
5. Klicke auf "Markierte anwenden". Vorher wird automatisch eine Sicherung erstellt.
   Im Protokoll unten wird jeder Befehl erklärt (# ...), bevor er ausgeführt wird (> ...).


DIE SCHRITTE
------------
Innerhalb jedes Schritts hat jede App ihr eigenes Kästchen: Die empfohlenen sind markiert, und du kannst die abwählen, die du behalten willst.

- Werbung und gesponserte Inhalte: Empfehlungsreihen, PatchWall, Mi Channel und die
  automatische Installation beworbener Apps. Die kostenlosen Kanäle Mi TV+ und Pluto TV
  bleiben erhalten.
- Tracking und Analyse: Statistiken von Xiaomi, Alphonso (erkennt, was du schaust) und
  Berichte an Google.
- Vorinstallierte Apps: Play Filme, Play Spiele, YouTube Music, Videoplayer von Xiaomi,
  Kamera, Druckdienst, Ambient-Modus, MiLink und TalkBack.
- Optional (nicht markiert): Chromecast und Sprachsuche. Nur markieren, wenn du sie nicht nutzt.
- Launcher ersetzen: öffnet Projectivity und prüft, ob er funktioniert; erst dann wird er als
  Startbildschirm festgelegt und der Google-Launcher deaktiviert. Wenn etwas fehlschlägt, wird
  es automatisch rückgängig gemacht.
- Privates AdGuard-DNS: blockiert Werbedomains auf dem ganzen Fernseher. Prüft, ob es noch
  Internet gibt und Werbung wirklich blockiert wird; sonst wird es automatisch rückgängig
  gemacht.
- Werbe-ID: öffnet den Bildschirm "Werbung" am Fernseher und du wählst "Werbe-ID löschen".

Die App verändert NIE: System-UI, Einstellungen, TV-Eingänge, Bluetooth und Fernbedienung,
Paketinstallation, Play Store oder Google Play-Dienste. Wenn ein Paket auf deinem Fernseher
nicht existiert, wird es übersprungen.


RÜCKGÄNGIG MACHEN
-----------------
- "Letzten Schritt zurück": macht nur den zuletzt angewendeten Schritt rückgängig.
- "Alles zurück": macht alle Änderungen der App an diesem Fernseher in umgekehrter Reihenfolge
  rückgängig.
Änderungen werden pro Fernseher (nach Seriennummer) gespeichert, eine geänderte IP ist also
egal. Nicht rückgängig zu machen: die gelöschte Werbe-ID (auf demselben Bildschirm kannst du
eine neue erzeugen). Beim Rückgängigmachen des DNS speichert Android die Antworten zwischen:
Die Werbeblockierung kann noch einige Minuten (oder bis zum Neustart) anhalten, obwohl die
Einstellung bereits entfernt ist.


WO ALLES GESPEICHERT WIRD
-------------------------
Dokumente\MiBOX4 Optimizer\<MODELL>_<SERIENNUMMER>\
  diario.json   vorgenommene Änderungen (das nutzt "Rückgängig")
  copias\       Sicherung jeder Sitzung: paquetes.csv, estado.txt, captura.png
Dokumente\MiBOX4 Optimizer\config.json   letzte IP und gewählte Sprache


WENN ETWAS SCHIEFGEHT
---------------------
- Windows blockiert MiBOX4 Optimizer.exe ('Intelligente App-Steuerung'): Die .exe ist nicht digital
  signiert. Verwende die Version mit MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), die genau dasselbe tut.
- Keine Verbindung: Prüfe die IP, ob der Fernseher eingeschaltet und Debugging aktiv ist und ob
  das VPN aus ist. Hängt adb auf "offline", startet die App den Dienst am PC selbst neu.
- Der Fernseher hat kein Internet: Klicke auf "Letzten Schritt zurück", wenn es das DNS war,
  oder von einem PC mit adb:
    adb shell settings delete global private_dns_mode
- Kein Startbildschirm: am Fernseher Einstellungen > Apps > Alle Apps anzeigen >
  System-Apps anzeigen > Android TV Launcher > Aktivieren. Oder "Alles zurück" in der App.


DATEIEN
-------
  MiBOX4 Optimizer.bat     öffnet die App
  MiBOX4Optimizer.ps1      das Fenster
  MiBOX4Optimizer.Core.ps1 die Schritte, die adb-Befehle und das Protokoll zum Rückgängigmachen
  lang\*.json              die Texte der App in jeder Sprache
  README_es.txt            die Anleitung auf Spanisch
  README_xx.txt            die Anleitung in den anderen Sprachen (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     Ein-Datei-Version (enthält alles oben Genannte)


--
MiBOX4 Optimizer v1.5
Autor: GAMUSINO
Nutzung auf eigene Verantwortung.
