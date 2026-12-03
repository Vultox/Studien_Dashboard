
import json
from datetime import date
from pathlib import Path
from typing import Any

from fachmodell.enums import ModulStatus, Pruefungsart
from fachmodell.modul import Modul
from fachmodell.pruefungsleistung import Pruefungsleistung
from fachmodell.semester import Semester
from fachmodell.student import Student
from fachmodell.studiengang import Studiengang
from fachmodell.studienziel import (
    RegelstudienzeitZiel,
    SemesterEctsZiel,
    Studienziel,
)
from speicherung.datenspeicher import Datenspeicher


class JsonSpeicher(Datenspeicher):
    """Datenspeicher-Umsetzung"""

    def __init__(self, dateipfad: str | Path = "Dashboard.json") -> None:
        self._dateipfad = Path(dateipfad)

    # ------------ Öffentliche Schnittstelle: Speichern & Laden ------------

    def speichern(self, student: Student) -> None:

        """Speichert den gesamten Baum (ab Student) in UTF-8 als JSON-Datei.
            Mit `ensure_ascii=False` bleiben Umlaute in Modul- und Studiengangsnamen
            lesbar. Fehlende Zielordner werden bei Bedarf automatisch angelegt."""

        if not isinstance(student, Student):
            raise TypeError("Es kann nur ein Student gespeichert werden.")

        studiengang = student.studiengang
        daten = {
            "name": student.name,
            "matrikelnummer": student.matrikelnummer,
            "email": student.email,
            "studiengang": (
                self._studiengang_zu_dict(studiengang) if studiengang is not None else None
            ),
        }

        self._dateipfad.parent.mkdir(parents=True, exist_ok=True)
        with self._dateipfad.open("w", encoding="utf-8") as datei:
            json.dump(daten, datei, ensure_ascii=False, indent=2)

    def laden(self) -> Student | None:

        """Ab hier wird der Student-Baum geladen.
            None wird zurückgegeben, wenn noch keine Speicherdatei existiert oder die Datei
            beschädigt bzw. aus einer veralteten Version stammt, sodass die
            Anwendung kontrolliert in die Ersteinrichtung wechseln kann."""

        if not self._dateipfad.exists():
            return None

        try:
            with self._dateipfad.open("r", encoding="utf-8") as datei:
                daten = json.load(datei)

            sg_daten = daten.get("studiengang")
            return Student(
                name=daten["name"],
                matrikelnummer=daten["matrikelnummer"],
                email=daten["email"],
                studiengang=self._dict_zu_studiengang(sg_daten) if sg_daten is not None else None,)
        except (KeyError, ValueError, TypeError):
            # ValueError deckt in Python auch json.JSONDecodeError als Unterklasse ab
            return None


    # ------------ Speicherung: Objekte werden in  "Dicts" geschrieben ------------

    def _studiengang_zu_dict(self, studiengang: Studiengang) -> dict[str, Any]:
       return {"name": studiengang.name,
            "startdatum": studiengang.startdatum.isoformat(),
            "semester": [{"nummer": sem.nummer,"module": [self._modul_zu_dict(m) for m in sem.module],}
                for sem in studiengang.semester],
                    "ziele": [self._ziel_zu_dict(z) for z in studiengang.ziele]
            }

    @staticmethod
    def _modul_zu_dict(modul: Modul) -> dict[str, Any]:

        """Überführt ein Modul in JSON-kompatible typen.
        Enums werden über ihren Klartext-Wert (.value) und Datumswerte in
        (JJJJ-MM-TT) abgelegt."""

        leistung = modul.pruefungsleistung
        if leistung is not None:
            stichtag, bestanden = leistung.stichtag, leistung.bestanden_am
            leistung_dict = {"stichtag": stichtag.isoformat() if stichtag else None,
                "bestanden_am": bestanden.isoformat() if bestanden else None,}
        else:
            leistung_dict = None

        return {
            "name": modul.name,
            "ects": modul.ects,
            "pruefungsart": modul.pruefungsart.value,
            "status": modul.status.value,
            "pruefungsleistung": leistung_dict
        }

    @staticmethod
    def _ziel_zu_dict(ziel: Studienziel) -> dict[str, Any]:

        """Studienziel mit Kennungen werden gespeichert.
             Da JSON keine Klassentypen kennt, wird der Klassenname unter 'typ'
             gesichert, um beim Einlesen wieder die passende Unterklasse zu erzeugen."""

        if isinstance(ziel, RegelstudienzeitZiel):
            return {
                "typ": "RegelstudienzeitZiel",
                "bezeichnung": ziel.bezeichnung,
                "ziel_monate": ziel.ziel_monate,
                "gesamt_ects_ziel": ziel.gesamt_ects_ziel}
        if isinstance(ziel, SemesterEctsZiel):
            return {
                "typ": "SemesterEctsZiel",
                "bezeichnung": ziel.bezeichnung,
                "ects_pro_semester": ziel.ects_pro_semester
            }
        raise TypeError(f"Unbekannter Zieltyp beim Speichern: {type(ziel).__name__}")


    # ------------ Ladevorgang: "Dicts" werden wieder zu Objekte ------------

    def _dict_zu_studiengang(self, daten: dict[str, Any]) -> Studiengang:
        """Studiengang wird geladen"""
        semester_liste = [ Semester(nummer=sem["nummer"],
                module=[self._dict_zu_modul(m) for m in sem.get("module", [])]
        )
            for sem in daten.get("semester", [])
        ]
        return Studiengang(name=daten["name"],
            startdatum=date.fromisoformat(daten["startdatum"]),
            semester=semester_liste,
            ziele=[self._dict_zu_ziel(z) for z in daten.get("ziele", [])
        ])

    @staticmethod
    def _dict_zu_modul(daten: dict[str, Any]) -> Modul:
        """Modul wird geladen"""
        l_daten = daten.get("pruefungsleistung")
        leistung = None
        if l_daten is not None:
            stichtag_str = l_daten.get("stichtag")
            bestanden_str = l_daten.get("bestanden_am")
            leistung = Pruefungsleistung(
                stichtag=date.fromisoformat(stichtag_str) if stichtag_str else None,
                bestanden_am=date.fromisoformat(bestanden_str) if bestanden_str else None)

        return Modul(
            name=daten["name"],
            ects=daten["ects"],
            pruefungsart=Pruefungsart(daten["pruefungsart"]),
            status=ModulStatus(daten["status"]),
            pruefungsleistung=leistung,
        )

    @staticmethod
    def _dict_zu_ziel(daten: dict[str, Any]) -> Studienziel:
        """Ziele werden geladen"""
        typ = daten.get("typ")
        if typ == "RegelstudienzeitZiel":
            return RegelstudienzeitZiel(
                ziel_monate=daten["ziel_monate"],
                gesamt_ects_ziel=daten["gesamt_ects_ziel"],
                bezeichnung=daten["bezeichnung"],
            )
        if typ == "SemesterEctsZiel":
            return SemesterEctsZiel(
                ects_pro_semester=daten["ects_pro_semester"],
                bezeichnung=daten["bezeichnung"],
            )
        raise ValueError(f"Unbekannter Zieltyp in der JSON-Datei: {typ}")