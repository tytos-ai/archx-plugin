---
name: cad-live
description: Direct live control of open CAD and BIM software through ArchX – Archicad (Tapir/JSON API), Autodesk Revit, Vectorworks and AutoCAD: inspect connection status, read selections, elements, rooms, properties, classifications, layers and views, audit quantities and model quality, publish drawings/sheets, and perform safe, undoable edits. Use whenever the user wants to inspect, query, export from or modify a live CAD or BIM model.
---

# ArchX Live CAD (Archicad, Revit, Vectorworks, AutoCAD)

Through the installed ArchX app, you can work directly inside the practice's running CAD or BIM application with the same tools and safety guardrails as inside the ArchX desktop app.

1. **Load instructions first:** Call `archx_anleitung` with `general` and the relevant CAD topic (`archicad`, `revit`, `vectorworks` or `autocad`). Call `archx_status` to check which live CAD bridges are currently active on this computer.
2. **Verify connection:** Start with the status tool (`archicad_status`, `revit_status`, `vectorworks_status` or `autocad_status`). If setup is not yet complete, follow the tool's setup flow (`*_setup` / `archicad_guide`) rather than guessing command syntax.
3. **Read before editing:** Inspect structure, current selection, layers, types, properties, classifications or views first. In Archicad, use `archicad_commands` and `archicad_guide` to confirm exact command names and parameters.
4. **Safe edits and project boundary:**
   - Every mutating action (`*_change`, `*_sheet`, `*_project`, `*_save`) requires `projectRoot` and a clear purpose.
   - File exports and imports are strictly confined to `projectRoot` in the plugin; never target paths outside the project folder.
   - After any edit, summarise exactly what changed, list generated output paths inside the project folder, and note how to revert immediately via `*_undo`.
5. **Evidence-backed checks:** Never claim visual or geometric verification without reading the actual model data or inspecting rendered output images.
