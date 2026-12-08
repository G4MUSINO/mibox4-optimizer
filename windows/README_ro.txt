MiBOX4 OPTIMIZER  -  versiunea 1.5
Autor: GAMUSINO
==================================

Elimină reclamele, urmărirea și aplicațiile inutile de pe un Xiaomi Mi Box S / "Mi Box 4" cu
Android TV 9, prin adb, de pe un PC cu Windows 10/11. Nu trebuie instalat nimic și televizorul
nu are nevoie de root. Tot ce face aplicația poate fi anulat, cu excepția celor menționate.


*******************************************************************************
  AVERTISMENT DE SECURITATE: VERIFICĂ MODELUL ȘI VERSIUNEA DE ANDROID ÎNAINTE
*******************************************************************************

COMPATIBIL (creată și testată pentru acesta):
  - Xiaomi Mi Box S, referința MDZ-22-AB sau MDZ-22-AG.
    În unele țări se vinde ca "Mi Box 4".
    Cu Android TV 9.
    Sistemul îl identifică drept modelul MIBOX4 (nume intern "oneday").

COMPATIBIL DOAR PARȚIAL:
  - Același box cu Android TV 8.1 (neactualizat).
    Totul funcționează în afară de DNS-ul privat AdGuard, care nu există în Android 8.1:
    aplicația verifică dacă reclamele sunt cu adevărat blocate și, dacă nu, anulează singură.
    Mai bine actualizează înainte: Setări > Preferințe dispozitiv > Despre >
    Actualizare de sistem.

NECOMPATIBIL (nu o folosi):
  - Mi Box 4 chinezesc (MDZ-16-AA), cu firmware chinezesc și fără Google.
  - Xiaomi TV Box S generația a 2-a și a 3-a și orice box cu Google TV
    (Android 11 sau mai nou).
  - Orice alt model sau marcă (TV Stick, televizoare, alte boxuri Android).

CUM VERIFICI PE TELEVIZOR:
  Setări > Preferințe dispozitiv > Despre
    - "Model" trebuie să fie:                  MIBOX4
    - "Versiunea Android TV" trebuie să fie:   9
  Referința (MDZ-22-AB / MDZ-22-AG) se află pe eticheta de sub box.

ȘI APLICAȚIA VERIFICĂ:
  - La deschidere afișează acest avertisment, care trebuie acceptat pentru a continua.
  - La conectare citește modelul (MIBOX4), numele intern (oneday) și versiunea Android (9).
    Dacă ceva nu se potrivește, explică ce anume și blochează modificările, cu excepția cazului
    în care decizi să continui pe propria răspundere.

Folosirea aplicației pe un model incompatibil poate lăsa televizorul fără ecran de pornire sau
fără internet. Aplicația face o copie de rezervă înainte de orice modificare și aproape totul
poate fi anulat, dar o folosești pe propria răspundere.


LIMBI
-----
La deschiderea aplicației, avertismentul de securitate îți permite să alegi limba: avertismentul se schimbă imediat și aplicația se deschide în acea limbă.

Aplicația este disponibilă în spaniolă, engleză, germană, franceză, italiană, portugheză,
română, poloneză, turcă, rusă și arabă. Alege limba din lista "Limbă" din dreapta sus: se
schimbă imediat și este reținută pentru data viitoare. Prima dată se folosește limba Windows.
"Deschide manualul" (stânga sus) deschide acest manual în limba aleasă.
Butoanele OK / Anulare ale mesajelor apar în limba Windows.


ÎNAINTE DE A ÎNCEPE (pe televizor, cu telecomanda)
--------------------------------------------------
1. Verifică modelul și versiunea Android (vezi mai sus).
2. Setări > Preferințe dispozitiv > Despre: apasă de 7 ori pe "Versiune" (Build) până când
   apare mesajul că ești dezvoltator.
3. Setări > Preferințe dispozitiv > Opțiuni pentru dezvoltatori: activează
   "Remedierea erorilor prin USB".
4. Notează IP-ul televizorului: Setări > Preferințe dispozitiv > Despre > Stare.
5. Pentru a elimina bannerul sponsorizat de pe ecranul de pornire, instalează
   "Projectivity Launcher" din Play Store (aplicația are și un buton care îi deschide pagina
   pe televizor).

Pe PC: deconectează orice VPN cât timp folosești aplicația (VPN-urile blochează conexiunea).


UTILIZARE
---------
1. Fă dublu clic pe MiBOX4 Optimizer (.exe / .bat) și citește avertismentul de securitate.
2. Dacă nu ai adb, apasă "Descarcă adb de la Google" (descărcare oficială de pe
   dl.google.com, ~7 MB).
