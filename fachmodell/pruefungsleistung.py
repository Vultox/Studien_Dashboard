
from datetime import date


class Pruefungsleistung:
    """Speichert optionale Prüfungstermine eines Moduls."""

    def __init__(
        self, stichtag: date | None = None, bestanden_am: date | None = None
    ) -> None:
        self._stichtag: date | None = None
        self._bestanden_am: date | None = None
        self.stichtag = stichtag
        self.bestanden_am = bestanden_am

    @property
    def stichtag(self) -> date | None:
        return self._stichtag

    @stichtag.setter
    def stichtag(self, wert: date | None) -> None:
        if wert is not None and not isinstance(wert, date):
            raise ValueError("Der Stichtag muss ein gültiges Datum sein.")
        self._stichtag = wert

    @property
    def bestanden_am(self) -> date | None:
        return self._bestanden_am

    @bestanden_am.setter
    def bestanden_am(self, wert: date | None) -> None:
        if wert is not None and not isinstance(wert, date):
            raise ValueError("Das Bestehensdatum muss ein gültiges Datum sein.")
        self._bestanden_am = wert