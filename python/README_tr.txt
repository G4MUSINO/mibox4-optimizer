MiBOX4 OPTIMIZER  -  sürüm 1.5
Yazar: GAMUSINO
==============================

Android TV 9'lu bir Xiaomi Mi Box S / "Mi Box 4" cihazından reklamları, izlemeyi ve gereksiz
uygulamaları, Windows 10/11 bilgisayardan adb ile kaldırır. Hiçbir şey yüklemeniz veya
televizyonu rootlamanız gerekmez. Belirtilenler dışında uygulamanın yaptığı her şey geri
alınabilir.


*******************************************************************************
  GÜVENLİK UYARISI: KULLANMADAN ÖNCE MODELİ VE ANDROID SÜRÜMÜNÜ KONTROL EDİN
*******************************************************************************

UYUMLU (bunun için hazırlandı ve test edildi):
  - Xiaomi Mi Box S, referans MDZ-22-AB veya MDZ-22-AG.
    Bazı pazarlarda "Mi Box 4" adıyla satılır.
    Android TV 9 ile.
    Sistem onu MIBOX4 modeli olarak tanımlar (dahili adı "oneday").

KISMEN UYUMLU:
  - Android TV 8.1 (güncellenmemiş) ile aynı kutu.
    Android 8.1'de bulunmayan AdGuard özel DNS'i dışında her şey çalışır:
    uygulama reklamların gerçekten engellenip engellenmediğini kontrol eder, engellenmiyorsa
    kendisi geri alır. Önce güncellemek daha iyidir: Ayarlar > Cihaz Tercihleri > Hakkında >
    Sistem güncellemesi.

UYUMSUZ (kullanmayın):
  - Çin firmware'li ve Google'sız Çin Mi Box 4 (MDZ-16-AA).
  - 2. ve 3. nesil Xiaomi TV Box S ve Google TV'li tüm kutular (Android 11 veya üstü).
  - Diğer tüm modeller ve markalar (TV Stick, televizyonlar, diğer Android kutular).

TELEVİZYONDA NASIL KONTROL EDİLİR:
  Ayarlar > Cihaz Tercihleri > Hakkında
    - "Model" şu olmalı:               MIBOX4
    - "Android TV sürümü" şu olmalı:   9
  Referans (MDZ-22-AB / MDZ-22-AG) kutunun altındaki etikette yazar.

UYGULAMA DA KONTROL EDER:
  - Açılırken bu uyarıyı gösterir; devam etmek için kabul etmeniz gerekir.
  - Bağlanırken modeli (MIBOX4), dahili adı (oneday) ve Android sürümünü (9) okur. Bir şey
    eşleşmezse neyin eşleşmediğini açıklar ve sorumluluğu üstlenerek devam etmeye karar
    vermediğiniz sürece değişiklikleri engeller.

Uygulamayı uyumsuz bir modelde kullanmak televizyonu ana ekransız veya internetsiz
bırakabilir. Uygulama herhangi bir değişiklikten önce yedek alır ve neredeyse her şey geri
alınabilir, ancak kullanım sorumluluğu size aittir.


DİLLER
------
Uygulama açılırken dili güvenlik uyarısında seçebilirsiniz: uyarı hemen değişir ve uygulama o dilde açılır.

Uygulama İspanyolca, İngilizce, Almanca, Fransızca, İtalyanca, Portekizce, Rumence, Lehçe,
Türkçe, Rusça ve Arapça olarak kullanılabilir. Dili sağ üstteki "Dil" listesinden seçin:
hemen değişir ve bir sonraki sefer için hatırlanır. İlk seferde Windows dili kullanılır.
"Kılavuzu aç" (sol üst) bu kılavuzu seçilen dilde açar. Mesajlardaki Tamam / İptal düğmeleri
Windows dilinde görünür.


BAŞLAMADAN ÖNCE (televizyonda, kumandayla)
------------------------------------------
1. Modeli ve Android sürümünü kontrol edin (yukarıya bakın).
2. Ayarlar > Cihaz Tercihleri > Hakkında: geliştirici olduğunuzu söyleyene kadar
   "Derleme"ye 7 kez basın.
3. Ayarlar > Cihaz Tercihleri > Geliştirici seçenekleri: "USB hata ayıklama"yı açın.
4. Televizyonun IP adresini not edin: Ayarlar > Cihaz Tercihleri > Hakkında > Durum.
5. Ana ekrandaki sponsorlu afişi kaldırmak için Play Store'dan "Projectivity Launcher"ı
   yükleyin (uygulamada, televizyonda onun sayfasını açan bir düğme de vardır).

Bilgisayarda: uygulamayı kullanırken tüm VPN bağlantılarını kesin (VPN, televizyona
bağlantıyı engeller).


