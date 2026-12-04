# Studien-Dashboard – Installations- und Testanleitung

**GitHub-Repository:** (https://github.com/Vultox/Studien_Dashboard.git)

Ein konsolenbasiertes Studien-Dashboard in Python zur Verwaltung des eigenen Studiengangs mit vollem Fokus auf das richtige pacing im Fernstudium.

<img width="1081" height="913" alt="{B84A96ED-E8AC-4E5B-9A70-8AB77B156D07}" src="https://github.com/user-attachments/assets/1e71025d-46dd-41a8-bad5-d9afebbb047f" />

___________________________________Screenshot aus CMD des Dashboards_ _____________________________

## Systemvoraussetzungen

- **Betriebssystem:** Windows 10 / 11 (auch unter macOS und Linux lauffähig)
- **Python:** Version **3.11 (getestet mit 3.14.7) oder neuer** (inkl. `pip`)
- **IDE**: empfohlen wird das Programm _PyCharm_ 
(Download: ([HIER](https://www.jetbrains.com/de-de/pycharm/download/)))
- **Externe Bibliothek:** `rich` (in `requirements.txt` hinterlegt)



## Projekt herunterladen

1. Repository auf GitHub öffnen und über **Code → Download ZIP** herunterladen (oder per `git clone https://github.com/Vultox/Studien_Dashboard.git` klonen).
2. Die ZIP-Datei in einen beliebigen Ordner entpacken.

---

## Startoption A: Schnellstart unter Windows (1 Klick ohne IDE)

Für einen sofortigen Test ohne manuelle Einrichtung:

1. Im entpackten Projektordner die Datei **`start.bat`** per **Doppelklick** starten.
   - *Hinweis:* Falls Windows SmartScreen beim ersten Start nachfragt, auf **Weitere Informationen → Trotzdem ausführen** klicken.
2. Das Skript erstellt beim ersten Aufruf automatisch eine virtuelle Umgebung (`.venv`), installiert `rich` und startet direkt die Ersteinrichtung des Dashboards (`main.py`).

Hinweis: Sobald das Profil angelegt wurde, wird eine Json Datei erstellt, die als "Save-Datei" im Haupt-Archiv liegt (Dashboard.json)
> [!Important]
> Sobald das Profil angelegt wurde, wird eine Json Datei erstellt, die als "Save-Datei" im Haupt-Archiv liegt (Dashboard.json)
---

## Startoption B: Projekt in PyCharm öffnen

1. **PyCharm** öffnen (falls noch nicht vorhanden: kostenlose *PyCharm Community Edition* von JetBrains installieren).
2. Über **File → Open** den entpackten Ordner `Studien_Dashboard` auswählen.
3. PyCharm erkennt die `requirements.txt` automatisch und bietet oben rechts oder per Pop-up an, eine virtuelle Umgebung (`.venv`) einzurichten und `rich` zu installieren – dies mit **OK / Install** bestätigen.
> [!NOTE]
> **Wichtig für die Konsolenausgabe:** Oben rechts neben dem Play-Button auf die Run-Konfiguration klicken → **Edit Configurations... → Modify options → Emulate terminal in output console** aktivieren (damit Farben und Bildschirmaktualisierungen in PyCharm sauber dargestellt werden).

5. Die Datei **`main.py`** öffnen und über den grünen **Run-Button** starten.

---

## Kurzer Testablauf 

Beim ersten Start wird automatisch die Ersteinrichtung geöffnet:

1. Beliebigen Namen, Matrikelnummer und E-Mail-Adresse eingeben .
2.  Abfrage mit `j` bestätigen, Studiengangsnamen und Startdatum eingeben. Die vorgeschlagenen Standardwerte lassen sich direkt mit **Enter** übernehmen.
3.  Im Hauptmenü **`1` (Module verwalten) → `1` (Modul hinzufügen)** wählen, Modulnamen eingeben, 5 ECTS mit **Enter** bestätigen und Prüfungsart auswählen. Über **`2` (Modul bearbeiten) → `3` (Als Bestanden markieren)** aktualisiert sich der Fortschritt im Dashboard.
4.  Anwendung mit **`0`** beenden und erneut starten – der Studienstand wird automatisch aus der erzeugten Datei `Dashboard.json` geladen.

---

## Projektstruktur

```text
Studien_Dashboard/
├── main.py                     # Start der Anwendung
├── start.bat                   # 1-Klick-Startskript für Windows
├── requirements.txt            # Abhängigkeiten (rich)
├── fachmodell/                
│   ├── enums.py                # Aufzählungen Modulstatus und Prüfungsarten
│   ├── modul.py                # Moduldaten 
│   ├── pruefungsleistung.py    # persönliche Stichtag-festsetzung
│   ├── semester.py             # Semester- und Modulverwaltung 
│   ├── student.py              # Profildaten des Studierenden
│   ├── studiengang.py          # Studiengang
│   └── studienziel.py          # Zielberechnungen 
├── speicherung/               
│   ├── datenspeicher.py        # Speicher-Schnittstelle
│   └── json_speicher.py        # Speichern und Laden der lokalen Datei
├── darstellung/                
│   └── dashboard_ui.py         # Formatierte Ausgabe (Kacheloptik)
└── steuerung/                  
    └── dashboard_app.py        # Menüführung
```
