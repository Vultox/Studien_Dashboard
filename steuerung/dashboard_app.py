from datetime import date, datetime

from darstellung.dashboard_ui import DashboardUI
from fachmodell.enums import ModulStatus, Pruefungsart
from fachmodell.modul import Modul
from fachmodell.semester import Semester
from fachmodell.student import Student
from fachmodell.studiengang import Studiengang
from fachmodell.studienziel import RegelstudienzeitZiel, SemesterEctsZiel
from speicherung.datenspeicher import Datenspeicher


class DashboardApp:

    def __init__(self, speicher: Datenspeicher, ui: DashboardUI) -> None:
        self._speicher = speicher
        self._ui = ui
        self._student: Student | None = None
        self._aktuelles_semester: Semester | None = None


    # ------------ Programmstart  ------------

    def starten(self) -> None:
        # Gespeicherten Studienstand laden; falls nichts vorhanden ist, Ersteinrichtung starten
        self._student = self._speicher.laden()
        if self._student is None:
            self._ersteinrichtung()
        else:
            self._waehle_standard_semester()

        # Hauptschleife ausführen und bei Abbruch den aktuellen Stand sichern
        try:
            self._hauptschleife()
        except KeyboardInterrupt:
            self._speichern()
            self._ui.zeige_meldung("\nProgramm beendet. Daten wurden gespeichert.", "info")

    def _hauptschleife(self) -> None:
        student = self._student
        if student is None:
            return

        while True:
            # Dashboard sowie kontextabhängiges Menü rendern und Nutzerwahl einlesen
            hat_studiengang = student.studiengang is not None
            self._ui.zeige_dashboard(student, self._aktuelles_semester)
            self._ui.zeige_hauptmenue(hat_studiengang)
            auswahl = input("\nWas willst du tun > ").strip()

            # Globale Menüpunkte (Beenden & Profil) prüfen
            if auswahl == "0":
                self._speichern()
                self._ui.zeige_meldung("Daten gespeichert. Bis zum nächsten Mal!", "erfolg")
                break
            if auswahl == "3":
                self._profil_bearbeiten()
            # Ohne Studiengang ist nur das Anlegen eines Studiengangs erlaubt
            elif not hat_studiengang:
                if auswahl == "1":
                    self._studiengang_anlegen()
                else:
                    self._ui.zeige_meldung("Ungültige Auswahl.", "fehler")
                    self._pause()
            # Mit vorhandenem Studiengang wird das Menü freigeben
            else:
                if auswahl == "1":
                    self._module_verwalten()
                elif auswahl == "2":
                    self._semester_verwalten()
                elif auswahl == "9":
                    self._studiengang_loeschen()
                else:
                    self._ui.zeige_meldung("Ungültige Auswahl.", "fehler")
                    self._pause()


    # ------------ Einrichtung, Profil & Studiengang ------------

    def _ersteinrichtung(self) -> None:
        self._ui.bildschirm_leeren()
        self._ui.zeige_meldung("=== Willkommen im Studien-Dashboard ===", "info")
        self._ui.zeige_meldung("Es wurden noch keine Daten gefunden. Bitte Profil anlegen:\n", "info")

        # Stammdaten abfragen, bis die Validierung im Student-Modell erfolgreich ist
        while True:
            name = self._frage_text("Dein Name: ")
            matrikelnummer = self._frage_text("Matrikelnummer: ")
            email = self._frage_text("E-Mail-Adresse: ")
            try:
                self._student = Student(name=name, matrikelnummer=matrikelnummer, email=email)
                break
            except ValueError as fehler:
                self._ui.zeige_meldung(str(fehler), "fehler")

        # Profil speichern und optional direkt zur Studiengang-Anlage weiterleiten
        self._speichern()
        self._ui.zeige_meldung("\nProfil wurde angelegt!", "erfolg")
        if input("Möchtest du direkt deinen Studiengang anlegen? (j/n): ").strip().lower() == "j":
            self._studiengang_anlegen()

    def _profil_bearbeiten(self) -> None:
        student = self._student
        if student is None:
            return

        # Neue Werte abfragen; bei leerer Eingabe den bisherigen Wert beibehalten
        self._ui.zeige_meldung("\n--- Profil bearbeiten (Enter für unverändert) ---", "info")
        neuer_name = input(f"Name [{student.name}]: ").strip() or student.name
        neue_email = input(f"E-Mail [{student.email}]: ").strip() or student.email

        # Änderungen bestätigen und bei Erfolg dauerhaft speichern
        try:
            student.aktualisiere_profil(neuer_name, neue_email)
            self._speichern()
            self._ui.zeige_meldung("Profil aktualisiert.", "erfolg")
        except ValueError as fehler:
            self._ui.zeige_meldung(str(fehler), "fehler")
        self._pause()

    def _studiengang_anlegen(self) -> None:
        student = self._student
        if student is None:
            return

        # Rahmendaten und Studienziele (mit Standardwerten) abfragen
        self._ui.zeige_meldung("\n--- Studiengang anlegen ---", "info")
        name = self._frage_text("Name des Studiengangs (z. B. B.Sc. Angewandte KI): ")
        startdatum = self._frage_datum("Startdatum (TT.MM.JJJJ): ")
        if startdatum is None:
            return

        ziel_monate = self._frage_int("Regelstudienzeit in Monaten [36]: ", standard=36)
        gesamt_ects = self._frage_int("Gesamt-ECTS-Ziel [180]: ", standard=180)
        semester_ects = self._frage_int("ECTS-Ziel pro Semester [30]: ", standard=30)
        anzahl_semester = self._frage_int(
            "Anzahl Semester direkt anlegen [6]: ",
            max_wert=Semester.MAX_SEMESTER,
            standard=6
        )

        # Semester und Ziel-Strategien erzeugen, dem Studenten zuweisen und speichern
        semester_liste = [Semester(nummer=nr) for nr in range(1, anzahl_semester + 1)]
        ziele = [
            RegelstudienzeitZiel(ziel_monate=ziel_monate, gesamt_ects_ziel=gesamt_ects),
            SemesterEctsZiel(ects_pro_semester=semester_ects)
        ]
        student.studiengang = Studiengang(
            name=name,
            startdatum=startdatum,
            semester=semester_liste,
            ziele=ziele
        )
        self._aktuelles_semester = semester_liste[0]
        self._speichern()
        self._ui.zeige_meldung(f"Studiengang mit {anzahl_semester} Semestern angelegt.", "erfolg")
        self._pause()

    def _studiengang_loeschen(self) -> None:
        student = self._student
        if student is None or student.studiengang is None:
            return

        # Sicherheitsabfrage vor dem unwiderruflichen Löschen aller Studiengangsdaten
        studiengang = student.studiengang
        antwort = input(
            f"Studiengang '{studiengang.name}' inklusive aller Semester und Module löschen? (j/n): "
        ).strip().lower()
        if antwort == "j":
            student.entferne_studiengang()
            self._aktuelles_semester = None
            self._speichern()
            self._ui.zeige_meldung("Studiengang wurde gelöscht.", "erfolg")
        else:
            self._ui.zeige_meldung("Abgebrochen.", "info")
        self._pause()



    # ------------ Verwaltung: Semester & Module ------------

    def _semester_verwalten(self) -> None:
        student = self._student
        if student is None or student.studiengang is None:
            return

        # Vorhandene Semester anzeigen und Untermenü-Auswahl abfragen
        studiengang = student.studiengang
        vorhandene = ", ".join(f"S{s.nummer}" for s in studiengang.semester)
        self._ui.zeige_meldung(f"\nVorhandene Semester: {vorhandene}", "info")
        self._ui.zeige_meldung("[1] Semester wechseln   [2] Neues Semester anlegen   [0] Zurück", "info")
        wahl = input("Auswahl: ").strip()

        # Option 1: Aktives Semester für die Dashboard-Ansicht wechseln
        if wahl == "1":
            nummer = self._frage_int("Zu welcher Semesternummer wechseln? ")
            ziel = studiengang.hole_semester(nummer)
            if ziel is None:
                self._ui.zeige_meldung(f"Semester {nummer} existiert nicht.", "fehler")
            else:
                self._aktuelles_semester = ziel
                self._ui.zeige_meldung(f"Zu Semester {nummer} gewechselt.", "erfolg")
            self._pause()
        # Option 2: Neues Semester (mit nächster freier Nummer als Standard) anlegen
        elif wahl == "2":
            naechste_nr = min(
                Semester.MAX_SEMESTER,
                max((s.nummer for s in studiengang.semester), default=0) + 1
            )
            nummer = self._frage_int(
                f"Neue Semesternummer [{naechste_nr}]: ",
                max_wert=Semester.MAX_SEMESTER,
                standard=naechste_nr
            )
            try:
                neues_sem = Semester(nummer=nummer)
                studiengang.fuege_semester_hinzu(neues_sem)
                self._aktuelles_semester = neues_sem
                self._speichern()
                self._ui.zeige_meldung(f"Semester {nummer} angelegt und ausgewählt.", "erfolg")
            except ValueError as fehler:
                self._ui.zeige_meldung(str(fehler), "fehler")
            self._pause()

    def _module_verwalten(self) -> None:
        aktuelles_semester = self._aktuelles_semester
        if aktuelles_semester is None:
            return

        # Untermenü für Modul-Operationen im aktuell ausgewählten Semester anzeigen
        self._ui.zeige_meldung(
            f"\n--- Module verwalten (Semester {aktuelles_semester.nummer}) ---\n"
            "[1] Modul hinzufügen    [2] Modul bearbeiten\n"
            "[3] Modul verschieben   [4] Modul löschen   [0] Zurück",
            "info"
        )
        wahl = input("Auswahl: ").strip()

        if wahl == "1":
            self._modul_hinzufuegen()
        elif wahl == "2":
            self._modul_bearbeiten()
        elif wahl == "3":
            self._modul_verschieben()
        elif wahl == "4":
            self._modul_loeschen()



    # ------------ Modul-Aktionen: Hinzufügen, Bearbeiten, Verschieben, Löschen ------------

    def _modul_hinzufuegen(self) -> None:
        aktuelles_semester = self._aktuelles_semester
        if aktuelles_semester is None:
            return

        # Moduldaten abfragen (bei leerer ECTS-Eingabe wird 5 als Standard gesetzt, da fast alle Module 5 ECTS haben)
        self._ui.zeige_meldung(f"\n--- Neues Modul für Semester {aktuelles_semester.nummer} ---", "info")
        name = self._frage_text("Modulname: ")
        ects = self._frage_int("ECTS [5]: ", standard=5)
        pruefungsart = self._waehle_pruefungsart()
        stichtag = self._frage_datum(
            "Stichtag Prüfung/Abgabe (TT.MM.JJJJ, Enter zum Überspringen): ", optional=True
        )

        # Modul erzeugen, optionalen Stichtag hinterlegen und im Semester speichern
        try:
            modul = Modul(name=name, ects=ects, pruefungsart=pruefungsart)
            if stichtag is not None:
                modul.setze_stichtag(stichtag)
            aktuelles_semester.fuege_modul_hinzu(modul)
            self._speichern()
            self._ui.zeige_meldung(f"Modul '{modul.name}' hinzugefügt.", "erfolg")
        except ValueError as fehler:
            self._ui.zeige_meldung(str(fehler), "fehler")
        self._pause()

    def _modul_bearbeiten(self) -> None:
        modul = self._waehle_modul()
        if modul is None:
            return

        # Bearbeitungsoptionen für Status, Termine oder Stammdaten anzeigen
        self._ui.zeige_meldung(f"\n--- Modul bearbeiten: {modul.name} ---", "info")
        self._ui.zeige_meldung(
            "[1] Status auf 'Offen' setzen\n"
            "[2] Status auf 'In Bearbeitung' setzen\n"
            "[3] Als 'Bestanden' markieren\n"
            "[4] Stichtag (Prüfung/Abgabe) setzen / entfernen\n"
            "[5] Name / ECTS ändern\n"
            "[0] Abbrechen",
            "info"
        )
        wahl = input("Auswahl: ").strip()
        status_auswahl = {"1": ModulStatus.OFFEN, "2": ModulStatus.IN_BEARBEITUNG}

        # Gewählte Änderung am Modul durchführen und speichern
        try:
            if wahl in status_auswahl:
                modul.setze_status(status_auswahl[wahl])
                self._ui.zeige_meldung(f"Status auf '{modul.status.value}' gesetzt.", "erfolg")
            elif wahl == "3":
                datum = self._frage_datum("Bestanden am (TT.MM.JJJJ, Enter für heute): ", optional=True)
                modul.markiere_bestanden(datum if datum is not None else date.today())
                self._ui.zeige_meldung("Modul als bestanden markiert!", "erfolg")
            elif wahl == "4":
                datum = self._frage_datum(
                    "Neuer Stichtag Prüfung/Abgabe (TT.MM.JJJJ, Enter zum Entfernen): ",
                    optional=True
                )
                modul.setze_stichtag(datum)
                self._ui.zeige_meldung("Stichtag aktualisiert.", "erfolg")
            elif wahl == "5":
                modul.name = input(f"Neuer Name [{modul.name}]: ").strip() or modul.name
                modul.ects = self._frage_int(f"Neue ECTS [{modul.ects}]: ", standard=modul.ects)
                self._ui.zeige_meldung("Moduldaten aktualisiert.", "erfolg")
            else:
                return
            self._speichern()
        except ValueError as fehler:
            self._ui.zeige_meldung(str(fehler), "fehler")
        self._pause()

    def _modul_verschieben(self) -> None:
        student = self._student
        if student is None or student.studiengang is None:
            return

        # Modul auswählen und in ein existierendes Zielsemester verschieben
        studiengang = student.studiengang
        modul = self._waehle_modul()
        if modul is None:
            return

        ziel_nr = self._frage_int("Ziel-Semesternummer: ")
        ziel_sem = studiengang.hole_semester(ziel_nr)
        if ziel_sem is None:
            self._ui.zeige_meldung(f"Semester {ziel_nr} existiert nicht.", "fehler")
        else:
            studiengang.verschiebe_modul(modul, ziel_sem)
            self._speichern()
            self._ui.zeige_meldung(f"'{modul.name}' in Semester {ziel_nr} verschoben.", "erfolg")
        self._pause()

    def _modul_loeschen(self) -> None:
        aktuelles_semester = self._aktuelles_semester
        if aktuelles_semester is None:
            return

        # Modul auswählen und nach Bestätigung aus dem aktuellen Semester entfernen
        modul = self._waehle_modul()
        if modul is None:
            return

        if input(f"'{modul.name}' wirklich löschen? (j/n): ").strip().lower() == "j":
            aktuelles_semester.entferne_modul(modul)
            self._speichern()
            self._ui.zeige_meldung("Modul gelöscht.", "erfolg")
        self._pause()



    # ------------ Auswahl & Eingabe in Menüs ------------

    def _waehle_modul(self) -> Modul | None:
        aktuelles_semester = self._aktuelles_semester
        if aktuelles_semester is None:
            return None

        # Nummerierte Modulliste des aktuellen Semesters ausgeben
        module = aktuelles_semester.module
        if not module:
            self._ui.zeige_meldung("In diesem Semester gibt es noch keine Module.", "warnung")
            self._pause()
            return None

        self._ui.zeige_meldung("\nModul auswählen:", "info")
        for idx, modul in enumerate(module, start=1):
            print(f"  [{idx}] {modul.name} ({modul.ects} ECTS)")

        # Auswahl einlesen und in den 0-basierten Listenindex umrechnen
        nummer = self._frage_int("Nummer (0 zum Abbrechen): ", min_wert=0)
        if nummer == 0:
            return None
        if nummer > len(module):
            self._ui.zeige_meldung("Ungültige Modul-Nummer.", "fehler")
            self._pause()
            return None
        return module[nummer - 1]

    def _waehle_pruefungsart(self) -> Pruefungsart:
        # Alle Enum-Werte von Pruefungsart durchnummeriert anzeigen
        arten = list(Pruefungsart)
        self._ui.zeige_meldung("Prüfungsart wählen:", "info")
        for idx, art in enumerate(arten, start=1):
            print(f"  [{idx}] {art.value}")

        # Auswahl prüfen und das passende Enum-Mitglied zurückgeben
        while True:
            wahl = self._frage_int("Nummer: ", min_wert=1)
            if 1 <= wahl <= len(arten):
                return arten[wahl - 1]
            self._ui.zeige_meldung(f"Bitte eine Zahl zwischen 1 und {len(arten)} eingeben.", "fehler")

    def _frage_text(self, prompt: str) -> str:
        # Eingabe einlesen, Leerzeichen bereinigen und so lange wiederholen, bis Text vorliegt
        while True:
            eingabe = input(prompt).strip()
            if eingabe:
                return eingabe
            self._ui.zeige_meldung("Die Eingabe darf nicht leer sein.", "fehler")

    def _frage_int(
        self,
        prompt: str,
        min_wert: int = 1,
        max_wert: int | None = None,
        standard: int | None = None
    ) -> int:
        while True:
            # Roheingabe lesen und bei leerem Enter ggf. den Standardwert übernehmen
            roh = input(prompt).strip()
            if not roh and standard is not None:
                return standard

            # In Ganzzahl umwandeln und den erlaubten Wertebereich (Min/Max) prüfen
            try:
                wert = int(roh)
                if wert < min_wert:
                    self._ui.zeige_meldung(f"Bitte eine Zahl >= {min_wert} eingeben.", "fehler")
                    continue
                if max_wert is not None and wert > max_wert:
                    self._ui.zeige_meldung(f"Bitte eine Zahl <= {max_wert} eingeben.", "fehler")
                    continue
                return wert
            # Ungültige Eingaben (z. B. Buchstaben oder Dezimalzahlen) abfangen
            except ValueError:
                self._ui.zeige_meldung("Bitte eine gültige Ganzzahl eingeben.", "fehler")

    def _frage_datum(self, prompt: str, optional: bool = False) -> date | None:
        while True:
            # Eingabe einlesen und bei optionalen Datumsfeldern leeres Enter als None zulassen
            roh = input(prompt).strip()
            if not roh and optional:
                return None

            # Deutsches Datumsformat (TT.MM.JJJJ) inklusive gültiger Kalendertage prüfen
            try:
                return datetime.strptime(roh, "%d.%m.%Y").date()
            except ValueError:
                self._ui.zeige_meldung("Bitte das Datum im Format TT.MM.JJJJ eingeben.", "fehler")

    # ------------ Interne Zustandshilfe ------------

    def _waehle_standard_semester(self) -> None:

        """Das aktive Semester wird beim Start oder nach Änderungen auf das erste verfügbare Semester gesetzt.
            Falls noch kein Studiengang oder kein Semester existiert, wird None gesetzt,
             damit kein veraltetes Semester im Zustand stehen bleibt."""

        student = self._student
        if student is not None and student.studiengang is not None and student.studiengang.semester:
            self._aktuelles_semester = student.studiengang.semester[0]
        else:
            self._aktuelles_semester = None

    def _speichern(self) -> None:
        """_speichern sichert den aktuellen Studienstand dauerhaft, wenn ein Studentenprofil existiert."""
        if self._student is not None:
            self._speicher.speichern(self._student)

    @staticmethod
    def _pause() -> None:
        """Der Ablauf wird angehalten, damit Meldungen lesbar bleiben, bevor das Dashboard den Bildschirm leert."""
        input("\nWeiter mit Enter...")