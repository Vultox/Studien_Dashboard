
from fachmodell.enums import ModulStatus
from fachmodell.modul import Modul


class Semester:

    MAX_SEMESTER = 20
    # auf 20 Semester gedeckelt, damit keine utopischen Zahlen eingetragen werden können
    def __init__(self, nummer: int, module: list[Modul] | None = None) -> None:
        self._nummer = 1
        self.nummer = nummer
        self._module: list[Modul] = []
        if module is not None:
            for modul in module:
                self.fuege_modul_hinzu(modul)


    # ------------ Eigenschaften ------------

    @property
    def nummer(self) -> int:
        return self._nummer

    @nummer.setter
    def nummer(self, wert: int) -> None:
        # Obergrenze verhindert Tippfehler, lässt Studienverlängerungen aber zu
        if isinstance(wert, bool) or not isinstance(wert, int) or wert <= 0 or wert > self.MAX_SEMESTER:
            raise ValueError(f"Die Semesternummer muss zwischen 1 und 20 liegen.")
        self._nummer = wert

    @property
    def module(self) -> list[Modul]:
        """Nur eine Kopie der Module wird ausgegeben, damit die Quell-Liste geschützt bleibt."""
        return list(self._module)


    # ------------ Modulverwaltung & ECTS-Berechnung ------------

    def fuege_modul_hinzu(self, modul: Modul) -> None:
        """ Modul wird hier hinzugefügt und verhindert doppelte Modulnamen (unabhängig von Groß-/Kleinschreibung)."""
        if not isinstance(modul, Modul):
            raise TypeError("Es können nur Module hinzugefügt werden.")
        if any(m.name.lower() == modul.name.lower() for m in self._module):
            raise ValueError(f"Das Modul '{modul.name}' existiert in diesem Semester bereits.")
        self._module.append(modul)

    def entferne_modul(self, modul: Modul) -> None:
        if modul not in self._module:
            raise ValueError("Das angegebene Modul gehört nicht zu diesem Semester.")
        self._module.remove(modul)

    def berechne_erreichte_ects(self) -> int:
        """Summiert nur die erreichten ECTS-Punkte der Module mit dem Status 'Bestanden'."""
        return sum(m.ects for m in self._module if m.status == ModulStatus.BESTANDEN)