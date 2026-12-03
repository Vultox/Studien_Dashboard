
from datetime import date

from fachmodell.enums import ModulStatus, Pruefungsart
from fachmodell.pruefungsleistung import Pruefungsleistung


class Modul:

    def __init__(
        self,
        name: str,
        ects: int,
        pruefungsart: Pruefungsart,
        status: ModulStatus = ModulStatus.OFFEN,
        pruefungsleistung: Pruefungsleistung | None = None,
    ) -> None:
        self._name = ""
        self._ects = 1
        self._pruefungsart = Pruefungsart.KLAUSUR
        self.name = name
        self.ects = ects
        self.pruefungsart = pruefungsart

        if not isinstance(status, ModulStatus):
            raise ValueError("Ungültiger Modulstatus.")
        self._status = status
        self._pruefungsleistung = pruefungsleistung

    # ------------ Eigenschaften & Bestätigung ------------

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, wert: str) -> None:
        if not isinstance(wert, str) or not wert.strip():
            raise ValueError("Der Modulname darf nicht leer sein.")
        self._name = wert.strip()

    @property
    def ects(self) -> int:
        return self._ects

    @ects.setter
    def ects(self, wert: int) -> None:
        if isinstance(wert, bool) or not isinstance(wert, int) or wert <= 0:
            raise ValueError("Die ECTS-Punkte müssen eine positive Ganzzahl sein.")
        self._ects = wert

    @property
    def pruefungsart(self) -> Pruefungsart:
        return self._pruefungsart

    @pruefungsart.setter
    def pruefungsart(self, wert: Pruefungsart) -> None:
        if not isinstance(wert, Pruefungsart):
            raise ValueError("Ungültige Prüfungsart.")
        self._pruefungsart = wert

    @property
    def status(self) -> ModulStatus:
        return self._status

    @property
    def pruefungsleistung(self) -> Pruefungsleistung | None:
        return self._pruefungsleistung

    # ------------ Status- & Terminsteuerung ------------

    def setze_status(self, neuer_status: ModulStatus) -> None:

        """Wird ein Modul auf 'Offen' oder 'In Bearbeitung' zurückgesetzt, wird ein
            eventuelles Bestehensdatum entfernt, ein eingetragener Stichtag bleibt
            aber erhalten. Sind danach keine Termine mehr gesetzt, wird das
            Pruefungsleistung-Objekt auf None bereinigt."""

        if not isinstance(neuer_status, ModulStatus):
            raise ValueError("Ungültiger Modulstatus.")
        self._status = neuer_status

        leistung = self._pruefungsleistung
        if neuer_status == ModulStatus.BESTANDEN:
            if leistung is None:
                self._pruefungsleistung = Pruefungsleistung(bestanden_am=date.today())
            elif leistung.bestanden_am is None:
                leistung.bestanden_am = date.today()
        elif leistung is not None:
            leistung.bestanden_am = None
            if leistung.stichtag is None:
                self._pruefungsleistung = None

    def markiere_bestanden(self, bestanden_am: date | None = None) -> None:

        """Hier wird das Modul auf 'Bestanden' gesetzt und speichert das Datum ( Standard: heute) mit.
            Ein bereits hinterlegter Stichtag bleibt dabei in `Prüfungsleistung` erhalten."""

        datum = bestanden_am if bestanden_am is not None else date.today()
        self._status = ModulStatus.BESTANDEN
        leistung = self._pruefungsleistung
        if leistung is None:
            self._pruefungsleistung = Pruefungsleistung(bestanden_am=datum)
        else:
            leistung.bestanden_am = datum

    def setze_stichtag(self, stichtag: date | None) -> None:

        """Wird der Stichtag entfernt (None) und liegt auch kein Bestehensdatum vor,
             wird das leere Prüfungsleistung-Objekt wieder auf None gesetzt."""

        leistung = self._pruefungsleistung
        if stichtag is None:
            if leistung is not None:
                leistung.stichtag = None
                if leistung.bestanden_am is None:
                    self._pruefungsleistung = None
        elif leistung is None:
            self._pruefungsleistung = Pruefungsleistung(stichtag=stichtag)
        else:
            leistung.stichtag = stichtag