KULLANIM
--------
1. MiBOX4 Optimizer (.exe / .bat) dosyasına çift tıklayın ve güvenlik uyarısını okuyun.
2. adb yoksa "adb'yi Google'dan indir"e tıklayın (dl.google.com'dan resmî indirme, ~7 MB).
3. Televizyonun IP adresini yazın (veya "Ağda ara"ya tıklayın) ve "Bağlan"a tıklayın.
   İlk seferde televizyon hata ayıklamaya izin verilip verilmeyeceğini sorar:
   "Her zaman izin ver"i işaretleyip kabul edin.
4. İstediğiniz adımları işaretleyin. Birini seçtiğinizde sağda hangi paketlere dokunduğunu ve
   hangi komutları kullandığını görürsünüz. Hiçbir şeyi değiştirmeden her şeyi görmek için
   "Simülasyon modu"nu açın.
5. "İşaretlileri uygula"ya tıklayın. Önce otomatik bir yedek alınır.
   Alttaki kayıtta her komut çalıştırılmadan (> ...) önce açıklanır (# ...).


ADIMLAR
-------
Her adımda her uygulamanın kendi kutusu vardır: önerilenler işaretli gelir ve korumak istediklerinizin işaretini kaldırabilirsiniz.

- Reklamlar ve sponsorlu içerik: öneri satırları, PatchWall, Mi Channel ve tanıtılan
  uygulamaların otomatik yüklenmesi. Ücretsiz Mi TV+ ve Pluto TV kanalları korunur.
- İzleme ve analiz: Xiaomi istatistikleri, Alphonso (izlediklerinizi tanır) ve Google'a
  raporlar.
- Önceden yüklü uygulamalar: Play Filmler, Play Oyunlar, YouTube Music, Xiaomi video
  oynatıcısı, Kamera, yazdırma, ambiyans modu, MiLink ve TalkBack.
- İsteğe bağlı (işaretsiz): Chromecast ve sesli arama. Yalnızca kullanmıyorsanız işaretleyin.
- Launcher'ı değiştirme: Projectivity'yi açar ve çalıştığını kontrol eder; ancak ondan sonra
  ana ekran yapar ve Google launcher'ı devre dışı bırakır. Bir şey ters giderse otomatik olarak
  geri alınır.
- AdGuard özel DNS'i: tüm televizyonda reklam alan adlarını engeller. İnternetin hâlâ
  çalıştığını ve reklamların gerçekten engellendiğini kontrol eder; aksi hâlde otomatik olarak
  geri alınır.
- Reklam kimliği: televizyonda Reklamlar ekranını açar ve siz "Reklam kimliğini sil"i
  seçersiniz.

Uygulama ASLA şunlara dokunmaz: sistem arayüzü, Ayarlar, TV girişleri, Bluetooth ve kumanda,
paket yükleyici, Play Store veya Google Play Hizmetleri. Televizyonunuzda bulunmayan bir paket
atlanır.


GERİ ALMA
---------
- "Son adımı geri al": yalnızca son uygulanan adımı geri alır.
- "Tümünü geri al": uygulamayla o televizyonda yapılan tüm değişiklikleri ters sırayla geri
  alır.
Değişiklikler her televizyon için (seri numarasına göre) saklanır, bu yüzden IP değişse de
sorun olmaz. Geri alınamayan: silinen reklam kimliği (aynı ekranda yenisini oluşturabilirsiniz).
DNS geri alınırken Android yanıtları önbellekte tutar: ayar kaldırılmış olsa bile reklam
engelleme birkaç dakika (veya televizyon yeniden başlatılana kadar) sürebilir.


HER ŞEY NEREDE SAKLANIR
-----------------------
Belgeler\MiBOX4 Optimizer\<MODEL>_<SERİ NUMARASI>\
  diario.json   yapılan değişiklikler ("Geri al"ın kullandığı)
  copias\       her oturumun yedeği: paquetes.csv, estado.txt, captura.png
Belgeler\MiBOX4 Optimizer\config.json   son IP ve seçilen dil


BİR ŞEYLER TERS GİDERSE
-----------------------
- Windows MiBOX4 Optimizer.exe'yi engelliyor ('Akıllı Uygulama Denetimi'): .exe dijital olarak imzalı
  değil. Aynı işi yapan MiBOX4 Optimizer.bat sürümünü (MiBOX4 Optimizer.zip) kullanın.
- Bağlanmıyor: IP'yi, televizyonun açık olduğunu, hata ayıklamanın etkin olduğunu ve VPN'in
  kapalı olduğunu kontrol edin. adb "offline" durumunda takılırsa uygulama hizmetini kendisi
  yeniden başlatır.
- Televizyonda internet yok: sorun DNS ise "Son adımı geri al"a tıklayın veya adb'li bir
  bilgisayardan:
    adb shell settings delete global private_dns_mode
- Ana ekran yok: televizyonda Ayarlar > Uygulamalar > Tüm uygulamaları gör > Sistem
  uygulamalarını göster > Android TV Launcher > Etkinleştir. Veya uygulamadan "Tümünü geri al".


DOSYALAR
--------
  MiBOX4 Optimizer.bat     uygulamayı açar
  MiBOX4Optimizer.ps1      pencere
  MiBOX4Optimizer.Core.ps1 adımlar, adb komutları ve geri alma kaydı (okunabilir)
  lang\*.json              her dilde uygulama metinleri
  README_es.txt            İspanyolca kılavuz
  README_xx.txt            diğer dillerdeki kılavuz (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     tek dosya sürümü (yukarıdakilerin hepsini içerir)


--
MiBOX4 Optimizer v1.5
Yazar: GAMUSINO
Kullanım sorumluluğu size aittir.
