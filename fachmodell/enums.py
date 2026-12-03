"""Aufzählung Modulstatus und Prüfungsarten."""

from enum import Enum


class ModulStatus(Enum):

    OFFEN = "Offen"
    IN_BEARBEITUNG = "In Bearbeitung"
    BESTANDEN = "Bestanden"


class Pruefungsart(Enum):


    KLAUSUR = "Klausur"
    PORTFOLIO = "Portfolio"
    HAUSARBEIT = "Hausarbeit"
    FALLSTUDIE = "Fallstudie"
    PRAESENTATION = "Präsentation"
    ADVANCED_WORKBOOK = "Advanced Workbook"