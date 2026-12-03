
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fachmodell.semester import Semester
    from fachmodell.studiengang import Studiengang


class Studienziel(ABC):

    """Abstrakte Klasse für auswertbare Studienziele (Strategie-Muster).
        Definiert eine Schnittstelle, damit Zielarten
        (z. B. Gesamtstudium vs. Einzelsemester) im Dashboard gleich ausgewertet
        werden können """

    def __init__(self, bezeichnung: str) -> None:
        if not isinstance(bezeichnung, str) or not bezeichnung.strip():
            raise ValueError("Die Zielbezeichnung darf nicht leer sein.")
        self._bezeichnung = bezeichnung.strip()

    @property
    def bezeichnung(self) -> str:
        return self._bezeichnung

    @abstractmethod
    def berechne_fortschritt_prozent(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> float:
        """Zielerreichungsgrad zwischen 0.0 und 100.0."""

    @abstractmethod
    def ist_im_plan(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> bool:
        """Prüft, ob der aktuelle ECTS-Stand dem zeitlichen Soll-Verlauf entspricht."""


# ------------ Ziel 1: Gesamt-ECTS in Regelstudienzeit ------------


class RegelstudienzeitZiel(Studienziel):

    def __init__(
        self,
        ziel_monate: int = 36,
        gesamt_ects_ziel: int = 180,
        bezeichnung: str = "Regelstudienzeit") -> None:
        super().__init__(bezeichnung)
        # bool ausschließen, da bool in Python eine Unterklasse von int ist
        if isinstance(ziel_monate, bool) or not isinstance(ziel_monate, int) or ziel_monate <= 0:
            raise ValueError("Die Regelstudienzeit muss eine positive Monatszahl sein.")
        if (
            isinstance(gesamt_ects_ziel, bool)
            or not isinstance(gesamt_ects_ziel, int)
            or gesamt_ects_ziel <= 0
        ):
            raise ValueError("Das Gesamt-ECTS-Ziel muss positiv sein.")
        self._ziel_monate = ziel_monate
        self._gesamt_ects_ziel = gesamt_ects_ziel

    @property
    def ziel_monate(self) -> int:
        return self._ziel_monate

    @property
    def gesamt_ects_ziel(self) -> int:
        return self._gesamt_ects_ziel

    def berechne_fortschritt_prozent(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> float:
        """prozentualer Gesamtfortschritt, gedeckelt bei 100 %."""
        erreicht = studiengang.berechne_erreichte_ects()
        return min(100.0, (erreicht / self._gesamt_ects_ziel) * 100.0)

    def ist_im_plan(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> bool:

        """Hier werden die erreichten ECTS mit den bisher verstrichenen Monaten verglichen.
            Die verstrichenen Monate werden auf ziel_monate begrenzt, damit nach Ablauf
            der Regelstudienzeit kein unerreichbarer Soll-Wert über 100 % entsteht. """

        verstrichen = min(studiengang.berechne_verstrichene_monate(), self._ziel_monate)
        soll_ects = (verstrichen / self._ziel_monate) * self._gesamt_ects_ziel
        return studiengang.berechne_erreichte_ects() >= soll_ects


# ------------ Ziel 2: ECTS-Tempo im aktuellen Semester ------------


class SemesterEctsZiel(Studienziel):

    def __init__(
        self, ects_pro_semester: int = 30, bezeichnung: str = "Semester-Tempo"
    ) -> None:
        super().__init__(bezeichnung)
        if (
            isinstance(ects_pro_semester, bool)
            or not isinstance(ects_pro_semester, int)
            or ects_pro_semester <= 0
        ):
            raise ValueError("Das Semester-ECTS-Ziel (Zahl) muss positiv sein.")
        self._ects_pro_semester = ects_pro_semester

    @property
    def ects_pro_semester(self) -> int:
        return self._ects_pro_semester

    def berechne_fortschritt_prozent(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> float:
        """Fortschritt im gewählten Semester, gedeckelt bei 100 %."""
        if aktuelles_semester is None:
            return 0.0
        erreicht = aktuelles_semester.berechne_erreichte_ects()
        return min(100.0, (erreicht / self._ects_pro_semester) * 100.0)

    def ist_im_plan(
        self, studiengang: Studiengang, aktuelles_semester: Semester | None = None
    ) -> bool:

        """Hier wird auf den Tag genau geprüft, ob die ECTS im aktuellen Semester dem Zeitverlauf entsprechen.
            Liegt das Semester noch in der Zukunft (heute <= Startdatum), gilt es
             automatisch als im Plan."""

        if aktuelles_semester is None:
            return True

        start = studiengang.berechne_semester_start(aktuelles_semester)
        ende = studiengang.berechne_semester_ende(aktuelles_semester)
        heute = date.today()
        if heute <= start:
            return True

        gesamt_tage = max(1, (ende - start).days + 1)
        vergangen = min(gesamt_tage, (heute - start).days + 1)
        soll_ects = (vergangen / gesamt_tage) * self._ects_pro_semester
        return aktuelles_semester.berechne_erreichte_ects() >= soll_ects