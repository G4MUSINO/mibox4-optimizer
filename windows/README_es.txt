MiBOX4 OPTIMIZER  -  versión 1.5
Autor: GAMUSINO
================================

Quita anuncios, rastreo y apps innecesarias de una Xiaomi Mi Box S / "Mi Box 4" con Android TV 9,
usando adb desde un PC con Windows 10/11. No hace falta instalar nada ni tener la TV rooteada.
Todo lo que hace la app se puede deshacer, salvo lo indicado.


*******************************************************************************
  AVISO DE SEGURIDAD: COMPRUEBA TU MODELO Y TU VERSIÓN DE ANDROID ANTES DE USARLA
*******************************************************************************

COMPATIBLE (hecha y probada para esta):
  - Xiaomi Mi Box S, referencia MDZ-22-AB o MDZ-22-AG.
    En algunos mercados se vende como "Mi Box 4".
    Con Android TV 9.
    En el sistema se identifica como modelo MIBOX4 (nombre interno "oneday").

COMPATIBLE SOLO EN PARTE:
  - La misma caja con Android TV 8.1 (sin actualizar).
    Todo funciona salvo el DNS privado de AdGuard, que no existe en Android 8.1:
    la app comprueba si bloquea anuncios de verdad y, si no, lo deshace sola.
    Mejor actualiza antes: Ajustes > Preferencias del dispositivo > Información >
    Actualización del sistema.

NO COMPATIBLE (no la uses):
  - Mi Box 4 china (MDZ-16-AA), con firmware chino y sin Google.
  - Xiaomi TV Box S de 2.ª y 3.ª generación, y cualquier caja con Google TV
    (Android 11 o superior).
  - Cualquier otro modelo o marca (TV Stick, televisores, otras cajas Android).

CÓMO COMPROBARLO EN LA TV:
  Ajustes > Preferencias del dispositivo > Información
    - "Modelo" debe decir:              MIBOX4
    - "Versión de Android TV" debe ser: 9
  La referencia (MDZ-22-AB / MDZ-22-AG) viene en la etiqueta de debajo de la caja.

LA APP TAMBIÉN LO COMPRUEBA:
  - Al abrirla, muestra este aviso y hay que aceptarlo para continuar.
  - Al conectar, lee el modelo (MIBOX4), el nombre interno (oneday) y la versión de Android (9).
    Si algo no coincide, explica qué y bloquea los cambios salvo que decidas seguir
    bajo tu responsabilidad.

Usar la app en un modelo no compatible puede dejar la TV sin pantalla de inicio o sin
internet. La app hace una copia de seguridad antes de cambiar nada y casi todo se puede
deshacer, pero úsala bajo tu responsabilidad.


IDIOMAS
-------
Al abrir la app, el aviso de seguridad te deja elegir el idioma: el aviso cambia al momento y la app se abre en ese idioma.

La app está en español, inglés, alemán, francés, italiano, portugués, rumano, polaco,
turco, ruso y árabe. Elige el idioma en la lista "Idioma" de arriba a la derecha: cambia al
momento y se recuerda para la próxima vez. La primera vez usa el idioma de Windows.
"Abrir manual" (arriba a la izquierda) abre este manual en el idioma elegido.
Los botones Aceptar / Cancelar de los avisos salen en el idioma de Windows.


ANTES DE EMPEZAR (en la TV, con el mando)
-----------------------------------------
1. Comprueba el modelo y la versión de Android (ver arriba).
2. Ajustes > Preferencias del dispositivo > Información: pulsa 7 veces "Compilación"
   hasta que diga que ya eres desarrollador.
3. Ajustes > Preferencias del dispositivo > Opciones de desarrollador: activa "Depuración USB".
4. Apunta la IP de la TV: Ajustes > Preferencias del dispositivo > Información > Estado.
5. Para quitar el banner patrocinado de la pantalla de inicio, instala "Projectivity Launcher"
   desde Play Store (la app también tiene un botón que abre su ficha en la TV).

En el PC: desconecta cualquier VPN mientras usas la app (bloquean la conexión con la TV).


USO
---
1. Haz doble clic en MiBOX4 Optimizer (.exe / .bat) y lee el aviso de seguridad.
2. Si no tienes adb, pulsa "Descargar adb de Google" (descarga oficial de dl.google.com, ~7 MB).
3. Escribe la IP de la TV (o pulsa "Buscar en la red") y pulsa "Conectar".
   La primera vez, la TV pregunta si permites la depuración: marca "Permitir siempre" y acepta.
