MiBOX4 OPTIMIZER  -  versione 1.5
Autore: GAMUSINO
=================================

Rimuove pubblicità, tracciamento e app inutili da una Xiaomi Mi Box S / "Mi Box 4" con
Android TV 9, tramite adb da un PC con Windows 10/11. Non serve installare nulla né avere la
TV con root. Tutto ciò che fa l'app si può annullare, salvo dove indicato.


*******************************************************************************
  AVVISO DI SICUREZZA: VERIFICA IL MODELLO E LA VERSIONE DI ANDROID PRIMA DI USARLA
*******************************************************************************

COMPATIBILE (realizzata e testata per questo):
  - Xiaomi Mi Box S, codice MDZ-22-AB o MDZ-22-AG.
    In alcuni mercati è venduta come "Mi Box 4".
    Con Android TV 9.
    Il sistema la identifica come modello MIBOX4 (nome interno "oneday").

COMPATIBILE SOLO IN PARTE:
  - Lo stesso box con Android TV 8.1 (non aggiornato).
    Funziona tutto tranne il DNS privato di AdGuard, che non esiste in Android 8.1:
    l'app verifica se la pubblicità viene davvero bloccata e, se no, annulla da sola.
    Meglio aggiornare prima: Impostazioni > Preferenze dispositivo > Info >
    Aggiornamento di sistema.

NON COMPATIBILE (non usarla):
  - Mi Box 4 cinese (MDZ-16-AA), con firmware cinese e senza Google.
  - Xiaomi TV Box S di 2ª e 3ª generazione e qualsiasi box con Google TV
    (Android 11 o successivo).
  - Qualsiasi altro modello o marca (TV Stick, televisori, altri box Android).

COME VERIFICARLO SULLA TV:
  Impostazioni > Preferenze dispositivo > Info
    - "Modello" deve indicare:              MIBOX4
    - "Versione di Android TV" deve essere: 9
  Il codice (MDZ-22-AB / MDZ-22-AG) è sull'etichetta sotto il box.

ANCHE L'APP LO VERIFICA:
  - All'apertura mostra questo avviso, che va accettato per continuare.
  - Alla connessione legge il modello (MIBOX4), il nome interno (oneday) e la versione di
    Android (9). Se qualcosa non corrisponde, spiega cosa e blocca le modifiche, a meno che tu
    decida di continuare sotto la tua responsabilità.

Usare l'app su un modello non compatibile può lasciare la TV senza schermata home o senza
internet. L'app fa un backup prima di modificare qualsiasi cosa e quasi tutto si può annullare,
ma la usi sotto la tua responsabilità.


LINGUE
------
All'apertura, l'avviso di sicurezza ti permette di scegliere la lingua: l'avviso cambia subito e l'app si apre in quella lingua.

L'app è disponibile in spagnolo, inglese, tedesco, francese, italiano, portoghese, rumeno,
polacco, turco, russo e arabo. Scegli la lingua nell'elenco "Lingua" in alto a destra: cambia
subito e viene ricordata per la volta successiva. La prima volta usa la lingua di Windows.
"Apri il manuale" (in alto a sinistra) apre questo manuale nella lingua scelta.
I pulsanti OK / Annulla dei messaggi compaiono nella lingua di Windows.


PRIMA DI INIZIARE (sulla TV, con il telecomando)
------------------------------------------------
1. Verifica il modello e la versione di Android (vedi sopra).
2. Impostazioni > Preferenze dispositivo > Info: premi 7 volte "Build" finché non dice che
   sei uno sviluppatore.
