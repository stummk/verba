# Verba — Benutzerhandbuch

Verba wandelt Audioaufnahmen in bearbeitbaren Text um — vollständig lokal, mit
optionaler KI-Bereinigung/Übersetzung, PDF-Export, semantischer Suche und einer
öffentlichen Transkriptions-API.

## Installation & Starten {#install}

**Fertige Pakete** (Releases-Seite des Projekts):

- **Windows:** `Verba-Setup-….exe` — Doppelklick, Assistent, Startmenü-Eintrag.
  Der Assistent fragt nach zwei Ordnern: dem Programmordner und dem
  **Datenordner**, in dem Aufnahmen, Transkripte, Datenbank, Modelle und
  nachinstallierte Komponenten liegen (voreingestellt `%LOCALAPPDATA%\Verba`).
  Der Datenordner übersteht Updates und die Deinstallation. Ein vorhandener
  wird nicht verschoben — wer bei einer neuen Installation einen anderen
  wählt, fängt dort neu an. Ein Update installiert Verba selbst (siehe
  *Aktualisieren*) und behält den gewählten Datenordner; der neue Installer
  über die bestehende Installation funktioniert weiterhin.
- **Linux-Desktop:** `Verba-….AppImage` — ausführbar machen und starten.
- **Linux-Server:** `verba-server-….zip` entpacken und `sudo ./deploy/install.sh`
  ausführen — richtet Dienst (systemd) und Autostart ein; Vorlagen für
  nginx/Caddy liegen bei. Bei einer bestehenden Installation aktualisiert
  derselbe Befehl Verba automatisch und erhält Daten und Arbeitsbereiche.

**Aus dem Quellcode:**

- **Windows:** Doppelklick auf `start.bat`
- **Linux:** `./start.sh` im Projektordner
- **Server:** `./start.sh --server --port 8710` — erreichbar über IP/Domain,
  auch hinter einem Reverse Proxy (WebSocket `/ws` durchreichen)

Beim ersten Start werden die Grundkomponenten automatisch eingerichtet; die
Anwendung öffnet sich im Browser unter `http://127.0.0.1:8710`.

**Adresse beim Start.** Jeder Start schreibt in die Konsole, worauf Verba
hört — im Servermodus mit allen IP-Adressen des Rechners, damit von einem
anderen Gerät klar ist, wohin:

```
------------------------------------------------------
Verba 0.1.0 - server mode
  listening on   http://0.0.0.0:8710  (all interfaces)
  local          http://127.0.0.1:8710
  network        http://192.168.1.50:8710
  data directory /opt/verba/data
  stop with Ctrl+C
------------------------------------------------------
```

Als **Dienst** (systemd) landet derselbe Block im Journal:
`systemctl status verba` zeigt ihn am Ende, `journalctl -u verba` von Anfang
an. Zusätzlich steht die Adresse in der ersten Zeile des Anwendungsprotokolls
(`data/logs/`), also auch bei einem Dienst, der seit Wochen läuft. Ist der
Port belegt, sagt Verba das in einer Zeile und startet nicht — statt mit
einem Python-Stacktrace abzubrechen.

Im Desktopmodus schließt der Knopf **✕** oben rechts den Verba-Tab und
beendet den lokalen Prozess. Auch ohne diesen Knopf beendet sich der
Desktopserver: sobald der letzte Verba-Tab (oder der ganze Browser)
geschlossen ist, hält er sich noch wenige Sekunden für ein Neuladen offen und
beendet sich dann von selbst. Im Servermodus bleibt Verba dagegen weiter
aktiv, bis der Dienst gestoppt wird.

Beim Beenden gibt Verba den Speicher der lokalen Modelle zurück: der lokale
Sprachmodell-Server wird gestoppt, das Whisper-Modell und das Modell der Suche
werden entladen. Nach dem Schließen des Fensters bleibt also kein Modell im
Arbeitsspeicher oder im Grafikspeicher liegen. Wird Verba hart beendet
(Task-Manager, Stromausfall), bleibt dafür keine Gelegenheit — unter Windows
nimmt Verba den KI-Server trotzdem mit, und ein dennoch übrig gebliebener wird
beim nächsten Start gestoppt.

Verba ist eine **PWA**: Im Browser lässt sich die App „installieren" (Symbol in
der Adressleiste bzw. „Zum Startbildschirm hinzufügen") und fühlt sich dann wie
eine eigenständige App an. Die Oberfläche lädt auch ohne Verbindung; sobald der
Server wieder erreichbar ist, geht es automatisch weiter.

## Aktualisieren {#updates}

Verba schaut einmal täglich, ob es eine neuere Version gibt, und sagt es dann:
als kurze Meldung, solange die App offen ist, und als Hinweis auf der
Startseite. Installieren kann das nur ein Administrator.

