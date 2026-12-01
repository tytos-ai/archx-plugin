# ArchX für Codex, Claude, Cursor, Antigravity & VS Code

Mit diesem Plugin arbeiten Codex, Claude Code, Claude Desktop, Cursor, Antigravity und VS Code (GitHub Copilot) mit dem **vollen Funktionsumfang Ihrer installierten ArchX-App**. Es sind exakt dieselben Fachwerkzeuge, Live-Integrationen und Arbeitsanweisungen wie in einem Gespräch in ArchX – passend zum Land und zur Sprache Ihres Büros:

- **Schweiz (inkl. Romandie & Tessin):** Ausmass aus Plänen und IFC, Offertvergleich mit Preisspiegel und Vergabeantrag, Offertanfrage bis Zusage, Kostenvoranschlag und Kostenschätzung nach BKP, Machbarkeitsstudie mit amtlichen Grundlagen, Baueingabe-Nachweis (Bauziffern, SIA 416), Baugesuch, Planprüfung mit Korrex, Baustellenfotos & Rapport, Aushubmengen aus Punktwolken, Grundrisse & masshaltige 2D-Pläne, 3D-Modell aus Plänen und ArchX-Hilfe.
- **Deutschland:** Aufmaß aus Plänen und IFC, Angebotsprüfung mit Preisspiegel und Vergabevorschlag (VOB/A), Leistungsverzeichnisse im GAEB-Format (X83/X84/X86), Kostenschätzung, Kostenberechnung und Kostenverfolgung nach DIN 276, GRZ, GFZ und BMZ nach BauNVO, Machbarkeitsstudien mit offenen Länderdaten, Planprüfung, Grundrisse, Baustellenfotos, Aushub, maßhaltige 2D-Pläne, 3D-Modell, Fachwissen zu HOAI, Bauantrag und Bauüberwachung sowie ArchX-Hilfe.
- **Österreich:** Eigenes Österreich-Paket (nie deutsche Ersatzregeln) für Angebotsprüfung, GAEB, Kosten, Pläne/IFC und Fachwissen.
- **Live-Integrationen (alle Länder, sobald in ArchX aktiv):**
  - **Live-CAD:** Direkte Steuerung von **Archicad**, **Revit**, **Vectorworks** und **AutoCAD** (Inspektion, Massen, Blätter/Layouts und sichere, rückgängig machbare Änderungen – Exporte strikt auf den Projektordner begrenzt).
  - **Native Dokumente & Sprache:** Lokale Texterkennung (OCR) für PDFs und Bilder, Offline-PDF-Umwandlung (Word/Excel/PowerPoint) und lokale Audio-Transkription von Bausitzungen ohne Upload.
  - **Büro-Kontext:** Direkt verbundene Büro-Konten (Mail, Kalender, Cloud-Dateien, Teams), Team-Skills des Büros und öffentlicher Ausschreibungs-Radar.
  - **Fertige Workflow-Prompts (MCP Prompts):** Vordefinierte Einstiege wie Offertvergleich, Archicad-Prüfung, Baueingabe-Nachweis, GAEB-LV, Baustellenrapport und Sitzungsprotokoll.

## Voraussetzungen