3. Impostazioni > Preferenze dispositivo > Opzioni sviluppatore: attiva "Debug USB".
4. Annota l'IP della TV: Impostazioni > Preferenze dispositivo > Info > Stato.
5. Per togliere il banner sponsorizzato dalla schermata home, installa "Projectivity Launcher"
   dal Play Store (l'app ha anche un pulsante che apre la sua pagina sulla TV).

Sul PC: disconnetti qualsiasi VPN mentre usi l'app (le VPN bloccano la connessione alla TV).


USO
---
1. Fai doppio clic su MiBOX4 Optimizer (.exe / .bat) e leggi l'avviso di sicurezza.
2. Se non hai adb, fai clic su "Scarica adb da Google" (download ufficiale da dl.google.com,
   ~7 MB).
3. Scrivi l'IP della TV (o fai clic su "Cerca in rete") e poi su "Connetti".
   La prima volta la TV chiede se consentire il debug: seleziona "Consenti sempre" e accetta.
4. Seleziona i passaggi che vuoi. Selezionandone uno, a destra vedi quali pacchetti tocca e
   quali comandi usa. Per vedere tutto senza modificare nulla, attiva la "Modalità simulazione".
5. Fai clic su "Applica selezionati". Prima viene fatto un backup automatico.
   Nel registro in basso ogni comando viene spiegato (# ...) prima di essere eseguito (> ...).


I PASSAGGI
----------
In ogni passaggio, ogni app ha la sua casella: quelle consigliate sono selezionate e puoi deselezionare quelle che vuoi tenere.

- Pubblicità e contenuti sponsorizzati: righe di consigli, PatchWall, Mi Channel e
  l'installazione automatica di app promosse. I canali gratuiti Mi TV+ e Pluto TV vengono
  mantenuti.
- Tracciamento e statistiche: statistiche di Xiaomi, Alphonso (riconosce ciò che guardi) e
  segnalazioni a Google.
- App preinstallate: Play Film, Play Giochi, YouTube Music, lettore video Xiaomi, Fotocamera,
  stampa, modalità ambiente, MiLink e TalkBack.
- Facoltativo (non selezionato): Chromecast e ricerca vocale. Selezionalo solo se non li usi.
- Sostituire il launcher: apre Projectivity e verifica che funzioni; solo allora lo imposta come
  schermata home e disattiva quello di Google. Se qualcosa va storto, si annulla da solo.
- DNS privato di AdGuard: blocca i domini pubblicitari su tutta la TV. Verifica che ci sia
  ancora internet e che la pubblicità sia davvero bloccata; altrimenti si annulla da solo.
- ID pubblicità: apre la schermata Annunci sulla TV e tu scegli "Elimina ID pubblicità".

L'app non tocca MAI: interfaccia di sistema, Impostazioni, ingressi TV, Bluetooth e
telecomando, installatore di pacchetti, Play Store né Google Play Services. Se un pacchetto non
esiste sulla tua TV, viene saltato.


ANNULLARE
---------
- "Annulla ultimo passaggio": annulla solo l'ultimo passaggio applicato.
- "Annulla tutto": annulla tutte le modifiche fatte con l'app su quella TV, in ordine inverso.
Le modifiche sono salvate per TV (per numero di serie), quindi non importa se l'IP cambia.
Non si può annullare: l'ID pubblicità eliminato (puoi generarne uno nuovo nella stessa
schermata). Annullando il DNS, Android tiene le risposte in cache: il blocco della pubblicità
può durare ancora qualche minuto (o fino al riavvio della TV) anche se l'impostazione è già
stata rimossa.


DOVE VIENE SALVATO TUTTO
------------------------
Documenti\MiBOX4 Optimizer\<MODELLO>_<NUMERO DI SERIE>\
  diario.json   modifiche fatte (ciò che usa "Annulla")
  copias\       backup di ogni sessione: paquetes.csv, estado.txt, captura.png
Documenti\MiBOX4 Optimizer\config.json   ultimo IP e lingua scelta


SE QUALCOSA VA STORTO
---------------------
- Windows blocca MiBOX4 Optimizer.exe ('Smart App Control'): il .exe non è firmato digitalmente.
  Usa la versione con MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), che fa esattamente lo stesso.
- Non si connette: controlla l'IP, che la TV sia accesa, che il debug sia attivo e la VPN
  spenta. Se adb resta "offline", l'app riavvia da sola il servizio sul PC.
- La TV resta senza internet: fai clic su "Annulla ultimo passaggio" se è stato il DNS, oppure
  da un PC con adb:
    adb shell settings delete global private_dns_mode
- Nessuna schermata home: sulla TV, Impostazioni > App > Vedi tutte le app > Mostra app di
  sistema > Android TV Launcher > Attiva. Oppure "Annulla tutto" dall'app.


FILE
----
  MiBOX4 Optimizer.bat     apre l'app
  MiBOX4Optimizer.ps1      la finestra
  MiBOX4Optimizer.Core.ps1 i passaggi, i comandi adb e il registro per annullare (leggibile)
  lang\*.json              i testi dell'app in ogni lingua
  README_es.txt            il manuale in spagnolo
  README_xx.txt            il manuale nelle altre lingue (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     versione in un solo file (contiene tutto quanto sopra)


--
MiBOX4 Optimizer v1.5
Autore: GAMUSINO
Usala sotto la tua responsabilità.
