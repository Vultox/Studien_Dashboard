
import calendar
from datetime import date, timedelta

from fachmodell.modul import Modul
from fachmodell.semester import Semester
from fachmodell.studienziel import Studienziel


class Studiengang:
    """Verwaltet Stammdaten, Semester, Studienziele und Zeiträume."""

    def __init__(
        self,
        name: str,
        startdatum: date,
        semester: list[Semester] | None = None,
        ziele: list[Studienziel] | None = None,
    ) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Der Name des Studiengangs darf nicht leer sein.")
        if not isinstance(startdatum, date):
            raise ValueError("Das Startdatum muss ein gültiges Datum sein.")

        self._name = name.strip()
        self._startdatum = startdatum
        self._semester: list[Semester] = []
        self._ziele: list[Studienziel] = list(ziele) if ziele is not None \
            else []

        if semester is not None:
            for sem in semester:
                self.fuege_semester_hinzu(sem)


    # ------------ Eigenschaften ------------

    @property
    def name(self) -> str:
        return self._name

    @property
    def startdatum(self) -> date:
        return self._startdatum

    @property
    def semester(self) -> list[Semester]:
        """Alle Semester werden sortiert zurückgegeben (als Kopie), damit die interne Liste geschützt bleibt."""
        return sorted(self._semester, key=lambda s: s.nummer)

    @property
    def ziele(self) -> list[Studienziel]:
        return list(self._ziele)


    # ------------ Semester- & Modulverwaltung ------------

    def fuege_semester_hinzu(self, semester: Semester) -> None:
        """Erstellt neues Semester, wenn die Semesternummer noch nicht vergeben ist."""
        if not isinstance(semester, Semester):
            raise TypeError("Es können nur Semester hinzugefügt werden.")
        if any(s.nummer == semester.nummer for s in self._semester):
            raise ValueError(f"Semester {semester.nummer} existiert bereits.")
        self._semester.append(semester)

    def hole_semester(self, nummer: int) -> Semester | None:
        return next((s for s in self._semester if s.nummer == nummer), None)

    def verschiebe_modul(self, modul: Modul, ziel_semester: Semester) -> None:

        """ein Modul wird in ein anderes Semester umgehängt.
            Das Modul wird bewusst zuerst im Zielsemester eingefügt und erst danach
            im Quellsemester gelöscht. Falls im Zielsemester ein gleichnamiges
            Modul liegt, bricht die Methode mit ValueError ab, ohne Daten zu verlieren."""

        if ziel_semester not in self._semester:
            raise ValueError("Das Ziel-Semester gehört nicht zu diesem Studiengang.")
        quell_semester = next((s for s in self._semester if modul in s.module), None)
        if quell_semester is None:
            raise ValueError("Das Modul wurde in keinem Semester gefunden.")
        if quell_semester is ziel_semester:
            return

        ziel_semester.fuege_modul_hinzu(modul)
        quell_semester.entferne_modul(modul)


    # ------------ Auswertungen & Zeitberechnung ------------

    def berechne_erreichte_ects(self) -> int:
        """Alle ECTS-Punkte aller bestandenen Module über alle Semester werden hier summiert."""
        return sum(s.berechne_erreichte_ects() for s in self._semester)

    def berechne_verstrichene_monate(self, stichtag: date | None = None) -> int:

        """Rechnung der ganzen verstrichenen Monate seit Studienbeginn.
            Ein angefangener Monat zählt erst dann als voll, wenn der Kalendertag
            des Startdatums im aktuellen Monat bereits erreicht oder überschritten wurde."""

        heute = stichtag if stichtag is not None else date.today()
        if heute <= self._startdatum:
            return 0
        monate = (heute.year - self._startdatum.year) * 12 + (heute.month - self._startdatum.month)
        if heute.day < self._startdatum.day:
            monate -= 1
        return max(0, monate)

    def berechne_semester_start(self, semester: Semester) -> date:
        """Ermittelt das Startdatum eines Semesters im 6-Monats-Rhythmus ab Studienbeginn."""
        return self._addiere_monate(self._startdatum, (semester.nummer - 1) * 6)

    def berechne_semester_ende(self, semester: Semester) -> date:
        """Ermittelt den letzten Tag eines Semesters (einen Tag vor Beginn des Folgesemesters)."""
        naechster_start = self._addiere_monate(self._startdatum, semester.nummer * 6)
        return naechster_start - timedelta(days=1)

    @staticmethod
    def _addiere_monate(basis: date, monate: int) -> date:

        """ Monatsanzahl genau auf ein Datum addieren
        monthrange wird zur Begrenzung des Kalendertags genutzt, damit z. B. ein Start am
        31. Oktober nach sechs Monaten sauber auf den 30. April fällt, statt einen
        ValueError auszulösen."""

        gesamt = (basis.month - 1) + monate
        jahr = basis.year + gesamt // 12
        monat = gesamt % 12 + 1
        tag = min(basis.day, calendar.monthrange(jahr, monat)[1])
        return date(jahr, monat, tag)