- ArchX auf dem Mac oder unter Windows, angemeldet, mit Lizenz oder laufendem Test ([architekten.frontierx.ch](https://architekten.frontierx.ch/archx/)).
- Land Ihres Büros in ArchX eingestellt (`ArchX › Einstellungen › Land`). Büros im Vereinigten Königreich, in den USA und international nutzen `archx-en` (siehe unten).
- Mindestens eine KI-App auf demselben Computer: **Codex** (App oder CLI), **Claude Code**, **Claude Desktop**, **Cursor**, **Antigravity** oder **VS Code**.

## Installation

### Codex (App oder CLI)

In der Codex-App bei den Plugins «Add marketplace» wählen, `tytos-ai/archx-plugin` eintragen und **ArchX** installieren. Oder im Terminal:

```bash
codex plugin marketplace add tytos-ai/archx-plugin
codex plugin add archx@frontierx
```

### Claude Code

In einer Claude-Code-Sitzung:

```text
/plugin marketplace add tytos-ai/archx-plugin
/plugin install archx@frontierx
```

### 1-Klick-Setup direkt in ArchX oder per Terminal (Codex, Claude, Cursor, Antigravity & VS Code)

**In der ArchX-App:** Öffnen Sie **Einstellungen › Zugriff › KI-Apps verbinden (Plugin)** und klicken Sie bei der gewünschten KI-App auf **«Verbinden»**. ArchX richtet den stabilen Starter, die ArchX-Skills und die MCP-Konfiguration automatisch ein (mit Backup) und bietet einen **«Verbindung testen»**-Button.

**Alternativ im Terminal** (läuft direkt mit der Python aus ArchX – keine Zusatzpakete nötig):

```bash
python3 scripts/archx-connect.py status
python3 scripts/archx-connect.py connect --host all
python3 scripts/archx-connect.py doctor
```

Der Connector legt automatisch eine permanente Kopie des Starters im ArchX-Datenordner ab (damit das Löschen eines Download-Ordners nichts bricht), installiert die passenden ArchX-Skills für Codex, Claude Code, Antigravity und Cursor (`.mdc`) und sichert jede Konfigurationsdatei vor Änderungen.

Einzelne Hosts verbinden oder trennen (`codex`, `claude-code`, `claude-desktop`, `cursor`, `antigravity`, `vscode`):

```bash
python3 scripts/archx-connect.py connect --host cursor --host claude-desktop
python3 scripts/archx-connect.py disconnect --host cursor
```

Danach eine neue Unterhaltung beginnen. Fragen Sie zum Beispiel: «Vergleiche die Offerten in diesem Ordner und erstelle Preisspiegel und Vergabeantrag.» oder „Prüfe die Angebote in diesem Ordner und erstelle Preisspiegel und Vergabevorschlag.“
Wechselt das Land des Büros in ArchX, beginnen Sie eine neue Unterhaltung: Die Werkzeuge des anderen Landes gelten erst dort.

Updates: `codex plugin marketplace upgrade frontierx` bzw. `/plugin marketplace update frontierx` in Claude Code. Neue Werkzeuge brauchen kein Plugin-Update – sie kommen automatisch mit jedem ArchX-Update.

## So funktioniert es

- **ArchX liefert, das Plugin verbindet.** ArchX öffnet beim Start einen privaten Anschluss auf Ihrem Computer. Das Plugin bringt Skills, Prompt-Vorlagen und einen kleinen Starter, der mit der Python aus ArchX läuft. Sonst braucht es nichts.
- **ArchX startet von selbst.** Läuft ArchX nicht, startet das Plugin es unsichtbar im Hintergrund. Das Fenster bleibt zu, bis Sie ArchX selbst öffnen.
- **Viele Unterhaltungen, keine Wartezeit.** Eine Unterhaltung hält die Verbindung zu ArchX nur, während sie arbeitet, und holt sie unbemerkt zurück, sobald sie ArchX wieder braucht. Auch ein Neustart von ArchX unterbricht keine Unterhaltung.
- **Lizenz, Daten & Sicherheit bleiben bei ArchX.** ArchX prüft bei jedem Projektwerkzeug die Lizenz; CAD-Exporte sind strikt auf den gewählten Projektordner begrenzt; verbundene Büro-Konten behandeln externe Mails/Chats strikt als Daten und verlangen vor dem Senden Ihre Bestätigung.
- **Rückfragen stellt Ihr KI-Host.** Lesende, ändernde und externe Werkzeuge sind per MCP-Annotation sauber gekennzeichnet.

## Diagnose & wenn etwas nicht geht

Mit dem eingebauten Selbsttest prüfen Sie Verbindung, ArchX-Version, Lizenz, verfügbare Werkzeuge und Prompts in Sekunden:

```bash
./archx/scripts/archx-mcp --doctor
# maschinenlesbar:
./archx/scripts/archx-mcp --doctor --json
```

Typische Meldungen:

- **«ArchX hat die Verbindung abgelehnt»:** ArchX startet noch oder alle Verbindungen sind belegt. Den Auftrag gleich noch einmal geben.
- **«Keine installierte ArchX-App gefunden»:** ArchX von [architekten.frontierx.ch](https://architekten.frontierx.ch/archx/) installieren und einmal öffnen.
- **«ArchX wurde gestartet, ist aber nicht erreichbar»:** ArchX einmal von Hand öffnen und anmelden.

Das Plugin läuft überall dort, wo Ihre KI lokal auf Ihrem Computer arbeitet (Codex, Claude Code, Claude Desktop, Cursor, Antigravity, VS Code). In ChatGPT oder claude.ai im Browser gibt es die lokalen ArchX-Werkzeuge nicht.

ArchX ist ein Produkt von FrontierX, TYTOS GmbH, Kriens.

---

## ArchX for Codex, Claude, Cursor, Antigravity & VS Code (UK, US & International)

With the plugin `archx-en`, Codex, Claude Code, Claude Desktop, Cursor, Antigravity and VS Code work with the **full capabilities of your installed ArchX app** in English, matching your practice's country:

- **United Kingdom (England, Wales, Scotland, Northern Ireland, Jersey):** permitted development check, householder application and Building Regulations, feasibility study, area schedule, cost plan, schedule of works and tender report, contract administration, site photographs, excavation from point clouds, reviewing drawings and checking consultants’ drawings, editing a floor plan, dimensioned 2D drawings, 3D models and ArchX help.
- **United States:** code and permit review, zoning feasibility, quantities and cost planning, area schedule and occupant load, bid leveling and bid packages, fee proposals, construction administration, phases and specifications, site photos and observation reports, reviewing drawings, editing a floor plan, CAD drawings in feet and inches, 3D models on the real site, excavation quantities and ArchX help.
- **International practices:** reading and measuring plans and IFC models, dimensioned 2D CAD, 3D models, drawing review, floor plans, site photos and excavation — always applying your practice's own country codes and standards, never UK or US rules as a substitute.
- **Live integrations (all countries, whenever enabled in ArchX):** live CAD control (**Archicad**, **Revit**, **Vectorworks**, **AutoCAD** with strict project-folder export boundaries), native local OCR and offline Office-to-PDF conversion, local offline audio transcription for meeting minutes, connected office accounts (mail, calendar, cloud files, Teams), team skills, tender radar and curated MCP workflow prompts.

Requirements: ArchX on Mac or Windows, signed in, with a licence/license or running trial; office country set in `ArchX › Settings › Country`; Codex, Claude Code, Claude Desktop, Cursor, Antigravity or VS Code on the same computer.

### Installation (Codex & Claude Code)

```bash
# Codex
codex plugin marketplace add tytos-ai/archx-plugin
codex plugin add archx-en@frontierx
```

```text
# Claude Code (inside a session)
/plugin marketplace add tytos-ai/archx-plugin
/plugin install archx-en@frontierx
```

### 1-Click Setup for Cursor, Claude Desktop, Antigravity, VS Code, Codex & Claude Code

```bash
python3 scripts/archx-connect.py status
python3 scripts/archx-connect.py connect --variant archx-en --host all
python3 scripts/archx-connect.py doctor --variant archx-en
```

Run `./archx-en/scripts/archx-mcp --doctor` at any time to verify live connectivity, licence status, tools and prompts.
New tools need no plugin update — they arrive automatically with every ArchX update.