4. Marca los pasos que quieras. Al seleccionar uno, a la derecha ves qué paquetes toca y qué
   comandos usa. Si quieres verlo todo sin cambiar nada, activa "Modo simulación".
5. Pulsa "Aplicar pasos marcados". Antes se hace una copia de seguridad automática.
   En el registro de abajo, cada comando se explica (# ...) antes de ejecutarse (> ...).


LOS PASOS
---------
Dentro de cada paso, cada app tiene su casilla: vienen marcadas las recomendadas y puedes desmarcar las que quieras conservar.

- Anuncios y contenido patrocinado: filas de recomendaciones, PatchWall, Mi Channel y la
  instalación automática de apps promocionadas. Se mantienen los canales gratuitos Mi TV+ y
  Pluto TV.
- Rastreo y analítica: estadísticas de Xiaomi, Alphonso (reconoce lo que ves) e informes a Google.
- Apps preinstaladas: Play Movies, Play Juegos, YouTube Music, reproductor de Xiaomi, Cámara,
  impresión, modo ambiente, MiLink y TalkBack.
- Opcional (desmarcado): Chromecast y búsqueda por voz. Márcalo solo si no los usas.
- Sustituir el launcher: abre Projectivity y comprueba que funciona; solo entonces lo fija como
  pantalla de inicio y desactiva el de Google. Si algo falla, se deshace solo.
- DNS privado de AdGuard: bloquea dominios de anuncios en toda la TV. Comprueba que sigue
  habiendo internet y que los anuncios se bloquean de verdad; si no, se deshace solo.
- ID de publicidad: abre la pantalla de Anuncios en la TV y tú eliges "Eliminar ID de publicidad".

La app NUNCA toca: interfaz del sistema, Ajustes, entradas de TV, Bluetooth y mando, instalador
de paquetes, Play Store ni Google Play Services. Si un paquete no existe en tu TV, se omite.


DESHACER
--------
- "Deshacer último paso": revierte solo el último paso aplicado.
- "Deshacer todo": revierte todos los cambios hechos con la app en esa TV, en orden inverso.
Los cambios se guardan por TV (por número de serie), así que da igual si la IP cambia.
No se puede deshacer: el ID de publicidad eliminado (puedes generar uno nuevo en esa pantalla).
Al deshacer el DNS, Android guarda las respuestas en caché: el bloqueo de anuncios puede seguir
unos minutos (o hasta reiniciar la TV) aunque el ajuste ya esté quitado.


DÓNDE SE GUARDA TODO
--------------------
Documentos\MiBOX4 Optimizer\<MODELO>_<NÚMERO DE SERIE>\
  diario.json   cambios hechos (lo que usa Deshacer)
  copias\       copia de seguridad de cada sesión: paquetes.csv, estado.txt, captura.png
Documentos\MiBOX4 Optimizer\config.json   última IP e idioma elegido


SI ALGO VA MAL
--------------
- Windows bloquea MiBOX4 Optimizer.exe ('Control inteligente de aplicaciones'): el .exe no está firmado
  digitalmente. Usa la versión con MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), que hace exactamente lo mismo.
- No conecta: revisa la IP, que la TV esté encendida, que la depuración esté activa y la VPN
  apagada. Si adb se queda "offline", la app reinicia su servicio en el PC sola.
- La TV se queda sin internet: pulsa "Deshacer último paso" si fue el DNS, o desde un PC con adb:
    adb shell settings delete global private_dns_mode
- Sin pantalla de inicio: en la TV, Ajustes > Aplicaciones > Ver todas > Mostrar apps del sistema >
  Launcher de Android TV > Habilitar. O "Deshacer todo" desde la app.


ARCHIVOS
--------
  MiBOX4 Optimizer.bat     abre la app
  MiBOX4Optimizer.ps1      la ventana
  MiBOX4Optimizer.Core.ps1 los pasos, los comandos adb y el diario para deshacer (se puede leer)
  lang\*.json              los textos de la app en cada idioma
  README_es.txt            este manual (español)
  README_xx.txt            el manual en los demás idiomas (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     versión de un solo archivo (lleva dentro todo lo anterior)


--
MiBOX4 Optimizer v1.5
Autor: GAMUSINO
Úsala bajo tu responsabilidad.
