MiBOX4 OPTIMIZER  -  versão 1.5
Autor: GAMUSINO
===============================

Remove anúncios, rastreio e aplicações desnecessárias de uma Xiaomi Mi Box S / "Mi Box 4" com
Android TV 9, através do adb a partir de um PC com Windows 10/11. Não é preciso instalar nada
nem fazer root à TV. Tudo o que a aplicação faz pode ser anulado, salvo indicação em contrário.


*******************************************************************************
  AVISO DE SEGURANÇA: VERIFIQUE O MODELO E A VERSÃO DO ANDROID ANTES DE A UTILIZAR
*******************************************************************************

COMPATÍVEL (feita e testada para esta):
  - Xiaomi Mi Box S, referência MDZ-22-AB ou MDZ-22-AG.
    Nalguns mercados é vendida como "Mi Box 4".
    Com Android TV 9.
    O sistema identifica-a como modelo MIBOX4 (nome interno "oneday").

COMPATÍVEL SÓ EM PARTE:
  - A mesma box com Android TV 8.1 (sem atualizar).
    Tudo funciona exceto o DNS privado da AdGuard, que não existe no Android 8.1:
    a aplicação verifica se a publicidade é mesmo bloqueada e, se não for, anula sozinha.
    É melhor atualizar primeiro: Definições > Preferências do dispositivo > Acerca de >
    Atualização do sistema.

NÃO COMPATÍVEL (não a utilize):
  - Mi Box 4 chinesa (MDZ-16-AA), com firmware chinês e sem Google.
  - Xiaomi TV Box S de 2.ª e 3.ª geração e qualquer box com Google TV
    (Android 11 ou superior).
  - Qualquer outro modelo ou marca (TV Stick, televisores, outras boxes Android).

COMO VERIFICAR NA TV:
  Definições > Preferências do dispositivo > Acerca de
    - "Modelo" deve indicar:               MIBOX4
    - "Versão do Android TV" deve ser:     9
  A referência (MDZ-22-AB / MDZ-22-AG) está na etiqueta por baixo da box.

A APLICAÇÃO TAMBÉM VERIFICA:
  - Ao abrir, mostra este aviso, que tem de ser aceite para continuar.
  - Ao ligar, lê o modelo (MIBOX4), o nome interno (oneday) e a versão do Android (9).
    Se algo não corresponder, explica o quê e bloqueia as alterações, a menos que decida
    continuar por sua conta e risco.

Utilizar a aplicação num modelo não compatível pode deixar a TV sem ecrã inicial ou sem
internet. A aplicação faz uma cópia de segurança antes de alterar qualquer coisa e quase tudo
pode ser anulado, mas utiliza-a por sua conta e risco.


IDIOMAS
-------
Ao abrir a aplicação, o aviso de segurança permite escolher o idioma: o aviso muda de imediato e a aplicação abre nesse idioma.

A aplicação está disponível em espanhol, inglês, alemão, francês, italiano, português, romeno,
polaco, turco, russo e árabe. Escolha o idioma na lista "Idioma" no canto superior direito:
muda de imediato e fica guardado para a próxima vez. Da primeira vez usa o idioma do Windows.
"Abrir manual" (canto superior esquerdo) abre este manual no idioma escolhido.
Os botões OK / Cancelar das mensagens aparecem no idioma do Windows.


ANTES DE COMEÇAR (na TV, com o comando)
---------------------------------------
1. Verifique o modelo e a versão do Android (ver acima).
2. Definições > Preferências do dispositivo > Acerca de: prima 7 vezes "Compilação" até
   indicar que já é programador.
3. Definições > Preferências do dispositivo > Opções de programador: ative "Depuração USB".
4. Anote o IP da TV: Definições > Preferências do dispositivo > Acerca de > Estado.
5. Para retirar o banner patrocinado do ecrã inicial, instale o "Projectivity Launcher" a
   partir da Play Store (a aplicação também tem um botão que abre a respetiva página na TV).

No PC: desligue qualquer VPN enquanto utiliza a aplicação (as VPN bloqueiam a ligação à TV).


UTILIZAÇÃO
----------
1. Faça duplo clique em MiBOX4 Optimizer (.exe / .bat) e leia o aviso de segurança.
2. Se não tiver o adb, clique em "Transferir adb da Google" (transferência oficial de
   dl.google.com, ~7 MB).