3. Scrie IP-ul televizorului (sau apasă "Caută în rețea") și apoi "Conectează".
   Prima dată, televizorul întreabă dacă permiți depanarea: bifează "Permite întotdeauna" și
   acceptă.
4. Bifează pașii doriți. Când selectezi unul, în dreapta vezi ce pachete modifică și ce comenzi
   folosește. Pentru a vedea totul fără să modifici nimic, activează "Mod simulare".
5. Apasă "Aplică pașii bifați". Mai întâi se face automat o copie de rezervă.
   În jurnalul de jos, fiecare comandă este explicată (# ...) înainte de a fi executată (> ...).


PAȘII
-----
În fiecare pas, fiecare aplicație are propria căsuță: cele recomandate sunt bifate și le poți debifa pe cele pe care vrei să le păstrezi.

- Reclame și conținut sponsorizat: rânduri de recomandări, PatchWall, Mi Channel și
  instalarea automată a aplicațiilor promovate. Canalele gratuite Mi TV+ și Pluto TV sunt
  păstrate.
- Urmărire și statistici: statistici Xiaomi, Alphonso (recunoaște ce privești) și rapoarte
  către Google.
- Aplicații preinstalate: Play Filme, Play Jocuri, YouTube Music, playerul video Xiaomi,
  Cameră, imprimare, modul ambiental, MiLink și TalkBack.
- Opțional (nebifat): Chromecast și căutare vocală. Bifează doar dacă nu le folosești.
- Înlocuirea launcherului: deschide Projectivity și verifică dacă funcționează; abia apoi îl
  setează ca ecran de pornire și dezactivează launcherul Google. Dacă ceva eșuează, se anulează
  automat.
- DNS privat AdGuard: blochează domeniile de reclame pe tot televizorul. Verifică dacă mai
  există internet și dacă reclamele sunt cu adevărat blocate; altfel se anulează automat.
- ID de publicitate: deschide ecranul Anunțuri pe televizor, iar tu alegi
  "Șterge ID-ul de publicitate".

Aplicația NU atinge NICIODATĂ: interfața sistemului, Setările, intrările TV, Bluetooth și
telecomanda, instalatorul de pachete, Play Store sau serviciile Google Play. Dacă un pachet nu
există pe televizorul tău, este omis.


ANULARE
-------
- "Anulează ultimul pas": anulează doar ultimul pas aplicat.
- "Anulează tot": anulează toate modificările făcute cu aplicația pe acel televizor, în ordine
  inversă.
Modificările sunt salvate pe televizor (după numărul de serie), deci nu contează dacă IP-ul se
schimbă. Nu se poate anula: ID-ul de publicitate șters (poți genera unul nou pe același ecran).
La anularea DNS-ului, Android păstrează răspunsurile în memoria cache: blocarea reclamelor poate
continua câteva minute (sau până la repornirea televizorului), deși setarea a fost eliminată.


UNDE SE SALVEAZĂ TOTUL
----------------------
Documente\MiBOX4 Optimizer\<MODEL>_<NUMĂR DE SERIE>\
  diario.json   modificările făcute (ce folosește "Anulează")
  copias\       copia de rezervă a fiecărei sesiuni: paquetes.csv, estado.txt, captura.png
Documente\MiBOX4 Optimizer\config.json   ultimul IP și limba aleasă


DACĂ CEVA MERGE PROST
---------------------
- Windows blochează MiBOX4 Optimizer.exe ('Smart App Control'): fișierul .exe nu este semnat digital.
  Folosește versiunea cu MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), care face exact același lucru.
- Nu se conectează: verifică IP-ul, că televizorul este pornit, că depanarea este activă și că
  VPN-ul este oprit. Dacă adb rămâne "offline", aplicația îi repornește singură serviciul.
- Televizorul rămâne fără internet: apasă "Anulează ultimul pas" dacă a fost DNS-ul, sau de pe
  un PC cu adb:
    adb shell settings delete global private_dns_mode
- Fără ecran de pornire: pe televizor, Setări > Aplicații > Vezi toate aplicațiile > Afișează
  aplicațiile de sistem > Android TV Launcher > Activează. Sau "Anulează tot" din aplicație.


FIȘIERE
-------
  MiBOX4 Optimizer.bat     deschide aplicația
  MiBOX4Optimizer.ps1      fereastra
  MiBOX4Optimizer.Core.ps1 pașii, comenzile adb și jurnalul pentru anulare (poate fi citit)
  lang\*.json              textele aplicației în fiecare limbă
  README_es.txt            manualul în spaniolă
  README_xx.txt            manualul în celelalte limbi (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     versiunea într-un singur fișier (conține tot ce e mai sus)


--
MiBOX4 Optimizer v1.5
Autor: GAMUSINO
Folosește-o pe propria răspundere.