**Einstellungen → System** zeigt oben die laufende Version. Daneben stehen
zwei runde Knöpfe: der Kreispfeil sucht sofort nach einer neuen Version, ohne
auf die tägliche Prüfung zu warten, und der Pfeil nach unten installiert sie.
Gibt es eine neuere Version, ist dieser Knopf aktiv und hervorgehoben — sein
Tooltip nennt sie („Auf 0.1.2 aktualisieren"); ist die laufende Version die
neueste, bleibt er inaktiv. Die Zeile darunter sagt in Worten, was gerade
gilt.

Ein Klick lädt das Paket, das zu dieser Installation gehört, und installiert
es. Was dabei geschieht, steht Zeile für Zeile im Aktualisierungsprotokoll
unter dem Knopf: Download, Prüfung, Installation, Neustart. Das Protokoll ist
nur während der Installation zu sehen — nach dem Neustart steht in der Zeile
oben die neue Versionsnummer, und das ist die Antwort.

- **Windows:** Der Installer läuft ohne Assistent. Windows fragt einmal nach
  der Berechtigung — das ist der einzige Klick, der bleibt. Danach schließt
  sich Verba, der Installer tauscht die Dateien aus und startet Verba wieder.
- **Linux-Desktop:** Die laufende AppImage-Datei wird durch die neue ersetzt
  und neu gestartet.
- **Linux-Server:** Verba aktualisiert die Abhängigkeiten, ersetzt die
  Anwendungsdateien und startet den Dienst neu.
- **Quellcode-Installation:** Hier aktualisiert `git pull`. Der Knopf bleibt
  inaktiv und nennt den Grund.

Die alte Version wird dabei entfernt — sie wird nicht mehr gebraucht, sobald
die neue läuft. Alles, was zählt, gehört ohnehin nicht dazu: Datenbank,
Protokolle, Einstellungen, Arbeitsbereiche und heruntergeladene Modelle
liegen außerhalb der Programmdateien und bleiben unberührt. Läuft Verba auf
einem Server nicht als Dienst, sagt das Protokoll am Ende, dass ein Neustart
nötig ist.

Die Suche fragt bei GitHub nach dem neuesten Release. Wer das nicht möchte,
schaltet **Automatisch nach neuen Versionen suchen** in Einstellungen →
System ab; dann verlässt dafür keine Anfrage den Rechner, und Updates laufen
über die Releases-Seite des Projekts.

### Die Systempakete des Servers

Läuft Verba auf einem Linux-Server, steht unter der Versionszeile eine zweite
Zeile: **Linux-Server**, mit einem runden Knopf, der die Systempakete der
Maschine aktualisiert — `apt update` und `apt upgrade`, also genau das, was
man sonst über SSH eintippt. Auf Windows und auf dem Desktop gibt es diese
Zeile nicht.

Ein Klick startet beides und zeigt darunter das Serverprotokoll: jede Zeile,
die apt ausgibt, während sie entsteht. Das Protokoll wird nicht gespeichert —
es ist der Mitschnitt dieses einen Vorgangs. Verba selbst bleibt dabei
unangetastet, und der Server startet nie von allein neu: verlangt ein Paket
einen Neustart, sagt das Protokoll das am Ende.

Darunter steht **Vollständiges Upgrade (dist-upgrade und autoremove)**. Mit
Häkchen läuft `apt dist-upgrade` statt `apt upgrade` — das installiert auch
Pakete, für die Abhängigkeiten wechseln, und kann dabei Pakete entfernen —
und danach `apt autoremove`, das aufräumt, was nichts mehr braucht. Das ist
die gründliche Variante und deshalb bewusst abzuwählen: ohne Häkchen bleibt
die Paketauswahl des Servers unverändert. Die Entscheidung gilt für diesen
einen Durchlauf und wird nicht gespeichert; der Tooltip des Knopfes sagt,
welche der beiden Varianten er startet.

Installieren darf nur, wer darf: der Dienst läuft als root oder darf `sudo`
ohne Passwort benutzen. Fehlt das, bleibt der Knopf inaktiv und die Zeile
darunter nennt den Grund.

**Den Knopf freischalten (für den Systemadministrator).** Mit der
mitgelieferten Unit `deploy/verba.service` ist er ab Werk inaktiv, und das mit
Absicht. Dass Verba *als root installiert* wurde, heißt nicht, dass es als root
*läuft*: `deploy/install.sh` legt den Systembenutzer `verba` an, und drei Zeilen
der Unit verwehren dem Dienst root in jede Richtung — `User=verba`,
`NoNewPrivileges=true` (`sudo` ist setuid, das schaltet es ab) und
`ProtectSystem=full` (`/usr` und `/etc` sind schreibgeschützt, dpkg käme also
auch als root nicht durch).

Zwei Schritte auf dem Server schalten ihn frei. Erstens `sudo` ohne Passwort für
den Dienstbenutzer, eng begrenzt auf `apt-get` und auf `true` — mit `sudo -n
true` prüft Verba die Rechte, ohne etwas zu tun, deshalb muss auch das erlaubt
sein:

```bash
printf 'verba ALL=(root) NOPASSWD: /usr/bin/apt-get, /usr/bin/true, /bin/true\n' \
    | sudo tee /etc/sudoers.d/verba-apt >/dev/null
sudo chmod 440 /etc/sudoers.d/verba-apt
sudo visudo -c
```

Zweitens die beiden Härtungszeilen lockern, die apt im Weg stehen — über `sudo
systemctl edit verba`:

```
[Service]
NoNewPrivileges=false
ProtectSystem=no
```

Nach `sudo systemctl restart verba` ist der Knopf aktiv; die Seite fragt den
Zustand bei jedem Aufruf neu ab. Bleibt er inaktiv, sagt `sudo -u verba sudo -n
true` (Rückgabewert 0?), ob die sudoers-Regel greift, und `systemctl show verba
-p NoNewPrivileges -p ProtectSystem`, ob das Override angekommen ist.

Den Knopf inaktiv zu lassen ist eine gültige Entscheidung: `apt upgrade` über
SSH tut dasselbe, und Verba braucht dafür nicht mehr Rechte als sonst.

## Ersteinrichtung {#first-run}

Die Ersteinrichtung führt in sechs Schritten durch alles, was Verba braucht:

1. **Komponenten installieren** — Verba prüft das System (Python, ffmpeg, GPU,
   KI-Komponenten) und installiert Fehlendes automatisch. Der Fortschritt läuft
   live mit: der Balken zeigt die gesamte Einrichtung, und jede Komponente
   bekommt ihren Haken, sobald sie installiert und geprüft ist — auch die
   optionale semantische Suche, die deshalb jederzeit nachinstallierbar
   bleibt. Während die
   Installation läuft, sind **Weiter**, **Schritt überspringen** und **Später
   einrichten** gesperrt — sie werden wieder nutzbar, sobald die Installation
   fertig ist oder mit einem Fehler endet.
2. **Speicherorte** — das Datenverzeichnis (Datenbank und Protokolle) und der
   Arbeitsbereich, in den Verba die Transkript-Ordner legt (Abschnitt
   „Transkripte"). Ein hier geändertes Datenverzeichnis wird beim nächsten
   Start bezogen — siehe „Einstellungen".
3. **Transkription** — Standard-Modell, Modellverzeichnis, Gerät und
   Aufnahmesprache (Abschnitt „Whisper-Modelle").
4. **Sprachmodell** — optional: aus, lokal oder OpenAI-kompatibler Endpunkt
   (Abschnitt „Sprachmodell (LLM) einrichten"). Wer **Lokal (llama.cpp)**
   wählt, kann llama.cpp gleich hier installieren; ein Protokoll zeigt dabei
   live jeden Schritt.
5. **Suche** — Embedding-Modell für die semantische Suche (Abschnitt „Suche").
6. **Zugang** — optional ein Administratorkonto anlegen und damit die
   Nutzerverwaltung einschalten (Abschnitt „Nutzer & Sichtbarkeit"). Wird der
   Schritt übersprungen, bleibt Verba ungesichert — das ist nur für die
   lokale Nutzung auf diesem Rechner sinnvoll.

Jeder Schritt lässt sich mit **Schritt überspringen** auslassen; dann gilt die
Standardeinstellung, die später jederzeit in den Einstellungen änderbar ist.
**Später einrichten** verlässt die Einrichtung ganz — der Hinweis, dass sie
noch nicht abgeschlossen ist, bleibt dann bestehen. Solange die Ersteinrichtung
läuft, sind die Navigationstabs ausgeblendet; sie erscheinen, sobald du die
Einrichtung abschließt oder verlässt. Die Einrichtung lässt sich später unter
**Einstellungen** erneut aufrufen.

Schlägt eine Installation fehl, bleiben die bereits fertigen Komponenten
erhalten; ein Neustart von Verba und ein erneuter Versuch räumen nur das
tatsächlich beschädigte Paket auf.

## Transkripte {#transcripts}

Jedes Transkript bekommt einen eigenen **Workspace-Ordner** auf der Festplatte mit
`audio/` (importierte Kopien), `transcripts/` (JSON-Transkripte) und `exports/`.
Alle diese Ordner liegen im **Workspace-Verzeichnis** aus den Einstellungen
(Standard: `workspaces` neben der Anwendung bzw. im Datenverzeichnis der
Installation). Dort sind **absolute Pfade** erwünscht, auch auf Netz- oder
Wechsellaufwerken (`M:\Transkripte`); `~` und `%USERPROFILE%` werden aufgelöst,
und ein Pfad mit Anführungszeichen (wie ihn der Windows-Explorer kopiert) wird
akzeptiert. Ein relativer Pfad wird sofort in einen absoluten umgewandelt und
in den Einstellungen so angezeigt.

Änderst du das Verzeichnis später, **wandern alle vorhandenen
Transkript-Ordner mit** — ein Hintergrund-Job verschiebt sie (auf demselben
Laufwerk in Sekunden, laufwerksübergreifend dauert es so lange wie das
Kopieren) und zieht die Verweise in der Datenbank nach. Existiert im
Zielverzeichnis schon ein Ordner mit gleichem Namen, wird der Wechsel abgelehnt
und nichts verschoben; benenne oder verschiebe den fremden Ordner erst
selbst.

- Neues Transkript: **+**-Knopf (unten rechts). Ohne Namenseingabe wird das heutige
  Datum (`jjjjmmtt`) übernommen.
- Beim Anlegen lässt sich ein **Transkripttyp** wählen (Abschnitt
  „Transkripttypen") — er steuert,
  wie die KI-Aufbereitung den Text behandelt. Ohne Typ liefert das Transkript reinen,
  unformatierten Text.
- Transkripte löschen entfernt auf Wunsch auch den Workspace-Ordner.
- Über der Liste steht die **Suchleiste** mit den **Filter-Tags**; sie
  blendet Transkripte aus, die keine passende Datei haben, und die
  Zahlen auf der Karte zählen dann nur noch die passenden Dateien
  (Abschnitt „Suche").

Beim Import liest Verba **Metadaten** automatisch aus: Titel und Datum aus
MP3-Tags sowie aus Dateinamen nach dem Schema `JJJJMMTT_Titel` (z. B.
`20240817_Titel.mp3`). **Das Datum aus dem Dateinamen gilt**: Tags liefern nur
das Datum, das der Name nicht nennt. Sonst würde bei einer m4a/MP4 der
Container-Zeitstempel `creation_time` gewinnen — und der sagt, wann die Datei
zuletzt geschrieben wurde (Kopieren vom Aufnahmegerät, Konvertieren), nicht wann
aufgenommen wurde.

## Transkripttypen {#types}

Sechs Standardtypen werden mitgeliefert: **Lied**, **Interview/Dialog**,
**Rede**,  **Protokoll** (Gesprächsprotokoll mit
Zusammenfassung und To-dos), **Gedicht** und **Rollenspiel**.

Jeder Typ legt eine **Gliederung** fest und trägt **zwei Prompts**, zwischen
denen im Editor ein Dropdown umschaltet.

Die **Gliederung** bestimmt, woraus der PDF-Export aufbaut und wie er ohne KI
gliedert:

- **Absätze** — Fließtext aus dem bereinigten Text (Standard).
- **Strophen** — Zeilenumbrüche bleiben erhalten (Lied, Gedicht).
- **Dialog** — baut auf den Segmenten mit ihren Sprechern auf statt auf dem
  zusammengeführten Text, jeder Beitrag mit Sprechernamen (Interview).
- **Drehbuch** — wie Dialog, Rollennamen zusätzlich in Großbuchstaben
  (Rollenspiel, Theaterstück).

Damit kann auch ein selbst angelegter Typ auf die Sprecher-Segmente
zugreifen — das war vorher fest an die Standardtypen gebunden.

Dazu kommt **Export übernimmt den Text unverändert**, bei jedem Typ außer dem
Protokoll eingeschaltet. Damit gliedert der PDF-Export den aufbereiteten Text
und die Übersetzungen selbst — ohne KI-Schritt. Jeder Satz landet unverändert
und in seiner Reihenfolge im PDF, Absätze bleiben, wo der Text sie setzt, und
es entstehen keine Überschriften, die der Text nicht enthält. Der
Ausgabeformat-Prompt wird dann nicht verwendet.

Ohne diese Option darf die KI den Text **beim Export** nach dem
Ausgabeformat-Prompt umbauen. Das braucht nur ein Typ, der erst im Export aus
seinem Material etwas anderes macht. Wer den Export dabei erwischt, dass er
Sätze weglässt oder umschreibt, schaltet die Option ein. Was die
KI-Aufbereitung mit dem Transkript tut, entscheidet sie nicht.

Das entscheidet die Option darunter: **Aufbereitung schreibt ein eigenes
Dokument**, bei allen Standardtypen außer dem **Protokoll** aus. Ist sie aus,
bereinigt die KI Abschnitt für Abschnitt — Rechtschreibung, Zeichensetzung,
Füllwörter und Falschstarts —, jeder Satz kommt zurück, und der
Bereinigungsprompt beschreibt der KI dabei nur, was für ein Text vor ihr liegt.
Ist sie an, ist der Bereinigungsprompt die **Anweisung** und läuft genau
**einmal über die ganze Aufnahme**: So entsteht ein Protokoll mit einem Titel,
einer Beschlussliste und einer To-do-Liste und nicht je Abschnitt ein eigenes.
Wie Verba dafür die ganze Aufnahme im Blick behält, steht im Abschnitt
„KI-Aufbereitung".

Die beiden Optionen sind **unabhängig**: Ein Typ kann aus der Aufnahme ein
eigenes Dokument schreiben lassen und dieses Dokument trotzdem Wort für Wort
ins PDF bringen — das ist die übliche Wahl, wenn die Aufbereitung arbeiten
soll, der Export aber nichts mehr anfassen darf.

Dazu kommt **Abschnitte nicht über Seiten trennen**. Beim Export eines ganzen
Transkripts folgt sonst eine Datei der anderen auf derselben Seite, und ein
Abschnitt wird dort umgebrochen, wo die Seite zu Ende ist. Mit dieser Option
beginnt der Abschnitt einer Datei auf einer neuen Seite, sobald er nicht mehr
ganz auf die aktuelle passt — gerechnet wird mit allem, was dazugehört:
Kopfzeile, Text und die Übersetzungen, die im selben PDF hinter dem Original
stehen. Passt B also nur zur Hälfte, oder passt B, aber seine Übersetzung
nicht mehr, dann fängt B oben auf der nächsten Seite an. Abschnitte, die
passen, rücken nicht: kurze Aufnahmen stehen weiter mehrere auf einer Seite.
Und ein Abschnitt, der länger als eine Seite ist, bekommt keine leere Seite
davor — er passt nirgends ganz und läuft wie bisher über. Die Option gehört
zum Typ, gilt also nur für die Transkripte, die ihn verwenden, und ist bei
allen Standardtypen aus.

Dazu kommt **Sprecher automatisch erkennen**, bei
**Interview/Dialog**, **Protokoll** und **Rollenspiel** an und bei den
einstimmigen Typen aus. Ist sie an, wird nach der Transkription erkannt, wer
wann spricht, und ein Segment mit einem Sprecherwechsel an dieser Stelle
geteilt — Einzelheiten im Abschnitt „Sprechererkennung".

Die beiden Prompts:

- **Bereinigungsprompt** — sagt der KI, wie das Transkript selbst aufbereitet
  wird (Absätze, Sprecher, Füllwörter, Strophen …).
- **Ausgabeformat-Prompt** — sagt der KI, wie der aufbereitete Text für den
  **PDF-Export** in Blöcke gegliedert wird: Absätze, Überschriften, Strophen,
  Dialogbeiträge, Listen (z. B. Beschlüsse und To-dos) und Trenner. Die
  Standardtypen bringen dafür einen passenden Prompt mit — beim Lied etwa
  Strophenblöcke, beim Protokoll Listen für Beschlüsse und To-dos.

Bleibt der Ausgabeformat-Prompt leer, greift der Standardprompt; er steht dann
als Platzhalter im Feld, und „Standard einsetzen" holt ihn zum Bearbeiten
zurück. Ein **neuer Typ** ist damit schon vorbelegt, sodass er nur noch
angepasst werden muss. Kann die KI die Vorgabe nicht auswerten, fällt der
Export auf die regelbasierte Gliederung zurück — ein PDF entsteht immer.

Typen werden im eigenen Tab **Typen** (Hauptnavigation) verwaltet: die Liste
zur Auswahl und daneben der Editor für Name, Gliederung und Prompts — auf dem
Smartphone nacheinander als Liste und Detailansicht. Der **+**-Knopf legt
einen neuen Typ an; auch Standardtypen lassen sich bearbeiten und löschen.
„Standardtypen wiederherstellen" bringt gelöschte oder veränderte Standards
zurück (beide Prompts).

Wie viel an einem Typ hängt, sagt die Rückfrage vor dem **Löschen** — dort,
wo die Zahl etwas entscheidet: wie viele Transkripte ihn als Vorgabe haben und
wie viele Dateien ihn für sich selbst gewählt haben. Löschen bleibt trotzdem
jederzeit möglich, und es nimmt nichts von der geleisteten Arbeit mit —
bereinigte Texte, Übersetzungen und fertige PDFs bleiben unverändert. Es
ändert nur, wonach sich künftige Läufe richten: Die betroffenen Transkripte
stehen danach ohne Typ da, arbeiten also ohne Bereinigungs- und ohne
Ausgabeformat-Prompt, ohne Sprechererkennung und mit unveränderter Übernahme
in den Export. Die betroffenen Dateien verlieren nur ihre Ausnahme und folgen
wieder dem Typ ihres Transkripts — der ein ganz anderer sein kann. Die Abfrage
vor dem Löschen nennt, was betroffen ist.

### Ein eigener Typ für eine einzelne Datei

Der Typ des Transkripts gilt für alles, was darin liegt — aber ein Transkript
enthält, was aufgenommen wurde, und das ist nicht immer von einer Sorte: die
Lieder einer Probe neben dem Gespräch darüber. Deshalb kann **jede Datei einen
eigenen Typ** bekommen, der dann für sie gilt.

In der Dateiliste zeigt ein **Chip** neben Sprache und Dauer, mit welchem Typ
die Datei aufbereitet wird. Er ist umrandet und kursiv, solange die Datei dem
Transkript folgt, und gefüllt, sobald sie einen eigenen Typ nennt. Ein Klick
öffnet die Auswahl: **Vorgabe des Transkripts** stellt sie wieder unter den
globalen Typ, jeder andere Eintrag setzt ihren eigenen.

Der Typ der Datei entscheidet danach alles, was der Typ entscheidet: den
Bereinigungsprompt der KI-Aufbereitung und wie er läuft, ob der Export den
Text unverändert übernimmt, die Gliederung des PDF-Exports und den
Seitenumbruch im Sammel-Export.
Ein Sammel-PDF kann so ein Lied in Strophen und ein Interview mit Sprechern
enthalten — jede Datei in ihrer eigenen Form. In der Suche filtert der
Typfilter nach dem Typ, der für die Datei gilt.

In der **Transkript-Übersicht** stehen alle Typen eines Transkripts
nebeneinander: der Typ des Transkripts gefüllt, dahinter umrandet die Typen,
die einzelne Dateien für sich festgelegt haben. Wird ein Typ gelöscht, fallen
die Dateien, die ihn nannten, wieder auf den Typ des Transkripts zurück.

## Audio importieren {#import}

Die Aktionskarte im Transkript gliedert den Ablauf in drei Reiter:
**1. Audio importieren → 2. Transkribieren & aufbereiten → 3. Exportieren.**
Ein Tipp auf einen Reiter zeigt genau die Aktionen dieses Schritts; sobald
Dateien vorhanden sind, ist Schritt 2 vorausgewählt.

Drei Wege, alle gleichwertig:

1. **Hochladen** — Dateiauswahl über den Knopf „Dateien hochladen"
2. **Vom Server importieren** — Ordner des Rechners/Servers durchsuchen;
   ein ganzer Ordner importiert alle enthaltenen Audiodateien (auch verschachtelt)
3. **Drag & Drop** — Dateien oder ganze Ordner in den gestrichelten Bereich
   im Schritt „Audio importieren" ziehen; nur dort nimmt Verba Dateien an

Unterstützte Formate: mp3, wav, m4a, flac, ogg, opus, aac, wma, webm, mp4.
Importieren kopiert immer — die Originaldateien bleiben unangetastet.

Beim Hochladen (auch per Drag & Drop) zeigt eine Fortschrittskarte, welche
Datei gerade übertragen wird („Datei 2 von 7“), wie weit die gesamte
Auswahl gediehen ist und wann der Server die Datei speichert.

**Jede Datei ist eine Karte.** Die Dateiliste besteht aus Karten. Oben die
Zeile mit dem Auswahlkästchen, dem Dateinamen und — ganz rechts — dem
Drei-Punkte-Menü; darunter die Zeile mit Sprache und Dauer links und den vier
runden Schritt-Symbolen rechts am Kartenrand. Dass die Symbole eine Zeile
tiefer stehen, hat einen Grund: in der Ecke über ihnen kommt und geht der
Stopp-Knopf, und die Symbole sollen dabei nicht hin- und herspringen.
**Ein Klick auf die Karte öffnet den Editor**; alles andere auf der Karte
(Kästchen, Sprachchip, Stopp-Knopf, Menü) tut nur das, was es sagt. Die
**rechte Maustaste** irgendwo auf der Karte öffnet dasselbe Menü dort, wo der
Zeiger steht — in einer langen Liste ist das ein gutes Stück näher als die
Ecke.

**Mehrere Dateien auf einmal.** Jede Karte trägt links oben ein
Kästchen, die Zeile *Alle auswählen* über der Liste wählt alle aus. Sobald etwas
ausgewählt ist, erscheint über der Liste eine Leiste mit der Anzahl und drei
Aktionen für genau diese Auswahl: **Transkribieren**, **Als PDF exportieren**
(ein einziges PDF, in dem jede ausgewählte Datei ein Abschnitt ist — wie der
Export des ganzen Transkripts, nur ohne die nicht ausgewählten Dateien; Dateien
ohne Transkript werden übersprungen und die Leiste sagt wie viele) und
**Löschen**. Die Auswahl bleibt erhalten, während
Aufträge laufen und die Karten sich aktualisieren.

**Die vier Schritt-Symbole.** Rechts auf jeder Karte stehen immer vier runde
Symbole — **Transkription**, **Suchindex**, **Aufbereitung**, **Übersetzung**
— auch dann, wenn ein Schritt noch nicht gelaufen ist. Genau das ist der
Punkt: die Karte sagt ebenso deutlich, was noch fehlt, wie das, was fertig
ist. Sie stehen in der Reihenfolge, in der Verba sie ausführt: der Index wird
direkt nach der Transkription geschrieben, noch vor den KI-Schritten.

| Aussehen | Bedeutung |
| --- | --- |
| ausgegraut | noch nicht ausgeführt |
| grauer Ring, pulsierend | wartet in der Warteschlange |
| Ring füllt sich blau | läuft gerade — der gefüllte Anteil ist der Fortschritt |
| grün | abgeschlossen |
| rot | fehlgeschlagen (der Grund steht als Text auf der Karte) |

Der Text steht im **Tooltip**: darauf zeigen (oder auf dem Handy antippen)
nennt den Schritt und, wenn er läuft, Prozent und Teilschritt —
z. B. `Aufbereitung — 40 % · Bereinigung 2/5` oder
`Transkription — wartet (Position 3)`.

Das zweite Symbol, die **Lupe**, ist der Suchindex. Ihn baut Verba selbst —
nach der Transkription und nach jeder Änderung am Text —, hier ist also
nichts zu starten. Grau heißt: diese Datei ist über **Suche** noch nicht zu
finden; grün: sie ist es.

**Die Aktionen stehen im Drei-Punkte-Menü** rechts auf der Karte — und im
Menü der rechten Maustaste, das dieselbe Liste zeigt —, jede mit
Symbol und Text: *Transkribieren*, *KI-Aufbereitung*,
*Im Editor öffnen*, *Als PDF exportieren*, *Löschen*. Läuft ein Schritt, steht
daneben ein **Stopp-Knopf** direkt auf der Karte — abbrechen ist das eine,
was dann dringend ist.

## Transkribieren {#transcribe}

- **Einzelne Datei:** *Transkribieren* im Drei-Punkte-Menü der Karte — bei
  einer bereits fertigen Datei ist das der zweite Lauf, der ihre Segmente
  ersetzt
- **Alles:** „Alle transkribieren" in Schritt 2 der Aktionskarte — der Knopf
  nimmt sich die noch offenen Dateien. Sind schon alle transkribiert, bietet er
  einen zweiten Lauf über die ganze Liste an und fragt vorher nach, denn dabei
  werden die vorhandenen Segmente ersetzt, auch von Hand geänderte. Dieselbe
  Rückfrage kommt, wenn eine Auswahl fertige Dateien enthält.
- **Erweitert (aufklappbar):** Whisper-Modell und Aufnahmesprache nur für diesen
  Lauf ändern — die gespeicherten Einstellungen bleiben unberührt
- Fortschritt erscheint live im Schritt-Symbol der Karte; laufende Aufträge
  sind über den Stopp-Knopf der Karte abbrechbar
- **Woher die Sprache kommt** — in dieser Reihenfolge, die erste Angabe
  gewinnt: die Sprache unter *Erweitert* für diesen einen Lauf, dann die Sprache
  der Datei (aus dem Dateinamen, im Editor änderbar), dann die Sprache aus den
  Einstellungen. Erst wenn keine davon etwas sagt, erkennt Whisper die Sprache
  selbst. Eine angegebene Sprache wird von der Erkennung auch **nicht mehr
  überschrieben**; ohne Angabe trägt die erkannte Sprache sich in die Datei ein.
- **Die Sprache steht als Chip** — mit der Fahne ihres Landes, dem Kürzel und
  dem vollen Namen im Tooltip; steht keine Sprache fest, heißt der Chip „auto".
  Ein Klick öffnet die Sprachauswahl mit einem Filterfeld: tippen genügt, die
  Eingabetaste nimmt den ersten Treffer. So steht die Sprache auf der Karte
  der Datei, unter der Wellenform im Editor und in der
  Werkzeugzeile des Arbeitsbereichs für die Übersetzung. Zeichnet das Betriebssystem keine Fahnen — Windows tut es nicht —,
  steht das Länderkürzel im Fahnenkasten; eine Sprache ohne ein einzelnes Land
  (Katalanisch, Baskisch, Latein …) bekommt eine Weltkugel.
- Tipp: Die Aufnahmesprache fest anzugeben (statt automatischer Erkennung)
  verbessert das Ergebnis deutlich — und verhindert, dass eine falsch erkannte
  Sprache sich durch Bereinigung und Übersetzung fortsetzt

**Wo der Fortschritt zu sehen ist.** Jeder Schritt meldet, an welcher Datei er
arbeitet und wie weit er ist:

- **Auf der Karte der Datei** (Transkript-Ansicht): im Schritt-Symbol, dessen
  Ring sich füllt, mit dem Text im Tooltip — z. B.
  `Transkription — 40 % · 01:23` beim Transkribieren (Prozent = Position in
  der Aufnahme), `Aufbereitung — 40 % · Bereinigung 2/5`,
  `Übersetzung — 70 % · Übersetzung 1/3` und
  `Transkription — wartet (Position 3)` beim Warten. Auch „Alle
  transkribieren" und „KI-Aufbereitung (alle)" legen einen Auftrag **pro
  Datei** an — jede Karte zeigt also ihren eigenen Fortschritt.
- **Oben in der Kopfzeile**: eine Zusammenfassung, die auch beim Wechsel der
  Ansicht mitläuft — `KI-Aufbereitung — lied.mp3: Bereinigung 2/5 · 40 %`.
  Laufen zwei Aufträge parallel (Transkription und Aufbereitung), stehen beide
  dort, weitere als `+2 weitere`.
- **In der Transkript-Liste**: ein Hinweis `3 aktiv` am Transkript, solange
  dort etwas läuft.
- **Als eigene Karte**: Aufträge, die zu keiner einzelnen Datei gehören —
  PDF-Export eines ganzen Transkripts, Neuaufbau des Suchindex
  (Einstellungen → Suche), Verschieben der Arbeitsbereiche
  (Einstellungen → Speicherorte).
- **Im Editor**: eigene Balken für die Transkription der offenen Datei
  (ganze Datei wie Auswahl) und für ihre KI-Aufbereitung.

**Warteschlange:** Alle Aufträge laufen über eine zentrale Warteschlange, damit
die Hardware nie überlastet wird — auch wenn mehrere Personen gleichzeitig
arbeiten. Wartende Dateien zeigen ihre Position an; kleine Aufträge (Auswahl
transkribieren, Audio-Schnitt) werden bevorzugt eingeschoben, und die
Reihenfolge bleibt fair pro Nutzer.

## Sprechererkennung {#speakers}

Whisper hört Wörter, keine Personen. Es setzt eine Segmentgrenze, wo eine
Sprechpause ist — und in einem Gespräch fällt die Pause regelmäßig **nicht**
mit dem Sprecherwechsel zusammen. Ein Segment enthält dann das Ende des einen
Satzes und den Anfang der Antwort, und das Transkript liest sich wie eine
einzige Stimme, obwohl zwei geredet haben.

Die Sprechererkennung ist der zweite Durchgang, der das auseinandernimmt:

- Jedes Segment bekommt seinen Sprecher — **Sprecher 1**, **Sprecher 2**, …,
  durchnummeriert danach, wer zuerst spricht.
- **Ein Segment, in dem der Sprecher wechselt, wird an dieser Stelle geteilt.**
  Aus einem Segment mit zwei Stimmen werden zwei Segmente mit je einer.

Die Namen sind Platzhalter: Die Erkennung kann hören, dass zwei verschiedene
Personen reden, aber nicht, wie sie heißen. Wer sie umbenennt, wird gefragt, ob
die anderen Segmente derselben Person mitkommen sollen — einmal antworten
statt zweihundert Zeilen von Hand ändern.

### Wo sie eingeschaltet wird

Ob die Erkennung nach jeder Transkription automatisch läuft, entscheidet der
**Transkripttyp** (Abschnitt „Transkripttypen") mit dem Schalter **Sprecher
automatisch erkennen**. Bei **Interview/Dialog**, **Protokoll** und
**Rollenspiel** ist er an, bei **Lied**, **Gedicht** und **Rede** aus: Bei
einer einzelnen Stimme wäre jeder erkannte „zweite Sprecher" ein Fehler.

Unabhängig davon startet im **Editor** der Knopf **Sprecher erkennen** die
Erkennung für die geöffnete Aufnahme — auch bei einem Typ, der sie nicht
automatisch vorsieht. Das ist der Weg für die eine Aufnahme, die sich als
Gespräch entpuppt.

### Anzahl Sprecher

Wie viele Personen zu hören sind, ermittelt die Erkennung immer selbst — die
Zahl wird nirgends angegeben. Was sich daran drehen lässt, ist die
**Trennschärfe** in den Einstellungen: Sie sagt, wie verschieden zwei Stimmen
klingen müssen, um als zwei Personen zu gelten. Werden zwei ähnliche Stimmen
zu einer zusammengefasst, hilft ein niedrigerer Wert; entstehen Sprecher, die
es nicht gibt, ein höherer.

### Einrichten

Die Erkennung braucht eine eigene Komponente und zwei Modelldateien
(zusammen etwa 35 MB), beides in **Einstellungen → Transkription →
Sprechererkennung**:

- **Zuerst die Komponente**, dann die Modelle. Sie wird bei der
  Ersteinrichtung mitinstalliert; fehlt sie, sagt die Seite es und nennt das
  fehlende Paket, und ein Knopf daneben installiert sie an Ort und Stelle —
  der Fortschritt steht darunter. Erst danach helfen die Modelle: Sie lassen
  sich zwar auch vorher laden, aber ohne die Komponente verweigert der Knopf
  im Editor, obwohl bei den Modellen „installiert“ steht.
- Das **Segmentierungsmodell** findet die Sprechabschnitte und ist ohne
  Alternative. Das **Sprechermodell** erkennt die Stimmen wieder; hier ist die
  Größe eine Wahl: Das Standardmodell reicht für deutlich verschiedene
  Stimmen, die größeren helfen bei ähnlichen Stimmen, vielen Sprechern oder
  schlechter Aufnahmequalität. Die Sprache der Aufnahme spielt keine Rolle —
  eine Stimme ist eine Stimme.

Gerechnet wird auf dem Prozessor, ohne Grafikkarte, ohne Konto und ohne
Internet, sobald die Modelle geladen sind. Eine Stunde Aufnahme dauert je nach
Rechner wenige Minuten.

### Wann der Schnitt genau sitzt — und wann er geschätzt ist

Läuft die Erkennung nach einer Transkription, hat Whisper dabei zusätzlich
festgehalten, **wann jedes Wort gesagt wurde**. Der Schnitt fällt dann genau
zwischen zwei Wörter, und kein Zeichen geht verloren.

Für ein Transkript, das ohne diese Zeiten entstanden ist — eine alte Aufnahme,
oder eines, dessen Text von Hand geändert wurde — wird die Schnittstelle im
Text **geschätzt**: aus dem Anteil der Zeit, der bis zum Sprecherwechsel
vergangen ist, und dann auf das nächste Satzende verschoben. Bei einem
Sprecherwechsel am Satzende — dem Normalfall im Gespräch — trifft das genau;
bei einem Wechsel mitten im Satz kann ein Halbsatz auf der falschen Seite
landen. Wer es genau braucht, transkribiert die Datei neu und lässt die
Erkennung danach laufen.

Zu kurze Wechsel werden bewusst ignoriert: Ein einzelnes Wort, das der
Erkennung nach von der anderen Person kommt, mitten in einem Satz derselben
Stimme, ist ein Wackler der Erkennung und kein Sprecherwechsel — dafür wird
kein Satz zerschnitten.

### Was danach damit passiert

- Die **Gliederungen** *Dialog* und *Drehbuch* bauen das PDF aus genau diesen
  Segmenten samt Sprechernamen auf (Abschnitt „PDF-Export").
- Die **Suche** kann auf einen Sprecher eingeschränkt werden
  (Abschnitt „Suche").
- Die **KI-Aufbereitung** und der Suchindex warten auf die Erkennung: Sie lesen
  die Segmente, die sie gerade umschreibt.

## KI-Aufbereitung (Bereinigung & Übersetzung) {#ai}

Sobald ein Sprachmodell konfiguriert ist (Abschnitt „Sprachmodell (LLM)
einrichten"), erscheint bei
transkribierten Dateien im Drei-Punkte-Menü der Karte der Eintrag
**KI-Aufbereitung** und in Schritt 2 der Aktionskarte der Knopf
**KI-Aufbereitung (alle)**:

- **Bereinigen** entfernt Füllwörter und Falschstarts, korrigiert Zeichensetzung
  und offensichtliche Hörfehler — der Transkripttyp fließt als Kontext ein, und
  jeder Satz kommt zurück. Aus der Aufnahme etwas anderes macht erst ein Typ mit
  **Aufbereitung schreibt ein eigenes Dokument** (das „Protokoll" etwa eine
  Zusammenfassung mit Beschlüssen und To-do-Liste)
- **Übersetzen** überträgt den bereinigten Text (oder das Roh-Transkript) in
  nahezu jede Sprache — zur Auswahl stehen alle rund 100 Sprachen, die auch
  Whisper kennt. Die Übersetzung übernimmt dabei **Sprachebene und Fachgebiet
  des Originals**: Eine Predigt, eine Offenbarung oder ein liturgischer Text
  kommt in der gewachsenen biblischen Sprache der Zielsprache zurück
  („so spricht der Heilige Geist", nicht „so sagt der Heilige Geist";
  „wandle vor Gott", nicht „geh vor Gott"), ein Fachtext in der Terminologie
  seines Gebiets — nicht in Alltagssprache. Wie beim Bereinigen fließt auch
  hier der **Transkripttyp als Kontext** ein: Was im Prompt des Typs über die
  Art des Textes steht, steuert die Wortwahl der Übersetzung mit
- Lange Aufnahmen werden automatisch in Abschnitte entlang der Segmentgrenzen
  zerlegt (mit Überlappung), damit auch lokale Modelle mit kleinem Kontext
  sauber arbeiten — eine Zwei-Stunden-Aufnahme sind rund 17 Anfragen, deren
  Ergebnisse Verba wieder zusammensetzt
- **Gekürzt wird nichts.** Verba gibt dem Modell keine Obergrenze für die
  Antwortlänge mit; es antwortet, soweit sein Kontextfenster reicht. Bricht eine
  Antwort trotzdem mitten im Text ab, halbiert Verba den Abschnitt und fragt
  erneut, statt ein verkürztes Transkript zu speichern. Erst wenn selbst ein
  kurzer Abschnitt nicht mehr passt, endet der Schritt mit einem Fehler
- Ergebnisse erscheinen als Reiter im KI-Dialog und im Editor und werden
  zusätzlich als Markdown-Dateien im Workspace unter `transcripts/` abgelegt

**Der ganze Text im Blick.** Bevor ein Schritt läuft, liest Verba die Aufnahme
einmal im Überblick: jeder Abschnitt wird zu einer kurzen Fassung verdichtet
(Thema, Namen und Schreibweisen, Beschlüsse, Aufgaben, wörtliche Zitate), und
aus diesen Fassungen entsteht ein Bild der **gesamten** Aufnahme — Titel,
Zusammenfassung, Themenfolge. Sind es mehr Fassungen, als in eine Anfrage
passen, werden benachbarte weiter verdichtet, bis alles hineinpasst; keine
Anfrage läuft dabei über das Kontextfenster des Modells. Dieser Überblick hat
zwei Aufgaben:

- Beim **Bereinigen und Übersetzen** dient er als Orientierung: Namen,
  Fachbegriffe und Schreibweisen bleiben über Abschnittsgrenzen hinweg gleich.
  Der Text selbst wird weiter Abschnitt für Abschnitt bearbeitet — es soll ja
  jeder Satz zurückkommen. Dem Modell werden dabei **nur Titel und
  Schreibweisen** gezeigt, nicht die Zusammenfassung: Im Eingang eines
  Schritts, der jeden Satz zurückgeben muss, soll nichts stehen, was wie eine
  Kurzfassung des Textes aussieht. Fasst ein Modell einen Abschnitt trotzdem
  zusammen, erkennt Verba das daran, wie wenig vom Abschnitt übrig ist, fragt
  denselben Abschnitt noch einmal ganz ohne Orientierung — und bricht den
  Schritt mit einer Meldung ab, statt eine gekürzte Fassung zu speichern
- Bei Transkripttypen, die aus dem Material **etwas anderes machen** (Typ mit
  „Aufbereitung schreibt ein eigenes Dokument", z. B. „Protokoll"), läuft der
  Prompt des Typs
  **einmal über die ganze Aufnahme** statt einmal pro Abschnitt. So entsteht
  ein Protokoll mit einem Titel, einer Beschlussliste und einer To-do-Liste —
  und nicht je Abschnitt ein eigenes Protokoll mit eigenem Titel

Der Überblick wird je Datei einmal gebildet und von allen Schritten
mitbenutzt (Bereinigung, Übersetzung, PDF-Export). Wird das Transkript im
Editor geändert, liest Verba beim nächsten Schritt neu.

**Titel aus der Aufnahme.** Den Titel, den Verba dabei über die ganze Aufnahme
bildet, bekommen Dateien, deren Name selbst keinen Titel nennt
(`besprechung.m4a`, `REC_0042.wav`) oder nur ein Datum (`20260304.m4a`) —
als Titel und als Kopfzeilen-Titel für
den PDF-Export. Ein Titel aus dem Dateinamen-Schema, aus einem Audio-Tag oder
eine von Hand geänderte Kopfzeile bleibt unangetastet.

**Was gerade läuft.** Der Dialog schließt sich beim Start — der Fortschritt steht
danach in der Dateizeile und nennt den Schritt (z. B. „KI-Aufbereitung ·
Überblick 2/5", danach „Bereinigung 2/5"). Abgeschlossene Schritte markiert die Zeile mit **bereinigt**
bzw. **übersetzt**; daran ist zu sehen, ob eine Datei die Aufbereitung schon
hinter sich hat. Ein zweiter Klick stellt denselben Schritt nicht doppelt in die
Warteschlange; bei Übersetzungen zählt dabei die Sprache — eine zweite
Zielsprache bekommt ihren eigenen Lauf, und eine Übersetzung startet auch dann,
wenn die Bereinigung derselben Datei gerade noch läuft. Schlägt ein Schritt fehl, erscheint der Grund als Meldung und
bleibt in der Dateizeile stehen — ein leeres Ergebnis wird nie gespeichert, denn
sonst wäre auch jedes daraus gebaute PDF leer. Die Symbole der Dateizeile stehen
in der Reihenfolge des Ablaufs: transkribieren → KI-Aufbereitung → Editor
(Gegenprüfung) → PDF.

**Vollautomatik:** **„Automatisch aufbereiten"** ist in der Transkript-Ansicht
bei jedem neuen Projekt bereits eingeschaltet (optional mit Zielsprache);
ein Klick schaltet es wieder ab. Dann läuft nach jeder abgeschlossenen
Transkription die Bereinigung — und auf Wunsch die Übersetzung — von selbst an,
ganz ohne weiteren Klick. Manuelles Anstoßen einzelner Schritte bleibt daneben
jederzeit möglich.

**Ablaufplanung:** Läuft das LLM auf einem anderen Rechner (externe API), werden
Transkription und KI-Aufbereitung parallel ausgeführt. Läuft es lokal auf
demselben System, arbeitet Verba phasenweise: erst alle Transkriptionen, dann —
nach einmaligem Modellwechsel — alle KI-Aufbereitungen. So teilen sich Whisper
und LLM den Speicher, ohne sich gegenseitig auszubremsen.

## Editor & Timeline {#editor}

Aktionen erscheinen als Symbole mit Tooltip (Maus darüber halten zeigt die
Beschreibung). Das Stift-Symbol („Im Editor öffnen") bei einer fertig
transkribierten Datei öffnet den Editor — einen
**Arbeitsbereich** für Audio, Transkript und KI-Texte:

- **Wellenform** mit Abspielen/Pause; Klick auf einen Segment-Zeitstempel springt
  im Audio dorthin; beim Abspielen wird das aktive Segment hervorgehoben — die
  Liste scrollt dabei nicht mit, sie bleibt stehen, wo man sie gelassen hat.
  Nur ein Treffer aus der Suche wird beim Öffnen einmal in den sichtbaren
  Bereich geholt.
- **Drei Bereiche** unter der Timeline: *Segmente* (Originaltranskript),
  *Bereinigt* und *Übersetzung* — alle direkt editierbar mit automatischem
  Speichern. Auf großen Bildschirmen stehen die Bereiche **nebeneinander** wie
  in einer Desktop-Anwendung und lassen sich einzeln zu- und abschalten; auf dem
  Smartphone schalten dieselben Reiter zwischen den Ansichten um — der volle
  Funktionsumfang bleibt erhalten.
- **Welcher Text am Ende zählt**, steht als Hinweis über den Bereichen: Solange
  keine Bereinigung existiert, entstehen Übersetzung und PDF direkt aus den
  Segmenten. Sobald es eine Bereinigung gibt, ist sie die Grundlage für beides —
  spätere Änderungen an den Segmenten wirken erst, wenn die Bereinigung neu
  erzeugt wird. Ausnahme sind Layouts mit Sprechern (*Dialog*, *Drehbuch*): dort
  baut das PDF immer auf den Segmenten samt Sprecher auf, die Bereinigung dient
  dann nur als Grundlage der Übersetzung.
- **Segmente und KI-Text scrollen gemeinsam** und sind gleich hoch, sodass sich
  eine Passage neben ihrer bereinigten oder übersetzten Fassung lesen lässt. Die
  Zuordnung ist proportional — der bereinigte Text ist ein Fließtext, kein Block
  je Segment.
- Die **Wellenform bleibt beim Scrollen oben stehen** (ab Tablet-Breite), damit
  Abspielen und Auswahl immer erreichbar bleiben.
- **KI-Texte direkt aus dem Editor**: Fehlt ein Text, erstellen ihn
  „Bereinigung erstellen" bzw. „Übersetzung erstellen" (mit Sprachwahl);
  existiert er schon, erzeugt **„Neu erzeugen"** ihn neu und ersetzt ihn.
  Fortschritt und Fehler stehen unter den Bereichen — schlägt der Schritt fehl,
  bleibt der Grund stehen, statt dass scheinbar nichts passiert.
- Der Sprach-Chip der Übersetzung steht oben in der Werkzeugzeile des
  Arbeitsbereichs — neben der Rechtschreibprüfung, zusammen mit dem
  Papierkorb — und erscheint nur, solange die Übersetzung geöffnet ist. Er
  öffnet eine Auswahl, in der die Sprachen in **„Bereits übersetzt"** und
  **„Noch nicht übersetzt"** gruppiert sind; das Umschalten zeigt sofort die
  jeweilige Fassung.
- **Übersetzung löschen**: Neben dem Sprach-Chip entfernt das Papierkorb-Symbol
  die angezeigte Übersetzung nach einer Rückfrage endgültig — samt ihrer Datei im
  Arbeitsordner. Die Sprache steht danach wieder unter „Noch nicht übersetzt",
  das PDF bietet sie nicht mehr an, und die Markierung *übersetzt* verschwindet
  aus der Dateizeile. Wer das Textfeld nur leert, erreicht dasselbe für die
  Markierung und den Export; der leere Eintrag selbst bleibt bis zum Löschen.
- **Datei wechseln und exportieren ohne Umweg**: Oben listet eine Auswahlliste
  alle Dateien desselben Transkripts und zeigt die geöffnete als ausgewählt an —
  ein Griff genügt, um zu einer anderen zu wechseln; daneben startet das
  PDF-Symbol den **Export** direkt aus dem Editor. Ist das PDF fertig, lädt der
  Browser es sofort herunter — im Editor gibt es keine Liste der Exporte, aus
  der man es sonst holen müsste. Es liegt trotzdem wie immer im Ordner
  `exports/` und im Abschnitt **Exporte (PDF)** des Transkripts.
- **Sprecher erkennen**: Der Knopf mit den zwei Personen unter der Wellenform
  startet die Sprechererkennung für diese Aufnahme — auch dann, wenn ihr Typ
  sie nicht automatisch vorsieht. Wie viele Personen reden, wird dabei selbst
  ermittelt. Vorhandene Sprechernamen werden ersetzt, danach wird gefragt.
  Abschnitt „Sprechererkennung".
- **Text und Sprecher** direkt in den Segmentzeilen bearbeiten — Änderungen werden
  automatisch gespeichert („Gespeichert"-Anzeige), **Rückgängig** hebt die letzten
  Änderungen schrittweise auf, **Wiederherstellen** holt sie zurück. Beides geht
  auch über die Tastatur: **Strg+Z** und **Strg+Y** (oder Strg+Umschalt+Z). Solange
  noch nichts gespeichert ist, greift das gewohnte Rückgängig des Browsers im
  Feld selbst; danach übernehmen die Knöpfe. Sie reichen über die Segmente
  hinaus und nehmen auch Änderungen am bereinigten Text und an einer Übersetzung
  zurück — eingefügte Passagen eingeschlossen. Die Liste der Schritte ist
  begrenzt: sehr viele oder sehr große Änderungen lassen die ältesten
  herausfallen.
- **Rechtschreibprüfung**: Segmente, bereinigter Text und Übersetzung werden von
  der Rechtschreibprüfung des Browsers geprüft — jeder Text **in seiner eigenen
  Sprache**: Segmente und Bereinigung in der Sprache der Transkription, jede
  Übersetzung in ihrer Zielsprache. Sprechernamen bleiben ausgenommen, sonst
  wäre jeder Name markiert. Das Symbol oben im Arbeitsbereich schaltet die
  Prüfung ab und wieder an; die Entscheidung bleibt im Browser gespeichert.
  Markiert wird nur, wofür der Browser ein Wörterbuch hat — fehlt es für eine
  Sprache, muss es in den Browser-Einstellungen ergänzt werden (Chrome/Edge:
  Sprachen → Rechtschreibprüfung).
- **Sprache der Aufnahme**: Unter der Wellenform steht als Chip, in welcher
  Sprache die Datei gesprochen ist. Whisper erkennt die Sprache sonst selbst — und liegt
  dabei durchaus falsch; danach läuft die ganze Kette in der falschen Sprache:
  Transkript, Bereinigung, und eine „Übersetzung", die am Ende unter einer
  Sprache steht, in der sie gar nicht ist. Hier gesetzt, gilt die Sprache für
  **jede weitere Transkription dieser Datei** — für die ganze Datei wie für eine
  Auswahl — und wird von der Erkennung nicht mehr überschrieben. „Automatisch
  erkennen" gibt die Entscheidung wieder an Whisper zurück. Vorbelegt ist die
  Sprache aus dem Dateinamen (`20260731_ru_de_…` heißt Russisch).
  Zusammen mit der Rechtschreibprüfung heißt das: Nach dem Umstellen prüft der
  Browser Segmente und bereinigten Text sofort in der neuen Sprache.
- **Ganze Datei neu transkribieren** — die Schaltfläche mit der Wellenform,
  aus der Textzeilen werden, ohne Auswahl bedienbar: Die Datei wird komplett neu erkannt und **alle
  Segmente werden ersetzt**, samt eigener Änderungen an Text und Sprechern
  (deshalb die Rückfrage). Das ist der Weg, nachdem die Sprache oder das Modell
  korrigiert wurde. Bereinigung und Übersetzungen bleiben stehen, bis sie über
  „Neu erzeugen" neu erstellt werden. Der Fortschritt läuft unter der
  Wellenform.
- **Auswahl** durch Ziehen auf der Wellenform. Es lassen sich **mehrere
  Abschnitte** auswählen:
  - **Shift+Ziehen** nimmt einen weiteren Abschnitt zur Auswahl hinzu; ein Ziehen
    ohne Shift beginnt eine neue Auswahl.
  - Die **rechte Maustaste** öffnet dort, wo der Zeiger steht, ein Menü mit
    genau den Aktionen, die die Werkzeugleiste gerade anbietet. Sind mehrere
    Abschnitte ausgewählt, kommen zwei dazu, die nur für den Abschnitt unter
    dem Zeiger gelten: ihn allein abspielen und *Diesen Abschnitt abwählen*.
    Das Kreuz hebt die ganze Auswahl auf.
  - Überlappende Abschnitte werden zu einem zusammengefasst — man kann also
    dazuziehen, ohne auf Lücken zu achten. Unter der Wellenform steht, wie viele
    Abschnitte ausgewählt sind und wie viel Zeit sie zusammen ausmachen.
- **Abspielen spielt die Auswahl** — und nur sie: von der ersten Auswahl an, die
  Lücken dazwischen werden übersprungen, und am Ende der letzten hält es an. Ein
  **Klick auf einen ausgewählten Abschnitt** spielt genau diesen. Ohne Auswahl
  läuft die ganze Datei, und sind Schnitte vorgemerkt (siehe unten), lässt sich
  so vorher anhören, wie sie klingen wird.
- Mit einer Auswahl:
  - **Auswahl transkribieren** — nur die ausgewählten Abschnitte werden erkannt,
    und das Ergebnis ist **reiner Text**: eine Liste unter den Schaltflächen, ein
    Eintrag je Abschnitt, in der Reihenfolge der Aufnahme und mit ihrer
    Anfangszeit. Bei einem einzigen Abschnitt geht der Text zugleich in die
    Zwischenablage; erlaubt der Browser das nicht von allein (er verlangt dafür
    meist einen Klick), genügen die Schaltflächen *Kopieren* je Eintrag oder
    *Alles kopieren* oben. **Es entstehen dabei keine Segmente** — die
    vorhandenen bleiben unangetastet. So lässt sich nachhören, was an einer
    Stelle tatsächlich gesagt wurde, ohne die eigene Korrektur zu
    überschreiben; für das Ersetzen der Segmente ist „Ganze Datei neu
    transkribieren" da. Soll ein erkannter Text dann doch stehen bleiben, legt
    das **Plus** in seiner Zeile ihn als neues Segment für genau diesen
    Abschnitt an. Die Anfangszeit in der Zeile spielt den Abschnitt noch einmal.
  - **Leere Segmente für die Auswahl anlegen** — die Schaltfläche mit dem Plus:
    Für jeden ausgewählten Abschnitt entsteht ein Segment ohne Text, in das
    sofort geschrieben werden kann; der Schreibcursor landet im ersten davon.
    Gedacht für Stellen, die die Erkennung übersprungen hat. Die Segmente reihen
    sich nach ihrer Anfangszeit an der richtigen Stelle in die Liste ein, nicht
    an deren Ende.

**Tastenkürzel.** Jede dieser Schaltflächen hat eine Taste, und die Taste
steht in ihrem Tooltip. Sie gelten, solange der Schreibcursor nicht in einem
Textfeld steht — beim Tippen gehört jede Taste dem Text — und sie tun genau
das, was die Schaltfläche gerade tut: Was ausgegraut ist, reagiert auch auf
die Taste nicht.

| Taste | Aktion |
| --- | --- |
| Leertaste | Abspielen / Pause |
| `R` | Ganze Datei neu transkribieren |
| `T` | Auswahl transkribieren |
| `N` | Leere Segmente für die Auswahl anlegen |
| `K` | Auf Auswahl kürzen (vormerken) |
| `X` | Auswahl entfernen (vormerken) |
| `Z` | Schritt zurück (letzte Vormerkung) |
| `Esc` | Auswahl aufheben |

**Schneiden — wie in einem Audio-Editor.** Die Aufnahme selbst wird geändert,
und zwar die geöffnete Datei: Es entsteht **keine zweite Datei** je Schnitt.
Damit das nicht überraschend passiert, werden Schnitte erst **vorgemerkt** und
dann in einem Durchgang übernommen:

- **Auf Auswahl kürzen** behält nur die ausgewählten Abschnitte, **Auswahl
  entfernen** nimmt sie heraus. Beides ändert zunächst nichts an der Datei — es
  merkt den Schnitt vor. Was wegfallen würde, ist auf der Wellenform **rot
  markiert** und weiterhin hörbar.
- Beides lässt sich mehrfach und beliebig kombinieren; jeder Schritt rechnet mit
  dem, was der vorige übrig gelassen hat. Über der Segmentliste steht die Bilanz:
  wie viele Schnitte vorgemerkt sind, wie viel wegfällt und wie lang die Aufnahme
  danach ist.
- **Schritt zurück** nimmt den letzten Schnitt wieder heraus, **Verwerfen** alle.
  Solange nichts übernommen ist, ist die Datei unberührt — auch nach einem
  versehentlichen Neuladen der Seite bleiben die Vormerkungen erhalten.
- **Übernehmen** schreibt sie nach einer Rückfrage in einem einzigen
  ffmpeg-Durchgang in die Datei. Die **Segmente rücken mit**: ihre Zeitstempel
  werden umgerechnet, und Segmente, die vollständig im Weggeschnittenen liegen,
  werden gelöscht. Wellenform, Dauer, Transkript-Datei im Arbeitsordner und
  Suchindex sind danach auf dem neuen Stand.
- **Das Original bleibt gesichert.** Vor dem ersten Übernehmen legt Verba die
  unbearbeitete Aufnahme einmal beiseite — mitsamt dem Transkript, wie es zu ihr
  gehörte. **Original wiederherstellen** (das Uhr-Symbol, das nur dann erscheint)
  holt beides zurück. Eine Kopie je bearbeiteter Aufnahme, nicht je Schnitt; wem
  der Platz wichtiger ist, schaltet die Sicherung unter *Einstellungen →
  Speicherorte* ab — dann ist ein übernommener Schnitt endgültig.
- Im Bereich **PDF-Header** im Editor lassen sich pro Datei ein Titel, ein Zusatz
  und ein Feld für Ort/Datum bearbeiten. Die Kopfzeile lautet dann
  `Titel (Zusatz)` links und Ort/Datum rechts: der Zusatz steht in Klammern
  direkt hinter dem Titel, mit einem Leerzeichen dazwischen. Titel und
  Aufnahmedatum werden automatisch vorgeschlagen. Leere Felder hinterlassen
  keine Spur — kein leeres Klammerpaar, und bei allen drei leeren Feldern gar
  keine Kopfzeile.
- Das rechte Feld ist **freier Text** und nimmt auch einen Ort auf, etwa
  `München, 28.01.1933`. Ein Datum in der Form `JJJJ-MM-TT` wird beim Export
  als `TT.MM.JJJJ` ausgegeben — auch mitten im Text; alles andere bleibt
  unverändert stehen.
- Dateinamen können optional als `Datum_Dateisprache_Zielsprache_Titel_Zusatz` aufgebaut
  sein. Dadurch werden Sprache, optionale Übersetzung sowie die Headerfelder automatisch
  vorbelegt. **Gelesen wird der Reihe nach, nicht nach Anzahl der Teile** — jedes
  Feld hinter dem Datum darf fehlen:
  - Das Datum steht am Anfang, als `JJJJMMTT` oder `JJJJ-MM-TT`.
  - Danach folgen bis zu zwei Sprachfelder. Als Sprache zählt nur ein Kürzel,
    das Whisper kennt (`de`, `ru`, …), oder ein leeres Feld für „nicht
    angegeben": `20260731_ru__Titel` heißt Quelle Russisch, keine Übersetzung.
    Ein Titel wird also nie versehentlich als Sprache gelesen.
  - Der Rest ist der **Titel**. Nur wenn danach noch ein weiteres Feld kommt,
    ist das letzte der **Zusatz**. `20260731_ru_de_Wesner Ronald` ergibt also
    den Titel „Wesner Ronald", `20260731_ru_de_Wesner_Ronald` dagegen den Titel
    „Wesner" mit dem Zusatz „Ronald".
  - Einen **Ort** kennt das Schema nicht; er steht im Editor im freien Feld
    *Ort und Datum rechts* (z. B. `Bremen-Mahndorf, 2026-07-31`).

## Gelernte Schreibweisen {#learning}

Korrigiert man im Editor immer wieder dasselbe falsch verstandene Wort — einen
Namen, einen Ort, einen Fachbegriff —, merkt Verba sich das und gibt die
korrigierte Schreibweise der **KI-Bereinigung und der Übersetzung** vor. So
bleibt sie über mehrere Aufnahmen hinweg gleich. Die Transkription selbst
bekommt die Liste nicht: Im rohen Transkript kann ein Name also weiterhin
falsch stehen, und ohne Sprachmodell hat das Gelernte keine Wirkung.

**Das Transkript geht immer vor.** Schreibweisen und Regeln teilen sich einen
kleinen, festen Platz in der Anfrage an das Sprachmodell; was nicht hineinpasst,
bleibt weg, die am besten belegten Schreibweisen zuerst behalten. Reicht der
Platz des Modells trotzdem nicht, lässt Verba das Gelernte ganz weg, bevor es
den Text in kleinere Stücke teilt.

**Gelernt wird vor allem aus dem aufbereiteten Text** — aus der *Bereinigung*
und den *Übersetzungen*. Im Transkript tippt man nach, was man gehört zu haben
glaubt; im aufbereiteten Text liest man in Ruhe und setzt einen Namen richtig.

**Das Transkript selbst zählt nur, solange es für die Datei keine Bereinigung
gibt.** Wer ohne Sprachmodell arbeitet, hat nie eine — dann sind die Segmente
die einzige Quelle, und die Korrekturen darin zählen. Sobald eine Bereinigung
existiert, schweigt das Transkript: doppelt gezählt wird nichts, denn die
Bereinigung entsteht ja *aus* diesen Segmenten und bringt eine dort schon
korrigierte Schreibweise bereits richtig mit.

**Was gelernt wird und was nicht.** Nur der Austausch *eines* Wortes gegen
*ein* anderes, und nur wenn das korrigierte Wort dem ursprünglichen noch
ähnlich sieht: „Jahwe" → „Yahweh" oder „Bergstrasse" → „Bergstraße" ist ein
Verhörer und wird gemerkt. „sagt" → „spricht" ist eine andere Formulierung und
wird nicht gemerkt — als Schreibweise wäre das Unsinn. Wer einen
Absatz komplett neu schreibt, lehrt damit gar nichts: ein ganzer Block ist
keine Schreibweise. Eine Korrektur in einer Übersetzung zählt für deren
Zielsprache, nicht für die der Aufnahme.

**Wann eine Schreibweise angewendet wird.** Nach der ersten Korrektur steht sie
unter *Einstellungen → Gelernte Schreibweisen* und wartet; ab der zweiten wird
sie angewendet. Mit **Übernehmen** gilt sie sofort, mit **Ablehnen** nie — ein
abgelehnter Eintrag bleibt abgelehnt, auch wenn dieselbe Korrektur noch
zehnmal kommt. **Vergessen** löscht ihn ganz; er wird neu gelernt, sobald man
das Wort wieder korrigiert.

**Wenn man es sich anders überlegt.** Korrigiert man später andersherum —
erst „Meier" → „Maier", dann „Maier" → „Meier" —, zieht sich der Eintrag von
selbst zurück. Wird er danach wieder bestätigt, kommt er zurück. So bleibt
eine Schreibweise, die aus den ersten Aufnahmen stammt, nicht für immer
gesetzt.

**Wer was lernt.** Ohne Benutzerverwaltung gibt es eine einzige Liste für die
ganze Installation. Mit Benutzerverwaltung lernt jedes Konto für sich, über
alle eigenen Transkripte hinweg — so gerät kein Wort aus einem privaten
Transkript in die Vorschläge anderer. Wer das ausdrücklich will, kann die
Listen zusammenlegen (`learning.shared` in der Konfiguration); dann sehen alle
dieselben Schreibweisen.

**Regeln aus korrigierten Texten.** Neben einzelnen Wörtern wertet Verba auch
aus, was Sie an der *Bereinigung* und der *Übersetzung* ändern. Sobald mehrere
Dateien korrigiert sind, leitet das Sprachmodell daraus allgemeine Regeln ab —
„Behalte die Füllwörter", „Setze keine Zwischenüberschriften, die der Text nicht
nennt" — und legt sie unter *Einstellungen → Gelernte Schreibweisen* als
**Vorschläge** ab. Erst mit **Übernehmen** zählt eine Regel; **Nicht mehr
verwenden** macht sie wieder zum Vorschlag, **Verwerfen** löscht sie.

Das kostet Aufrufe beim Sprachmodell, deshalb passiert es nicht nach jeder
Korrektur, sondern erst, wenn genug zusammengekommen ist — und gar nicht, wenn
kein Sprachmodell eingerichtet ist. Der Fortschritt steht wie bei jedem anderen
Schritt im Statusmonitor.

**Was eine übernommene Regel bewirkt.** Sie steht ab dann in der Anweisung, die
Bereinigung bzw. Übersetzung bekommt — vor dem Text, gleich hinter dem, was der
Transkripttyp sagt. Verba merkt sich bei jedem erzeugten Text, welche Regeln
dabei galten: das beantwortet, warum eine Datei anders klingt als eine andere.

**Wenn eine Regel nicht hilft.** Korrigieren Sie einen Text, der unter einer
Regel entstanden ist, zählt das gegen sie. Wird eine Regel so oft nachträglich
überschrieben, wie sie ursprünglich belegt war, zieht sie sich von selbst
zurück und wirkt nicht mehr — sichtbar bleibt sie, Sie können sie jederzeit
wieder übernehmen.

Bei einem sehr kleinen, lokalen Sprachmodell haben die Regeln Vorrang nach
hinten: muss ein Abschnitt ohnehin schon geteilt werden, um überhaupt
vollständig zurückzukommen, fallen die Regeln für diesen Abschnitt weg. Der
Text vollständig zurückzubekommen ist wichtiger als der Rat.

**Was in einer Regel nicht stehen darf.** Eine Regel beschreibt, *wie* geschrieben
wird, nicht *worüber*. Vorschläge, die Namen, Orte oder andere Inhalte aus Ihren
Aufnahmen zitieren, werden verworfen, bevor Sie sie zu sehen bekommen — sie wären
keine Regel, und bei zusammengelegten Listen stünde der Inhalt einer Aufnahme
plötzlich in fremden Vorgaben.

**Die Schalter.** Unter *Einstellungen → Gelernte Schreibweisen* steht, was
Verba lernen darf:

- **Aus Korrekturen lernen** — die ganze Funktion. Aus: es wird weder neu
  gelernt noch bereits Gelerntes angewendet, also genau das Verhalten von
  vorher.
- **Regeln aus korrigierten Texten ableiten** — nur die zweite Hälfte. Wer die
  Schreibweisen will, aber keine Aufrufe beim Sprachmodell dafür ausgeben
  möchte, schaltet das ab und behält den Rest.
- **Ab wie vielen Korrekturen anwenden** — wie oft dieselbe Schreibweise
  korrigiert sein muss, bevor sie von selbst gilt. Einzeln übernehmen geht
  unabhängig davon jederzeit.
- **Gemeinsame Liste für alle Nutzer** — erscheint nur mit eingeschalteter
  Benutzerverwaltung und gehört dem Administrator.

**Wenn etwas gründlich schiefgegangen ist**, hilft *Alles Gelernte verwerfen*
am Ende des Abschnitts: alle Schreibweisen und Regeln dieser Liste sind dann
weg. Die Transkripte selbst bleiben unberührt — aus ihnen kann alles neu
gelernt werden. Im Normalfall braucht man das nicht, dafür sorgen die
Gegenbelege oben.

Feinere Stellschrauben — wie ähnlich ein korrigiertes Wort dem ursprünglichen
sein muss, wie viel Platz Regeln und Schreibweisen zusammen bekommen — stehen bewusst nicht im Formular. Sie sind geschätzt, nicht
gemessen, und lassen sich in `settings.json` unter `learning` ändern.

## Whisper-Modelle {#whisper}

Im Bereich **Einstellungen → Transkription** zeigt **eine Liste** alle Modelle
mit ihrem Status: Installierte tragen die Markierung „installiert" und lassen
sich direkt löschen, fehlende werden per Klick heruntergeladen. Faustregel:
`small` ist ein guter Start; `large-v3` liefert die beste Qualität, braucht
aber deutlich mehr Leistung. Eigene CTranslate2-Modelle können als Ordner ins
Modellverzeichnis gelegt werden (Unterordner werden erkannt) und erscheinen in
derselben Liste.

**Passt das Modell auf diesen Rechner?** Jede Zeile trägt neben dem Status ein
Urteil für **dieses** System — die lokale Erkennung läuft auf diesem
Rechner, gerechnet wird also mit dem eigenen RAM und dem eigenen
Grafikspeicher:

- **geeignet** (grün) — genug Speicher frei, das Modell läuft ohne Klimmzüge
- **eingeschränkt** (orange) — es läuft, aber mit Einschränkung: entweder ist
  der Speicher fast voll, oder das Modell passt nicht in den Grafikspeicher und
  läuft deshalb auf der CPU (deutlich langsamer)
- **zu groß** (rot) — dieses System hat den Speicher nicht; der Hinweis nennt
  gleich das größte Modell, das hier passt

Der Mauszeiger über dem Urteil zeigt den ganzen Satz mit den Zahlen (etwa
„braucht ca. 2,3 GB, frei sind 3,9 GB VRAM"). Über der Liste steht dieselbe
Empfehlung noch einmal für den Rechner als Ganzes; im Einrichtungsassistenten
(Schritt 3) erscheint sie direkt unter dem Modellfeld.

**Wenn der Speicher trotzdem nicht reicht.** Verba stürzt dabei nicht ab:

- Ein Modell, das nirgends hineinpasst, wird **vor** dem Laden abgelehnt — der
  Auftrag schlägt mit einer Meldung fehl, die Anwendung läuft weiter.
- Passt es nicht in den Grafikspeicher, wird der GPU-Versuch übersprungen und
  direkt auf der CPU geladen.
- Läuft der Grafikspeicher erst mitten in der Transkription voll, wechselt
  Verba auf die CPU und schreibt das in die Fortschrittszeile.
- Ist der Arbeitsspeicher voll, endet der Auftrag mit einer Meldung, die die
  freien und die benötigten Gigabyte nennt.

**Die GPU wirklich nutzen (CUDA).** Eine erkannte Grafikkarte allein genügt
nicht: Whisper rechnet über CTranslate2, und das verlangt zwei
NVIDIA-Bibliotheken, die kein Python-Paket mitbringt — cuBLAS 12 und cuDNN 9.
Fehlen sie, läuft die Transkription auf der CPU, obwohl in den Einstellungen
die GPU gewählt ist.

- Verba prüft das und zeigt das Ergebnis unter **Einstellungen → System** in
  der Zeile **GPU-Beschleunigung (CUDA)**; im Einrichtungsassistenten steht
  dieselbe Zeile in der Komponentenliste.
- Fehlen die Bibliotheken, installiert der Assistent sie mit; auf einer
  bestehenden Installation genügt der Knopf neben dieser Zeile. Der Download
  ist etwa 1 GB groß, wird nur auf Rechnern mit NVIDIA-Grafikkarte angeboten,
  deren Transkription nicht auf „CPU" steht, und wirkt ohne Neustart.
- Antwortet die Grafikkarte selbst nicht — die Zeile sagt das —, hilft kein
  Download, dann fehlt der Treiber. In einem Container (Proxmox LXC, Docker)
  sind es meist die Geräte `/dev/nvidia-uvm` und `/dev/nvidia-uvm-tools`, die
  nicht durchgereicht werden; `nvidia-smi` zeigt die Karte trotzdem an. Die
  Treiberversion im Container muss außerdem zu der des Hosts passen.

**Ein eigenes Modellverzeichnis** (z. B. eine bestehende Sammlung unter
`M:\Modelle\whisper`) wird unter **Einstellungen → Transkription** eingetragen
und greift sofort, ohne Neustart: Verba liest das Verzeichnis bei jedem Aufruf
neu von der Platte.

- Jeder Unterordner mit einer `model.bin` wird gefunden — auch verschachtelt —
  und erscheint als Modell mit seinem Ordnernamen.
- Heißt ein Ordner genau wie ein Standardmodell (`large-v3`), gilt dieses
  Modell als **installiert** und wird nicht erneut heruntergeladen. Dasselbe
  gilt für den HuggingFace-Cache (`models--Systran--faster-whisper-…`), sofern
  der Download vollständig ist.
- Heißt der Ordner anders (`faster-whisper-large-v3`, `eigene/mein-finetune`),
  erscheint er als eigenes Modell in der Liste und ist auswählbar — nur nicht
  als Standardmodell markiert.
- Ordner ohne `model.bin` und abgebrochene Downloads werden ignoriert.
- Ein Pfad, den es noch nicht gibt, wird angelegt. Liegt er auf einem
  Netzlaufwerk, das gerade nicht verbunden ist, bleibt die Liste leer.

### Transkription über einen Endpunkt

Statt des eingebauten faster-whisper kann die Spracherkennung auch auf einem
anderen Server laufen, der die OpenAI-Schnittstelle `POST /audio/transcriptions`
spricht — etwa ein stärkerer Rechner im Netz oder ein Dienst mit Modellen, die
Verba selbst nicht mitbringt. Eingestellt wird das unter **Einstellungen →
Transkription → OpenAI-kompatibler Endpunkt**: Basis-URL (z. B.
`http://server:8000/v1`), API-Schlüssel (falls nötig) und Modellname (leer =
`whisper-1`). **Verbindung testen** fragt den Server nach seinen Modellen.

- Geeignet sind z. B. **vLLM**, **speaches**, **LocalAI**, **OpenAI** und
  **Groq**, aber auch **whisper.cpp**: `whisper-server` mit
  `--inference-path /v1/audio/transcriptions` gestartet, Basis-URL dann
  `http://server:8080/v1`.
- Die Aufnahmen **verlassen dabei diesen Rechner** und gehen an den
  eingetragenen Server.
- Lange Aufnahmen werden an Sprechpausen in Stücke von höchstens zehn Minuten
  geteilt und nacheinander geschickt; so bleibt jedes Stück unter den üblichen
  Upload-Grenzen (25 MB), und kein Wort wird mitten durchgeschnitten.
- Die Aufnahmesprache wird mitgeschickt. Liefert der
  Server Wortzeiten, nutzt die Sprechererkennung sie; sonst setzt sie ihre
  Schnitte geschätzt.
- Kennt ein Server ein Zusatzfeld nicht und lehnt es ab, lässt Verba genau
  dieses Feld für diesen Server künftig weg.
- Modellliste, Gerät und Rechengenauigkeit gelten nur für die lokale
  Erkennung und sind ausgeblendet, solange der Endpunkt gewählt ist.

## Sprachmodell (LLM) einrichten {#llm}

Unter **Einstellungen → KI-Aufbereitung (LLM)** wird mit einem Umschalter genau
**ein** Weg gewählt — nur dessen Felder sind sichtbar:

- **Aus** — Bereinigung/Übersetzung deaktiviert, alles andere funktioniert normal
- **Lokal (llama.cpp)** — komplett ohne externe Dienste: Verba zeigt die erkannte
  Hardware (RAM, GPU/VRAM) samt Modellempfehlung; ein Klick installiert llama.cpp,
  ein weiterer lädt das gewünschte Modell. Der lokale LLM-Server startet
  automatisch bei Bedarf.
- **OpenAI-kompatibler Endpunkt** — Base URL, API-Schlüssel und Modellname
  (funktioniert mit OpenAI, Ollama, LM Studio, vLLM u. a.);
  „Verbindung testen" prüft den Endpunkt und listet verfügbare Modelle.

**llama.cpp installieren.** Der Knopf dafür steht unter Einstellungen → KI
und ebenso in der Ersteinrichtung im Schritt **Sprachmodell**, sobald dort
„Lokal (llama.cpp)" gewählt ist. Beide zeigen dasselbe
**Installationsprotokoll**: erkanntes System, gewähltes Release und Paket,
Download, Entpacken, nachinstallierte Systempakete und die Versionsprüfung —
Zeile für Zeile, während es passiert. Ein Wechsel der Ansicht oder ein Neuladen
verliert das Protokoll nicht, es kommt vom Server.

**Welches llama.cpp wird installiert?** Eines, das die Grafikkarte
tatsächlich nutzt. Verba probiert dafür der Reihe nach und **prüft nach jedem
Schritt, ob der installierte `llama-server` die Karte wirklich sieht** — ein
Build, der sie nicht findet, würde sonst unbemerkt im Arbeitsspeicher rechnen:

1. **Das GPU-Paket der Plattform.** Unter Windows den CUDA-Build samt
   CUDA-Laufzeit. Unter Linux den Vulkan-Build — CUDA-Pakete veröffentlicht
   llama.cpp für Linux nicht, und Vulkan erreicht eine NVIDIA-Karte über den
   ICD des Treibers bei 30 MB Download. Fehlt der Vulkan-Loader, installiert
   Verba ihn nach (`libvulkan1`).
2. **Selbst bauen.** Findet kein fertiges Paket die Karte, holt Verba den
   Quellcode desselben Release und kompiliert `llama-server` mit CUDA auf
   dieser Maschine. Nötige Werkzeuge (`cmake`, `g++`, CUDA-Toolkit) installiert
   sie vorher — das Toolkit ist mehrere GB groß, der Build dauert 10 bis 20
   Minuten, und beides steht im Protokoll. Gebaut wird nur für die eingebaute
   Karte, und die Zahl paralleler Compiler richtet sich nach dem
   Arbeitsspeicher, nicht nach den Kernen. Der Platz wird vorher geprüft (etwa
   2 GB, dazu das Toolkit). Nur unter Linux; Windows hat ja ein CUDA-Paket.
   **In einem Container** (Proxmox LXC, Docker) installiert Verba das
   CUDA-Toolkit der Distribution nicht: Es bringt ein Treiberpaket mit, das den
   vom Host durchgereichten Treiber überschreiben will und die Paketverwaltung
   unbrauchbar macht. Stattdessen sagt das Protokoll, was zu tun ist — das
   Toolkit einmal aus dem NVIDIA-Repository **ohne Treiber** installieren
   (`nvcc` unter `/usr/local/cuda`), dann baut Verba selbst.
3. **Der CPU-Build.** Was übrig bleibt, wenn nichts die Karte erreicht — dann
   läuft das Sprachmodell eben langsamer, aber es läuft.

Neben „installiert" steht danach, **welcher** Build es geworden ist: `CUDA`,
`Vulkan`, `CUDA (selbst gebaut)` oder `CPU`. Der Mauszeiger darüber nennt die
Karte, die der Build gemeldet hat. Antwortet die Karte selbst nicht, wird auch
nicht gebaut — in einem Container fehlen dann meist die Geräte
`/dev/nvidia-uvm` und `/dev/nvidia-uvm-tools`; das Protokoll sagt es.

Nach dem Entpacken startet Verba `llama-server` einmal zur Probe. Fehlt dabei
eine Systembibliothek — auf einem schlanken Linux-Server typischerweise
`libgomp1`, `libstdc++6` oder `libssl3` —, **installiert Verba das fehlende
Paket selbst** (apt, dnf/yum, zypper, pacman oder apk) und probiert es erneut;
das geht, solange der Dienst als root läuft oder `sudo` ohne Passwort erlaubt
ist. Geht es nicht, wird die halbe Installation wieder entfernt und die Meldung
nennt den genauen `apt install …`-Befehl. Ist die Distribution selbst zu alt
(das Release braucht glibc 2.34 und libstdc++ aus GCC 11, also Debian 12,
Ubuntu 22.04 oder neuer), sagt die Meldung auch das — statt erst beim ersten
KI-Schritt zu scheitern. Bricht die Verbindung während eines Downloads ab —
Modelle sind mehrere GB groß —, setzt Verba ihn an der Abbruchstelle fort.

**Schon ohne GPU installiert?** Die Leiter läuft nur, wenn nichts installiert
ist — eine bestehende Installation wird nie im Hintergrund ersetzt. Verba
misst sie aber einmal nach: Beim ersten Aufruf der Einstellungen wird der
installierte `llama-server` gefragt, welche Geräte er sieht, und das Ergebnis
steht danach als Abzeichen neben „installiert". Steht dort `CPU`, obwohl eine
Karte im Rechner ist, erscheint daneben **„GPU-Build nachinstallieren"**: ein
Klick geht die Leiter neu durch. Die bestehende Installation bleibt dabei
bestehen, bis ein Ersatz sich bewährt hat — schlägt der Versuch fehl, etwa
weil der Server nicht ins Netz kommt, läuft weiter, was vorher lief. Die
heruntergeladenen Sprachmodelle bleiben ohnehin unangetastet.

**Wieder entfernen.** Neben der Zeile steht **„Entfernen"** — das löscht die
llama.cpp-Installation (nach Rückfrage), nicht die Modelle. Die GGUF-Dateien
löscht man einzeln über das Papierkorb-Symbol in ihrer Zeile; das gilt auch
für Modelle, die nicht aus dem Katalog stammen, sondern selbst ins
GGUF-Verzeichnis gelegt wurden — sie erscheinen mit Dateinamen und Größe unter
dem Katalog.

**Endpunkt auf dem eigenen Rechner.** Zeigt die Base URL auf `localhost` bzw.
`127.0.0.1` (typisch für Ollama oder LM Studio), erscheint unter dem Feld eine
**Einschätzung**: wie viel Speicher hier gerade frei ist und welche Modellgröße
damit realistisch ist. Bewusst nur eine Einschätzung und kein Urteil wie bei den
eigenen Modellen — welches Modell dieser Server lädt und ob er die GPU nutzt,
entscheidet er selbst; Verba verwaltet ihn nicht. Bei einer Adresse im Netz oder
in der Cloud steht dort nichts, denn dann ist es fremde Hardware.

**Welche lokalen Modelle?** Verba bringt eine geprüfte Liste mehrsprachiger
Instruct-Modelle mit, sortiert nach dem Hardwarebedarf:

| Modell | Download | Braucht mindestens |
| --- | --- | --- |
| Qwen3 1.7B (Q8) | ca. 2,1 GB | 4 GB RAM/VRAM |
| Qwen3 4B (Q4_K_M) | ca. 2,6 GB | 6 GB RAM/VRAM |
| Gemma 3 4B (Q4_K_M) | ca. 2,4 GB | 6 GB RAM/VRAM |
| Qwen3 8B (Q4_K_M) | ca. 5,2 GB | 10 GB VRAM / 20 GB RAM |
| Gemma 3 12B (Q4_K_M) | ca. 7,0 GB | 14 GB VRAM / 28 GB RAM |

Der **Stern** markiert die Empfehlung für deinen Rechner: Verba prüft VRAM
(bzw. die Hälfte des RAM ohne GPU) und schlägt das größte passende Modell der
Qwen3-Reihe vor. Zusätzlich trägt **jede** Zeile dasselbe Urteil wie bei den
Whisper-Modellen (geeignet / eingeschränkt / zu groß) — es gilt nur für lokale
Modelle, ein OpenAI-kompatibler Endpunkt läuft auf fremder Hardware und wird
deshalb nicht bewertet. Passt ein Modell nicht in den Grafikspeicher, bleibt es
im RAM statt den Server beim Start abzuschießen; passt es nirgends, startet der
Server gar nicht erst und sagt, woran es liegt. Entschieden wird aber nichts
automatisch — du lädst das Modell selbst und kannst jederzeit ein anderes
wählen; im Feld **Lokales Modell** steht, welches der Server benutzt.

**Modelle mit Reasoning.** „Denkende" Modelle (Qwen3, DeepSeek-R1 u. a.) stellen
ihre Überlegungen vor die Antwort — Verba schneidet sie weg. Liefert ein Modell
ausschließlich Überlegungen, oder bricht sein Token-Budget die Antwort ab, bevor
sie begonnen hat, endet der Schritt mit genau dieser Begründung statt mit einem
leeren Text. In LM Studio & Co. deshalb am besten den Denkmodus abschalten oder
ein Modell ohne Reasoning wählen. Fehlermeldungen des Endpunkts (etwa „model not
loaded" oder eine überschrittene Kontextlänge) zeigt Verba im Wortlaut an —
lädt der Server das Modell erst beim ersten Aufruf (LM Studio tut das), kann
dieser Aufruf deutlich länger dauern als die folgenden.

**Eigene Modelle und eigenes Verzeichnis.** Unter **GGUF-Verzeichnis** lässt
sich der Ordner setzen, in dem die Modelle liegen (z. B. `F:\Models\llm`).
Jede `.gguf`-Datei darin steht in der Auswahl und wird **direkt von dort
geladen** — nichts wird kopiert und nichts erneut heruntergeladen. So lässt
sich auch ein Modell verwenden, das gar nicht in der Liste steht: Datei in den
Ordner legen, unter **Lokales Modell** auswählen, fertig.

### Reasoning (Denkmodus)

Manche Sprachmodelle „denken" vor der Antwort — sichtbar an `<think>`-Blöcken
oder daran, dass die Antwort lange auf sich warten lässt. Für Verba bringt das
nichts: Bereinigung, Übersetzung und PDF-Strukturierung sind Umformungen mit
einer klaren Anweisung, keine Aufgaben, über die man nachdenken müsste. Kosten
tut es doppelt — Zeit, und das Token-Budget, das die Antwort selbst braucht.
Genau daher kommt die Meldung „Das Modell hat sein Token-Budget aufgebraucht,
bevor eine Antwort begann".

Unter Einstellungen → KI-Aufbereitung steht dafür **Reasoning**:

- **Aus** (Standard) — Verba bittet das Modell ausdrücklich, nicht
  nachzudenken. Spürbar schneller und die zuverlässigste Einstellung.
- **Wenig** — ein bisschen Nachdenken bleibt erlaubt. Sinnvoll, wenn Sie die
  KI-Antworten in Suche und Hilfe stärker gewichten als die Geschwindigkeit
  der Aufbereitung.
- **Modell entscheidet** — Verba mischt sich nicht ein (Verhalten vor dieser
  Einstellung).

**Denk-Budget (Token).** „Aus" ist eine Bitte — ein Modell darf sie überhören,
und manche tun das auf eine unangenehme Weise: Sie liefern den Text nahezu
unverändert zurück, weil sie die Anweisung ohne Nachdenken nicht umsetzen. Das
Budget ist die andere Hälfte und wird vom Server **erzwungen**: Ist es
aufgebraucht, wird der Gedanke geschlossen und die Antwort muss beginnen.
Vorgabe sind 8192 Token; **0 heißt: keine Grenze** — dann kann ein Modell
beliebig lange denken, ohne je zu einem Ergebnis zu kommen. Beim lokalen Server
wirkt das Budget immer (Verba startet llama.cpp entsprechend und startet es neu,
wenn Sie den Wert ändern), bei einem fremden Endpunkt nur, wenn er das Feld
kennt — LM Studio und llama.cpp tun das, die OpenAI-API nicht.

Antwortet ein Modell gar nicht, bricht Verba nach fünf Minuten ab und sagt das,
statt denselben Aufruf noch zweimal zu wiederholen.

Die Einstellung gilt für alles: Aufbereitung, PDF-Strukturierung, KI-Antworten
der Suche und Fragen zur Hilfe. Technisch schickt Verba `reasoning_effort`, —
für Vorlagen, die nur dort nachsehen — `chat_template_kwargs` und das Budget
als `reasoning_budget_tokens`/`thinking_budget_tokens`. Endpunkte, die eines
dieser Felder nicht kennen (etwa die OpenAI-API selbst), lehnen es einmal ab;
Verba merkt sich **dieses eine Feld** und lässt es danach weg — die übrigen
bleiben in Kraft. Modelle ohne Denkmodus ignorieren die Angabe ohnehin.

## PDF-Export {#pdf}

Fertig transkribierte Dateien lassen sich als PDF exportieren — über das
PDF-Symbol in der Dateizeile oder in Schritt 3 der Aktionskarte mit
**PDF-Export (alle)** für das ganze
Transkript. Im Dialog wählst du die Textfassung: Original (bereinigter Text,
sonst das rohe Transkript) oder eine vorhandene Übersetzung.

Kommen mehrere Dateien in ein PDF, zeigt der Dialog sie unter **Reihenfolge im
PDF**, anfangs so sortiert wie in der Dateiliste. Mit den Pfeilen hinter jedem
Namen schiebst du eine Datei nach oben oder unten. Die Reihenfolge gilt für
diesen einen Export; beim nächsten beginnt die Liste wieder von vorn.

Für Übersetzungen gibt es **zwei Wege**, im Dialog direkt unter „Original"
wählbar:

- **Eine Fassung pro PDF** — du wählst Original oder eine bestimmte Sprache.
  Der Dateiname trägt die Sprache als Zusatz (`lied.pdf`, `lied.en.pdf`,
  `lied.ru.pdf`), sodass alle Fassungen nebeneinander im Ordner `exports/`
  liegen.
- **„Original + alle Übersetzungen (ein PDF)"** — Original und jede hinterlegte
  Übersetzung landen in **einem** Dokument, untereinander, jeweils durch eine
  zentrierte Zeile `---` getrennt. Die Datei heißt `lied.all.pdf` und
  überschreibt damit keinen Einzelexport. Beim Sammel-Export gilt das je Datei:
  Kopfzeile und Original, dann `---` und die Übersetzungen, danach die nächste
  Datei.

Die angehängten Fassungen wiederholen die **Kopfzeile nicht** — sie wäre
identisch, denn Titel, Zusatz und Ort/Datum sind Metadaten der Datei und werden
nicht mitübersetzt. So markiert eine Kopfzeile eine neue Datei und `---` einen
Sprachwechsel. Wählst du eine einzelne Sprache, für die noch keine Übersetzung
hinterlegt ist, schlägt der Job mit einem Hinweis fehl statt still das Original
zu exportieren; im kombinierten Modus werden einfach nur die vorhandenen
Übersetzungen angehängt.

Der Export läuft zweistufig, und wie die erste Stufe arbeitet, entscheidet
der Transkripttyp mit **Export übernimmt den Text unverändert** (siehe
„Transkripttypen"). Ist die Option an — bei jedem Standardtyp außer dem
Protokoll —, gliedert Verba den bereinigten Text und die Übersetzungen
selbst: Wort für Wort, in der Reihenfolge des Textes, ohne KI. Ist sie aus,
strukturiert die KI den Text nach dem Ausgabeformat-Prompt des Typs (etwa ein
Protokoll mit Zusammenfassung und To-dos); ohne LLM entsteht die Struktur auch
dann regelbasiert — der Export funktioniert immer. Das Layout richtet sich nach dem Typ, etwa
unsichtbare Trenner und zusätzlicher Leerraum oder ein
Skriptlayout beim Rollenspiel. Ohne Typ entsteht ein schlichtes Text-PDF.

Fließtext erscheint im **Blocksatz**. Zeilenumbrüche aus dem Transkript werden
dabei zu Wortabständen zusammengezogen, damit ein Absatz nicht mitten im Satz
umbricht — nur Strophen behalten ihre Zeilen. Wo ein Typ die KI strukturieren
lässt, wird eine Antwort verworfen, die gar nicht aus dem Transkript stammt
(etwa die Rückfrage, es sei kein Text übergeben worden), und regelbasiert
exportiert.
Enthält das Transkript überhaupt keinen Text — etwa bei einer Aufnahme ohne
Sprache —, schlägt der Export mit einem Hinweis fehl, statt ein PDF zu
erzeugen, das nur die Kopfzeile enthält.

**PDF-Export (alle)** erzeugt ein Sammel-PDF: Jede Datei folgt als eigener
Abschnitt, nur durch Abstand getrennt — ohne Inhaltsverzeichnis und ohne
zusätzliche Titel. Fertige PDFs erscheinen im Abschnitt **Exporte (PDF)** zum
Herunterladen oder Löschen; im Workspace liegen sie unter `exports/`.
Ein laufender Export steht in der Kopfzeile desselben Abschnitts — der
aktuelle Schritt als Text, daneben der Fortschritt in Prozent mit einem
Ring und der Stopp-Knopf, alles vor dem Klapp-Pfeil. So bleibt der Lauf
sichtbar, ob der Abschnitt offen ist oder nicht; er lässt sich wie der
Abschnitt **Dateien** darunter über die Kopfzeile zu- und aufklappen.
Ein PDF aus einer Auswahl heißt nach seiner ersten Datei mit der Zahl der
weiteren dahinter (`eins+2.pdf`) und überschreibt damit weder den Export des
ganzen Transkripts noch den einer einzelnen Datei.

Auch in diesem Abschnitt trägt jede Zeile ein Kästchen. Mehrere ausgewählte PDFs
lassen sich zusammen **löschen** oder in einem Zug **herunterladen** — mehr als
eines kommt als ZIP-Datei, damit der Browser nur einmal nachfragt.

**Vor jedem Löschen fragt Verba nach.** Datei, PDF, Abschnitt im Editor,
Transkripttyp, Modell, API-Schlüssel, Konto: überall erscheint derselbe Dialog
und nennt, was verschwindet — bei einer Auswahl auch, wie viele es sind.
Gelöschtes lässt sich nicht zurückholen.

## Suche {#search}

Die Suche hat keinen eigenen Tab mehr: Sie sitzt als **Suchleiste** oben im
Tab **Transkripte** und bleibt dort stehen, während die Liste darunter
scrollt. Sie durchsucht alle Transkripte gleichzeitig — semantisch (die
Bedeutung zählt; deutsche Fragen finden auch englische oder russische Inhalte)
und per Volltext (Eigennamen und seltene Begriffe treffen exakt).

**Die beiden Knöpfe rechts im Suchfeld.** Die **Lupe** sucht und zeigt die
Trefferliste. Der **Funke** daneben lässt stattdessen das Sprachmodell die
Frage beantworten — mit Quellenangaben, die an die zitierte Stelle springen;
er erscheint nur, wenn ein LLM eingerichtet ist. Beide sind ausgegraut,
solange nichts im Feld steht: ohne Frage gibt es nichts zu suchen. Solange
etwas gesucht ist, tritt das Ergebnis an die Stelle der Transkriptkarten. Ein
Klick auf das **×** im Feld (oder das Leeren des Feldes von Hand) bringt die
Karten zurück.

**Die Filter-Tags.** Unter dem Suchfeld steht eine Reihe von Tags, die sich
seitwärts schieben lässt: **Typ**, **Datum**, **Sprache**, **Sprecher** und
**Status**. Ein Klick öffnet einen Dialog, in dem sich mehrere Werte auf
einmal ankreuzen lassen. Beim Datum ist es ein Kalender: der erste Klick setzt
den Beginn, der zweite das Ende, und der Zeitraum dazwischen wird schon beim
Überfahren angezeigt; ein einzelner Klick plus **OK** meint genau diesen einen
Tag. Darüber die Schnellwahl für heute, die letzten 7 oder 30 Tage und das
laufende Jahr, darunter der Hinweis, welcher Zeitraum überhaupt vorliegt. Bei
allen anderen Filtern steht nur zur Auswahl, was tatsächlich vorkommt. Nach **OK** greift der Filter
sofort: In der Übersicht bleiben nur Transkripte stehen, die mindestens eine
passende Datei haben, und ihre Zahlen zählen nur noch diese Dateien. Ein
gesetzter Tag trägt rechts ein **×**, das nur ihn zurücksetzt; **Alle Filter
zurücksetzen** am Ende der Reihe räumt alle ab. Dieselben Filter gelten für
die Trefferliste und für die KI-Antwort.

**Die Trefferliste.** Jede Datei steht genau einmal in der Liste, darunter
alle ihre Fundstellen. Überschrieben ist die Karte mit der **Kopfzeile** der
Datei — den drei Kopfzeilenfeldern, leere davon weggelassen —, und nur wenn
kein einziges gefüllt ist, steht dort der Dateiname. Ganz unten auf der Karte
steht dezent die Quelle, also der Dateiname; ein Klick darauf öffnet den
Editor. Jede Fundstelle nennt links, wo sie steht: den Zeitstempel im
Transkript, **Kopfzeile**, **Geglättet** oder **Übersetzung**. Ein Klick
öffnet genau diese Stelle — im Transkript springt das Audio dorthin, bei
einem geglätteten oder übersetzten Text öffnet sich der zugehörige Bereich.
Von der Textpassage stehen nur die Fundstellen da: ein bis drei Zeilen um jede
Fundstelle, die Suchbegriffe darin farbig markiert, alles dazwischen mit „…"
ausgelassen. Leert man das Suchfeld, verschwindet die Liste mit der Frage.

**Der Zeitstempel zeigt auf den Suchbegriff.** Eine Passage kann mehrere
Segmente umfassen; angezeigt und angesprungen wird das Segment, in dem der
Suchbegriff tatsächlich steht — nicht der Anfang der Passage. Nur bei einem
rein semantischen Treffer, bei dem kein Suchwort wörtlich vorkommt, ist der
Anfang der Passage die richtige Antwort.

**Durchsucht wird alles, was zu einer Aufnahme gehört.** Das Transkript, der
geglättete Text und jede Übersetzung liegen einzeln im Index. Das ist mehr als
eine Bequemlichkeit: Was Whisper falsch gehört hat, korrigiert erst die
Glättung — ein Name ist dann nur dort zu finden. Und eine Übersetzung macht
eine Aufnahme in einer Sprache auffindbar, die darin nie gesprochen wurde.
Jede neue oder geänderte Glättung und Übersetzung wird automatisch
nachindiziert.

**Auch die Kopfzeile wird durchsucht.** Name, Datum und Zusatzhinweis stehen
im Kopf einer Datei, nicht im gesprochenen Text — deshalb sucht Verba dort
mit: die drei Kopfzeilenfelder, das Aufnahmedatum und der Dateiname. Ein
solcher Treffer erscheint mit der Marke **Kopfzeile** und zitiert genau die
Felder, die getroffen wurden — so ist zu sehen, ob der Name gepasst hat oder
der Dateiname. Gesucht wird wörtlich und mit allen Suchbegriffen zugleich,
damit „Meier 2024" genau diese Datei findet und nicht jede, in der irgendwo
eine 2024 vorkommt; das Datum darf deutsch geschrieben sein („12.05.2024").

**Was nicht getroffen wird, steht nicht in der Liste.** Die semantische Hälfte
der Suche sortiert nur — von sich aus liefert sie immer die nächstgelegenen
Passagen, auch wenn keine davon zur Frage passt, und bei einem kleinen Index
ist das schlicht der ganze Index. Verba lässt deshalb nur durch, was der Frage
wirklich nahe ist. Eine Frage, zu der es nichts gibt, kommt leer zurück statt
mit beliebigen Passagen. Die wörtliche Hälfte (Volltext und Kopfzeile) ist
davon nicht betroffen: ein seltener Name trifft weiterhin exakt.

Mit konfiguriertem LLM steht **„KI-Antwort"** direkt neben **Suchen** und
erzeugt eine Antwort, die jede Aussage mit nummerierten Quellen belegt. Die
Quellenliste nennt nur Nummer, Transkript, Datei und Stelle — die Passage
selbst steht in der Antwort darüber — und ist klickbar wie ein Treffer. Die KI
antwortet ausschließlich aus den gefundenen Passagen; gibt es keine, sagt sie
das ehrlich statt zu raten.

Neue Transkriptionen, Segment-Änderungen und jede gespeicherte Glättung oder
Übersetzung werden automatisch indiziert, gelöschte Dateien sofort aus dem
Index entfernt. Ob eine einzelne Datei im Index liegt, sagt das vierte
Schritt-Symbol auf ihrer Karte (die Lupe). Nach einer Aktualisierung von Verba kann der Index älter sein
als das, was er können soll — die Einstellungen sagen das dann und der Knopf
für den Neuaufbau nimmt die fehlenden Texte auf. Unter **Einstellungen →
Suche** stehen der Index-Status, das Embedding-Modell und ein Knopf für den
manuellen Neuaufbau. Die Suchkomponenten installiert die Einrichtung
(Feature-Gruppe „Semantische Suche"). Fehlen sie noch, bleibt in Schritt 1 der
Einrichtung **Einrichtung starten** anklickbar, auch wenn sonst alles
installiert ist.

**Embedding-Modell.** Zur Auswahl steht eine feste Liste geprüfter Modelle —
alle mehrsprachig (deutsche Fragen finden englische und russische Inhalte) und
CPU-tauglich:

| Modell | Größe | Sprachen | Charakter |
| --- | --- | --- | --- |
| MiniLM multilingual (Standard) | ca. 0,5 GB | 50 | schnell |
| Multilingual E5 small | ca. 0,5 GB | 100 | ausgewogen, etwas genauer |
| mpnet multilingual | ca. 1,0 GB | 50 | gründlich, langsamer |
| BGE-M3 | ca. 2,3 GB | 100 | beste Qualität, spürbar langsamer |

**Passt das Modell auf diesen Rechner?** Wie bei den Whisper-Modellen trägt
jeder Eintrag ein Urteil für dieses System (geeignet / eingeschränkt / zu groß);
unter der Auswahl steht der ganze Satz mit den Zahlen. Gerechnet wird nur mit
dem **Arbeitsspeicher** — die Suche rechnet immer auf der CPU, der
Grafikspeicher spielt hier keine Rolle. Passt das gewählte Modell nicht, nennt
die Meldung ein passendes; und ein Modell, das nicht hineinpasst, wird vor dem
Laden abgelehnt statt den Indexlauf mitten im Speicher scheitern zu lassen.

**BGE-M3** ist die Empfehlung, wenn Qualität vor Geschwindigkeit geht — es ist
das einzige Modell der Liste, bei dem Download (ca. 2,3 GB) und Rechenzeit auf
der CPU auffallen; seine 1024 Dimensionen machen auch den Index größer. Auf
schwächeren Rechnern oder bei sehr vielen Transkripten bleibt der Standard die
bessere Wahl.

Das gewählte Modell wird beim ersten Gebrauch automatisch heruntergeladen —
dafür braucht es einmalig eine Internetverbindung; danach arbeitet die Suche
vollständig offline. Wohin, bestimmt **Modellverzeichnis (Embeddings)**
(Standard: `<Daten>/models/embeddings`). Liegt das Modell dort schon, wird es
**von dort geladen statt erneut heruntergeladen** — erkannt werden sowohl ein
einfacher Ordner (`bge-m3/`, `BAAI_bge-m3/`) als auch ein verschobener
HuggingFace-Cache (`models--BAAI--bge-m3/snapshots/…`). In der Auswahlliste
steht bei solchen Modellen „lokal vorhanden".

Ein HuggingFace-Cache legt die Dateien eines Snapshots nur als Verknüpfungen
auf `blobs/` ab. Windows kann das Verfolgen einer solchen Verknüpfung
verweigern („nicht vertrauenswürdiger Bereitstellungspunkt", WinError 448) —
etwa in einem Cloud- oder virtuellen Laufwerk, in einem als Ordner
eingehängten Volume oder in einem verschlüsselten Container; der
Laufwerksbuchstabe sagt darüber nichts. Ein Modell dort lässt sich dann nicht
laden, und unter dem Feld steht, dass das Verzeichnis nicht nutzbar ist. Abhilfe:
ein **gewöhnlicher Ordner** ohne Verknüpfungen (`bge-m3/`) oder das
Standardverzeichnis — Verba lädt das Modell dann einmal selbst dorthin.

Ein Wechsel
macht alle gespeicherten Vektoren ungültig und startet deshalb automatisch
einen kompletten Neuindex. Steht im Status „Index stammt von einem anderen
Modell", genügt **Index neu aufbauen**.

## Einstellungen {#settings}

Die Einstellungen sind in Bereiche gegliedert: Auf dem Smartphone erscheint —
wie in einer nativen App — zuerst eine Liste der Bereiche; ein Tipp öffnet den
Bereich als eigene Seite („Alle Einstellungen" führt zurück). Auf dem Desktop
steht die Bereichsliste als Seitenleiste neben dem gewählten Bereich.
**Speichern** erscheint nur in den Bereichen, die Einstellungen enthalten, und
wird erst anklickbar, sobald sich etwas geändert hat; nach dem Speichern
bestätigt eine kurze Meldung.

Erklärungen stehen nicht mehr unter den Feldern: Hinter der Beschriftung
sitzt ein **?**. Mit der Maus darüberfahren, antippen oder mit der Tastatur
anspringen zeigt den Text; ein Klick daneben oder Esc blendet ihn wieder aus.
Das ist überall in Verba so — auch bei den Transkripttypen, im Editor und in
den Dialogen. Sichtbar bleibt nur, was sich ändert: der aktuelle Pfad, die
Einschätzung für diesen Rechner. Auch der Zustand einer Zeile steht hinter
dem **?** neben ihrem Namen — ob eine neue Version bereitliegt, warum die
GPU-Bibliotheken fehlen, was die Systemaktualisierung zuletzt getan hat. Ein
laufender Vorgang bleibt trotzdem zu sehen: Fortschrittsbalken und Protokoll
stehen wie bisher unter der Zeile.

- **Oberfläche:** Sprache (Deutsch, Englisch, Russisch), Dokumentation —
  das Handbuch erscheint dort in Abschnitten mit Symbol, jeder Abschnitt lässt
  sich auf- und zuklappen. Mit konfiguriertem Sprachmodell steht darüber
  **Frage zur Hilfe**: eine Frage eingeben, und die KI antwortet
  ausschließlich aus diesem Handbuch. Die Antwort wird formatiert dargestellt
  (Absätze, Listen, Code) wie das Handbuch selbst. Jede Frage beginnt neu
  (kein Chat), und unter der Antwort steht, auf welchen Abschnitten sie
  beruht. Verba schickt
  dabei nur die zur Frage passenden Abschnitte an das Modell; passt selbst das
  nicht in dessen Kontext, wird die Auswahl automatisch verkleinert statt eine
  Fehlermeldung zu zeigen. Ohne Sprachmodell gibt es das Eingabefeld nicht.
- **Transkription:** lokal (faster-whisper) oder über einen
  OpenAI-kompatiblen Endpunkt; Standard-Modell, Modellverzeichnis, Gerät
  (GPU/CPU), Rechengenauigkeit, Aufnahmesprache — inklusive der
  Whisper-Modellverwaltung (herunterladen/löschen) im selben Bereich
- **KI-Aufbereitung (LLM):** Aus / Lokal / Endpunkt, GGUF-Verzeichnis
  (Abschnitt „Sprachmodell (LLM) einrichten")
- **Speicherorte & Protokolle:** Datenverzeichnis, Workspace-Verzeichnis,
  Server-Port, Log-Level und Aufbewahrungsdauer (ältere Logs werden
  automatisch gelöscht). Das **Datenverzeichnis** enthält Datenbank und
  Protokolle — also den Teil, der in eine Sicherung gehört; ein Pfad auf ein
  gesichertes Laufwerk ist genau der Zweck. Einstellungen, das
  heruntergeladene ffmpeg und die Modellverzeichnisse bleiben beim Programm,
  weil sie sich jederzeit neu beschaffen lassen. Ein neuer Pfad wird
  gespeichert wie jede andere Einstellung, ausgeführt wird der Umzug aber
  erst beim **nächsten Start**: Datenbank und Protokolldateien sind im
  laufenden Betrieb geöffnet und lassen sich nicht darunter wegziehen. Bis
  dahin steht unter dem Feld, wohin der Umzug geht, auf der Startseite bleibt
  ein Hinweis stehen, und alles arbeitet unverändert am bisherigen Ort weiter.
  Liegen die Transkript-Ordner an ihrem Standardplatz im Datenverzeichnis,
  wandern sie mit.
- **Original einer geschnittenen Aufnahme sichern:** Wird eine Aufnahme im
  Editor geschnitten, legt Verba die unbearbeitete Datei einmal daneben — im
  Ordner `.original` des Transkripts, samt dem Transkript, wie es zu ihr
  gehörte. Genau daraus holt „Original wiederherstellen" im Editor beides
  zurück. Eine Kopie je bearbeiteter Aufnahme, nicht je Schnitt. Abgeschaltet
  ist ein übernommener Schnitt endgültig.
- **Platzbedarf der Datenbank:** Beim Löschen eines Transkripts gibt SQLite die
  Seiten frei, verkleinert die Datei aber nicht — der Platz wird beim nächsten
  Schreiben wiederverwendet. Ist genug davon frei geworden, verdichtet Verba
  die Datenbank von selbst: als Hintergrundschritt „Datenbank verdichten" nach
  dem Löschen und beim nächsten Start. Kleine Reste bleiben liegen, weil ein
  vollständiges Neuschreiben der Datei dafür nicht lohnt.
- **Suche:** Index-Status, Embedding-Modell (Auswahlliste),
  Modellverzeichnis, Index neu aufbauen
- **API:** Schlüssel für die öffentliche Transkriptions-API (Abschnitt
  „Öffentliche API")
- **Mein Konto:** eigenes Passwort ändern, eigenes Konto löschen und —
  als Administrator — der Einstieg in die Nutzerverwaltung (Abschnitt
  „Nutzer & Sichtbarkeit“)
- **System:** Informationen über den Rechner, auf dem Verba läuft — CPU
  (Modell und Kerne), Arbeitsspeicher (frei/gesamt), Grafikkarte samt VRAM,
  ffmpeg-Status — sowie die App-Version
- **Auslastung:** Darüber zeigt der Systembereich, was der Rechner gerade
  tut: je ein farbiger Balken für Prozessor, Arbeitsspeicher und — wenn eine
  NVIDIA-Grafikkarte da ist — deren Auslastung und Grafikspeicher. Die Werte
  werden alle zwei Sekunden neu geholt, solange die Seite offen ist; jeder
  Balken ist bis zu seinem eigenen Maximum gefüllt (100 % bei einer
  Auslastung, der gesamte Speicher bei RAM und VRAM), und die Zahl daneben
  nennt den aktuellen Wert. Ohne Grafikkarte fehlen die beiden GPU-Balken.
  Damit lässt sich vor dem Start einer Transkription sehen, ob der Rechner
  noch Luft hat, und während eines Laufs, was ihn beschäftigt.

## Nutzer & Sichtbarkeit {#security}

Standardmäßig ist Verba **ungesichert**: Wer die Adresse erreicht, sieht alles
und darf alles. Für die lokale Nutzung auf dem eigenen Rechner ist das genau
richtig. Sobald Verba auf einem Server läuft oder mehrere Personen damit
arbeiten, schalten Sie die **Nutzerverwaltung** ein.

### Einschalten

Bei der Ersteinrichtung im Schritt **Zugang**, später jederzeit unter
Einstellungen → Mein Konto → **Nutzerverwaltung öffnen**. Sie legen dort ein
Administratorkonto an; damit ist die Anwendung sofort geschützt und nur noch
nach Anmeldung erreichbar.

Beim Einschalten geht nichts verloren: Alle vorhandenen Transkripte bleiben
unverändert, bleiben **öffentlich** — also für alle angemeldeten Nutzer
sichtbar — und werden dem ersten Administrator als Eigentümer zugeordnet. Er
kann sie anschließend anderen zuordnen oder ihre Sichtbarkeit ändern.

Überspringen Sie den Schritt, wird kein Konto angelegt und Verba bleibt offen.
Die Anwendung sagt das an dieser Stelle auch deutlich.

### Rollen

- **Administrator:** verwaltet Nutzer, Einstellungen, Whisper- und
  Sprachmodelle, Transkripttypen, Suchindex und API-Schlüssel. Sieht und
  bearbeitet jedes Transkript.
- **Nutzer:** arbeitet mit den eigenen und den für ihn freigegebenen
  Transkripten, durchsucht sie, exportiert sie. In den Einstellungen bleiben
  ihm die Oberflächensprache, die Dokumentation und das eigene Konto.

Der erste Nutzer ist immer Administrator. Das **letzte** Administratorkonto
lässt sich weder löschen noch zum normalen Nutzer machen — sonst könnte
niemand mehr Nutzer oder Einstellungen verwalten.

### Konten anlegen

Es gibt keine Selbstregistrierung: Konten legt ein Administrator unter
Einstellungen → Nutzerverwaltung an, mit einem Startpasswort. Beim ersten
Anmelden muss der Nutzer ein eigenes Passwort vergeben — bis dahin kommt er
nicht weiter. Setzt ein Administrator ein Passwort zurück, gilt dasselbe
wieder.

### Sichtbarkeit pro Transkript

Jedes Transkript hat eine von drei Sichtbarkeiten. Sie steht als farbige
Marke auf der Transkriptkachel und lässt sich über das Schloss-Symbol ändern:

- **Privat** — nur der Eigentümer und Administratoren
- **Freigegeben** — zusätzlich die ausdrücklich ausgewählten Personen
- **Öffentlich** — alle angemeldeten Nutzer

**Wer ein Transkript sieht, darf es auch bearbeiten und löschen.** Die einzige
Ausnahme sind die Sichtbarkeit und die Freigabeliste selbst: die ändern nur
der Eigentümer und Administratoren. Sonst könnte ein Kollege ein öffentliches
Transkript auf privat stellen und alle anderen aussperren.

Welche Sichtbarkeit neue Transkripte bekommen, legt ein Administrator unter
Nutzerverwaltung → **Standard-Sichtbarkeit** fest; beim Anlegen lässt sich
davon abweichen.

Die Sichtbarkeit gilt überall, nicht nur in der Übersicht: Die Suche findet
nur, was Sie sehen dürfen, die Statuszeile nennt keine fremden Dateinamen, und
Dateien, Segmente und PDF-Exporte eines fremden privaten Transkripts sind
nicht erreichbar.

### Eigenes Konto

Unter Einstellungen → **Mein Konto** ändern Sie Ihr Passwort (dabei werden
alle anderen angemeldeten Geräte abgemeldet) oder löschen Ihr Konto.

Beim Löschen eines Kontos gilt:

- **Private** Transkripte werden mitsamt Audiodateien gelöscht — sie gehörten
  nur dieser einen Person.
- **Freigegebene und öffentliche** Transkripte bleiben erhalten und gehen an
  den dienstältesten Administrator über. Sie sind Arbeitsmaterial anderer und
  sollen nicht unter deren Händen verschwinden.

Dasselbe passiert, wenn ein Administrator ein fremdes Konto löscht. Die
Anwendung nennt vor dem Löschen die betroffene Anzahl.

### Was sich sonst noch ändert

- Die **öffentliche API** (`/v1`) verlangt bei aktiver Nutzerverwaltung immer
  einen API-Schlüssel — sonst wäre die Anmeldung über diesen Weg umgehbar.
- Die Anmeldung läuft über ein Sitzungs-Cookie. Passwörter werden mit scrypt
  gehasht gespeichert, von Sitzungen nur eine Prüfsumme; im Klartext liegt
  weder das eine noch das andere in der Datenbank.
- **Reverse-Proxy mit TLS-Terminierung** ist der Normalfall und funktioniert:
  Verba liest das Schema des Browsers aus `X-Forwarded-Proto` und markiert
  das Cookie danach als `Secure` — die Verbindung vom Proxy zu Verba darf
  einfaches HTTP bleiben. Der Header wird nur von `127.0.0.1` akzeptiert;
  läuft der Proxy auf einem anderen Rechner, Verba mit
  `FORWARDED_ALLOW_IPS=<Proxy-IP>` starten oder in den Einstellungen
  `auth.cookie_secure` auf `always` setzen.

### Wieder ausschalten — und wieder ein

Unter Nutzerverwaltung → **Nutzerverwaltung deaktivieren**. Danach ist Verba
wieder für jeden offen, der die Adresse erreicht. Was dabei passiert:

- Alle laufenden Anmeldungen enden sofort.
- Die Konten bleiben mit ihren Passwörtern und Rollen erhalten.
- Eigentümer, Sichtbarkeiten und Freigaben bleiben in der Datenbank stehen —
  sie werden nur nicht mehr durchgesetzt. Ein privates Transkript ist also
  wieder für jeden erreichbar, aber es bleibt als privat gespeichert.
- Die öffentliche API (`/v1`) fällt auf ihre alte Regel zurück: offen,
  solange kein API-Schlüssel angelegt ist.

Zum Wiedereinschalten genügt derselbe Knopf — er heißt dann
**Nutzerverwaltung wieder aktivieren** und fragt nach nichts: Es wird kein
zweites Administratorkonto angelegt, alle melden sich mit ihrem bisherigen
Passwort an, und Eigentümer wie Sichtbarkeiten gelten wieder wie vorher.
Transkripte, die währenddessen ohne Nutzerverwaltung angelegt wurden, haben
keinen Eigentümer; sie gehen an den dienstältesten Administrator und bleiben
öffentlich, sperren also niemanden aus.

## Öffentliche API {#api}

Verba stellt eine OpenAI-kompatible Transkriptions-API bereit, mit der externe
Programme Audiodateien transkribieren können — Skripte, andere Server oder
alles, was mit dem OpenAI-SDK spricht.

- **Endpunkt:** `POST /v1/audio/transcriptions` (multipart, OpenAI-Format)
- **Antwortformate** über `response_format`: `json` (Standard), `text`, `srt`,
  `vtt` und `verbose_json` (mit Segmenten und Zeitstempeln)
- **Sprache:** optional über `language` (ISO-Code wie `de`), sonst automatische
  Erkennung
- **Modell:** `model=whisper-1` (oder weggelassen) nutzt das in den
  Einstellungen gewählte Whisper-Modell; ein konkreter Name wie `model=small`
  wählt für diese eine Anfrage ein anderes Modell
- **Aufbereitung:** `model=whisper-1+cleanup` liefert vom KI-Modell bereinigten
  Text (erfordert ein konfiguriertes LLM). `project_type=<schlüssel>` (z. B.
  `interview`) bereinigt zusätzlich mit dem Prompt dieses Transkripttyps. In
  `srt`/`vtt`/`verbose_json` bleiben die Segmente die rohen Whisper-Segmente —
  nur der Text ist bereinigt.
- Jede Anfrage läuft durch dieselbe faire Warteschlange wie die App und
  antwortet, sobald die Transkription fertig ist.

**API-Schlüssel:** In den Einstellungen unter „API" lassen sich Schlüssel
erstellen und löschen. Die **Bezeichnung** ist Pflicht — nur an ihr ist ein
Schlüssel später wiederzuerkennen, deshalb wird der Knopf zum Erstellen erst
aktiv, sobald das Feld etwas enthält. Sobald mindestens ein Schlüssel existiert, verlangt der
Endpunkt `Authorization: Bearer <Schlüssel>`; ohne Schlüssel ist die API offen
— das ist nur für rein lokale Nutzung gedacht. Jeder Schlüssel wird genau
einmal im Klartext angezeigt, danach ist nur noch sein Anfang sichtbar.

Beispiel mit curl:

```bash
curl -X POST http://localhost:8710/v1/audio/transcriptions \
  -H "Authorization: Bearer vb-IHRSCHLUESSEL" \
  -F "file=@aufnahme.mp3" \
  -F "language=de" \
  -F "response_format=srt"
```

Beispiel mit dem OpenAI-Python-SDK:

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8710/v1", api_key="vb-IHRSCHLUESSEL")
with open("aufnahme.mp3", "rb") as audio:
    result = client.audio.transcriptions.create(model="whisper-1", file=audio)
print(result.text)
```
