---
name: cad-live
description: Direktes Arbeiten in laufenden CAD- und BIM-Programmen über ArchX – Archicad (Tapir/JSON-API), Autodesk Revit, Vectorworks und AutoCAD: Modellstatus prüfen, Auswahl/Elemente/Räume/Eigenschaften/Layer/Ansichten lesen, Massen und Qualitäten prüfen, Pläne/Layouts/Blätter ausgeben und sichere, rückgängig machbare Modelländerungen durchführen. Verwenden, wenn der Nutzer am offenen CAD- oder BIM-Modell arbeiten, etwas darin prüfen, zählen, exportieren oder ändern möchte.
---

# ArchX Live-CAD (Archicad, Revit, Vectorworks, AutoCAD)

Über die installierte ArchX-App kannst du direkt mit dem offenen CAD-/BIM-Programm des Büros arbeiten – mit denselben Werkzeugen und Sicherheitsregeln wie in der App.

1. **Anleitung laden:** Rufe zuerst `archx_anleitung` mit `allgemein` und dem passenden CAD-Thema (`archicad`, `revit`, `vectorworks` oder `autocad`) auf. Prüfe mit `archx_status`, welche CAD-Integrationen auf diesem Computer aktiv sind.
2. **Verbindung prüfen:** Starte immer mit dem Status-Werkzeug (`archicad_status`, `revit_status`, `vectorworks_status` oder `autocad_status`). Ist ein Programm noch nicht eingerichtet, folge der jeweiligen Einrichtungs-Anleitung (`*_einrichten` / `archicad_anleitung`), statt Befehle zu raten.
3. **Erst lesen, dann handeln:** Lies zuerst Struktur, Auswahl, Ebenen/Layer, Typen, Eigenschaften, Klassifizierungen oder Ansichten. Bei Archicad hilft `archicad_befehle` und `archicad_anleitung`, um die exakten Befehle und Parameter zu prüfen.
4. **Sichere Änderungen & Projektgrenze:**
   - Jede Schreiboperation (`*_aendern`, `*_blatt`, `*_projekt`, `*_speichern`) braucht `projectRoot` und einen klaren, nachvollziehbaren Zweck.
   - Dateiexporte und -importe sind im Plugin aus Sicherheitsgründen strikt auf den Projektordner (`projectRoot`) beschränkt – lege niemals Pfade ausserhalb des Projekts an.
   - Berichte nach jeder Änderung präzise, welche Elemente oder Blätter geändert wurden, wo Exporte im Projektordner liegen und wie die Änderung mit `*_rueckgaengig` sofort rückgängig gemacht werden kann.
5. **Keine ungeprüften Behauptungen:** Behaupte nie eine geometrische oder optische Kontrolle, die nicht aus real gelesenen Daten oder gerenderten Bildauszügen belegt ist.