3. Escreva o IP da TV (ou clique em "Procurar na rede") e clique em "Ligar".
   Da primeira vez, a TV pergunta se permite a depuração: marque "Permitir sempre" e aceite.
4. Marque os passos que quiser. Ao selecionar um, vê à direita que pacotes altera e que
   comandos usa. Para ver tudo sem alterar nada, ative o "Modo de simulação".
5. Clique em "Aplicar passos marcados". Primeiro é feita uma cópia de segurança automática.
   No registo em baixo, cada comando é explicado (# ...) antes de ser executado (> ...).


OS PASSOS
---------
Em cada passo, cada aplicação tem a sua caixa: as recomendadas vêm marcadas e pode desmarcar as que quiser manter.

- Anúncios e conteúdo patrocinado: filas de recomendações, PatchWall, Mi Channel e a
  instalação automática de aplicações promovidas. Os canais gratuitos Mi TV+ e Pluto TV são
  mantidos.
- Rastreio e estatísticas: estatísticas da Xiaomi, Alphonso (reconhece o que vê) e relatórios
  para a Google.
- Aplicações pré-instaladas: Play Filmes, Play Jogos, YouTube Music, leitor de vídeo da Xiaomi,
  Câmara, impressão, modo ambiente, MiLink e TalkBack.
- Opcional (desmarcado): Chromecast e pesquisa por voz. Marque só se não os usar.
- Substituir o launcher: abre o Projectivity e verifica que funciona; só então o define como
  ecrã inicial e desativa o da Google. Se algo falhar, é anulado automaticamente.
- DNS privado da AdGuard: bloqueia domínios de publicidade em toda a TV. Verifica que continua
  a haver internet e que a publicidade é mesmo bloqueada; caso contrário, é anulado
  automaticamente.
- ID de publicidade: abre o ecrã Anúncios na TV e escolhe "Eliminar ID de publicidade".

A aplicação NUNCA altera: interface do sistema, Definições, entradas de TV, Bluetooth e comando,
instalador de pacotes, Play Store nem os serviços Google Play. Se um pacote não existir na sua
TV, é ignorado.


ANULAR
------
- "Anular último passo": anula apenas o último passo aplicado.
- "Anular tudo": anula todas as alterações feitas com a aplicação nessa TV, por ordem inversa.
As alterações são guardadas por TV (pelo número de série), por isso não importa se o IP muda.
Não se pode anular: o ID de publicidade eliminado (pode gerar um novo no mesmo ecrã).
Ao anular o DNS, o Android guarda as respostas em cache: o bloqueio de publicidade pode
continuar alguns minutos (ou até reiniciar a TV), mesmo que a definição já tenha sido removida.


ONDE FICA TUDO GUARDADO
-----------------------
Documentos\MiBOX4 Optimizer\<MODELO>_<NÚMERO DE SÉRIE>\
  diario.json   alterações feitas (o que "Anular" usa)
  copias\       cópia de segurança de cada sessão: paquetes.csv, estado.txt, captura.png
Documentos\MiBOX4 Optimizer\config.json   último IP e idioma escolhido


SE ALGO CORRER MAL
------------------
- O Windows bloqueia o MiBOX4 Optimizer.exe ('Controlo Inteligente de Aplicações'): o .exe não está
  assinado digitalmente. Use a versão MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), que faz exatamente o mesmo.
- Não liga: verifique o IP, se a TV está ligada, se a depuração está ativa e a VPN desligada.
  Se o adb ficar "offline", a aplicação reinicia sozinha o serviço no PC.
- A TV fica sem internet: clique em "Anular último passo" se foi o DNS, ou a partir de um PC
  com adb:
    adb shell settings delete global private_dns_mode
- Sem ecrã inicial: na TV, Definições > Aplicações > Ver todas as aplicações > Mostrar
  aplicações do sistema > Android TV Launcher > Ativar. Ou "Anular tudo" na aplicação.


FICHEIROS
---------
  MiBOX4 Optimizer.bat     abre a aplicação
  MiBOX4Optimizer.ps1      a janela
  MiBOX4Optimizer.Core.ps1 os passos, os comandos adb e o registo para anular (pode ser lido)
  lang\*.json              os textos da aplicação em cada idioma
  README_es.txt            o manual em espanhol
  README_xx.txt            o manual nos outros idiomas (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     versão de um só ficheiro (contém tudo o que está acima)


--
MiBOX4 Optimizer v1.5
Autor: GAMUSINO
Utilize por sua conta e risco.
