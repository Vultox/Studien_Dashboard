
import os
from datetime import date

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align

from fachmodell.enums import ModulStatus
from fachmodell.modul import Modul
from fachmodell.semester import Semester
from fachmodell.student import Student
from fachmodell.studiengang import Studiengang
from fachmodell.studienziel import RegelstudienzeitZiel, SemesterEctsZiel


class DashboardUI:

    _STATUS_SYMBOLE = {
        ModulStatus.BESTANDEN: "[green][✓][/green]",
        ModulStatus.IN_BEARBEITUNG: "[yellow][~][/yellow]",
        ModulStatus.OFFEN: "[dim][ ][/dim]"
    }

    _MELDUNGSFARBEN = {"info": "cyan", "erfolg": "green", "warnung": "yellow", "fehler": "red"}

    def __init__(self) -> None:
        self._console = Console(width=88, force_terminal=True, color_system="truecolor")
        # force_terminal erzwingt ANSI-Farbausgabe in Rich, auch ohne aktive Terminal-Emulation in der IDE


    # ------------ Ausgabe-Methoden ------------

    def bildschirm_leeren(self) -> None:
        """Löscht den Konsoleninhalt plattformabhängig."""
        os.system("cls" if os.name == "nt" else "clear")

    def zeige_dashboard(self, student: Student, aktuelles_semester: Semester | None) -> None:
        """ Dashboard-Ansicht wird hier aufgebaut und fängt fehlende Daten mit Hinweisen ab."""
        self.bildschirm_leeren()
        self._zeige_kopf_panel(student)

        studiengang = student.studiengang
        if studiengang is None:
            hinweis = "Es ist noch kein Studiengang hinterlegt.\nWähle [1], um einen Studiengang anzulegen."
            self._console.print(Panel(hinweis, title="Hinweis", border_style="yellow"))
            return
        if aktuelles_semester is None:
            self._console.print(
                Panel("Für diesen Studiengang wurden noch keine Semester angelegt.",
                      title="Hinweis", border_style="yellow")
            )
            return

        self._zeige_ziel_boxen(studiengang, aktuelles_semester)
        self._zeige_semester_uebersicht(studiengang, aktuelles_semester)
        self._zeige_modulliste(aktuelles_semester)

    def zeige_hauptmenue(self, hat_studiengang: bool) -> None:
        """Nur Kontextbasiertes Menü wird angezeigt ."""
        raster = Table.grid(padding=(0, 4))
        raster.add_column()
        raster.add_column()

        zeilen = (
            [
                ("[bold cyan][1][/bold cyan] Module verwalten", "[bold cyan][2][/bold cyan] Semester verwalten"),
                ("[bold cyan][3][/bold cyan] Profil", "[bold red][9][/bold red] Studiengang löschen")
            ]
            if hat_studiengang
            else [("[bold cyan][1][/bold cyan] Studiengang anlegen", "[bold cyan][3][/bold cyan] Profil")]
        )
        for links, rechts in zeilen:
            raster.add_row(links, rechts)
        raster.add_row("[bold cyan][0][/bold cyan] Beenden", "")
        self._console.print(raster)

    def zeige_meldung(self, text: str, typ: str = "info") -> None:
        farbe = self._MELDUNGSFARBEN.get(typ, "white")
        self._console.print(f"[{farbe}]{text}[/{farbe}]")



    # ------------ Dashboard-Bereiche: Kopf & Ziel-Kacheln ------------

    def _zeige_kopf_panel(self, student: Student) -> None:
        """oberste Kopf-Kachel"""
        kopf = Table.grid(expand=True)
        kopf.add_column(justify="left")
        kopf.add_column(justify="right")
        kopf.add_row(f"[bold]Hallo, {student.name}[/bold]", f"[cyan]{self._datum(date.today())}[/cyan]")

        studiengang = student.studiengang
        sg_text = (
            f"[bold green]{studiengang.name}[/bold green]"
            if studiengang is not None
            else "[yellow]Kein Studiengang hinterlegt[/yellow]"
        )

        inhalt = Table.grid(expand=True)
        inhalt.add_row(kopf)
        inhalt.add_row(f"Matrikelnr: [cyan]{student.matrikelnummer}[/cyan]  •  E-Mail: {student.email}")
        inhalt.add_row(sg_text)
        self._console.print(Panel(inhalt, border_style="bright_blue", box=box.ROUNDED))

    def _zeige_ziel_boxen(self, studiengang: Studiengang, aktuelles_semester: Semester) -> None:
        """zwei Ziel-Kacheln (Gesamt und Semester) auf gleicher Höhe."""
        regel_ziel = next((z for z in studiengang.ziele if isinstance(z, RegelstudienzeitZiel)), RegelstudienzeitZiel())
        sem_ziel = next((z for z in studiengang.ziele if isinstance(z, SemesterEctsZiel)), SemesterEctsZiel())

        # Linke Kachel: Regelstudienzeit
        erreicht_ges = studiengang.berechne_erreichte_ects()
        prozent_ges = regel_ziel.berechne_fortschritt_prozent(studiengang, aktuelles_semester)
        im_plan_ges = regel_ziel.ist_im_plan(studiengang, aktuelles_semester)
        verstrichen = studiengang.berechne_verstrichene_monate()
        dauer = f"{regel_ziel.ziel_monate // 12} J" if regel_ziel.ziel_monate % 12 == 0 else f"{regel_ziel.ziel_monate} Mon."

        box_links = Table.grid(padding=(0, 1))
        for zeile in (
            f"Fortschritt: [bold]{erreicht_ges}/{regel_ziel.gesamt_ects_ziel} ECTS[/bold]",
            Text.assemble(self._erstelle_balken(prozent_ges, im_plan_ges), f" ({prozent_ges:.0f}%)"),
            "",
            f"Verstrichen: {verstrichen}/{regel_ziel.ziel_monate} Monate",
            f"Restzeit   : {max(0, regel_ziel.ziel_monate - verstrichen)} Monate",
            f"Prognose   : {'[green]Im Plan[/green]' if im_plan_ges else '[yellow]Rückstand[/yellow]'}",
            ""
        ):
            box_links.add_row(zeile)

        # Rechte Kachel: Semester-Tempo
        erreicht_sem = aktuelles_semester.berechne_erreichte_ects()
        ects_soll = sem_ziel.ects_pro_semester
        prozent_sem = sem_ziel.berechne_fortschritt_prozent(studiengang, aktuelles_semester)
        im_plan_sem = sem_ziel.ist_im_plan(studiengang, aktuelles_semester)

        box_rechts = Table.grid(padding=(0, 1))
        for zeile in (
            f"Aktuell : [bold cyan]Semester {aktuelles_semester.nummer}[/bold cyan]",
            f"Erreicht: [bold]{erreicht_sem}/{ects_soll} ECTS[/bold]",
            Text.assemble(self._erstelle_balken(prozent_sem, im_plan_sem), f" ({prozent_sem:.0f}%)"),
            "",
            f"To do   : {max(0, ects_soll - erreicht_sem)} ECTS",
            f"Frist   : {self._datum(studiengang.berechne_semester_ende(aktuelles_semester))}",
            f"Beginn  : {self._datum(studiengang.berechne_semester_start(aktuelles_semester))}"
        ):
            box_rechts.add_row(zeile)

        raster = Table.grid(expand=True)
        raster.add_column(ratio=1)
        raster.add_column(ratio=1)
        raster.add_row(
            Panel(Align.center(box_links), title=f"Ziel 1: Regelstudienzeit ({dauer})", border_style="cyan",
                  box=box.ROUNDED),
            Panel(Align.center(box_rechts), title=f"Ziel 2: Semester-Tempo ({ects_soll} ECTS)", border_style="cyan",
                  box=box.ROUNDED)
        )
        self._console.print(raster)



    # ------------ Dashboard-Bereiche: Semester-Übersicht & Modulliste ------------

    def _zeige_semester_uebersicht(self, studiengang: Studiengang, aktuelles_semester: Semester) -> None:
        """Stellt alle Semester paarweise passend zur Kachelbreite dar."""
        ects_soll = next(
            (z.ects_pro_semester for z in studiengang.ziele if isinstance(z, SemesterEctsZiel)), 30
        )
        semester = studiengang.semester

        tabelle = Table.grid(padding=(0, 2))
        tabelle.add_column()
        tabelle.add_column()

        for i in range(0, len(semester), 2):
            links = self._semester_zeile(semester[i], ects_soll, aktuelles_semester.nummer)
            rechts = (
                self._semester_zeile(semester[i + 1], ects_soll, aktuelles_semester.nummer)
                if i + 1 < len(semester)
                else Text("")
            )
            tabelle.add_row(links, rechts)

        titel = f"Semester-Übersicht (Ziel: je {ects_soll} ECTS)"
        self._console.print(Panel(Align.center(tabelle), title=titel, border_style="blue", box=box.ROUNDED))

    def _zeige_modulliste(self, semester: Semester) -> None:
        """Auflistung der Module des gewählten Semesters mit einzeiligen Status- und Prüfungsartspalten."""
        tabelle = Table(box=None, show_header=False, expand=True, padding=(0, 1))
        tabelle.add_column("Status", width=4, no_wrap=True)
        tabelle.add_column("Modul", ratio=4)
        tabelle.add_column("Prüfungsart", min_width=18, no_wrap=True)
        tabelle.add_column("ECTS", justify="right", width=8)
        tabelle.add_column("Termin", justify="right", width=18, style="dim")

        #falls noch kein Eintrag in Modul-Kachel ist:
        if not semester.module:
            tabelle.add_row("", "[dim]Noch keine Module in diesem Semester.[/dim]", "", "", "")
        else:
            for modul in semester.module:
                tabelle.add_row(
                    self._STATUS_SYMBOLE[modul.status],
                    modul.name,
                    modul.pruefungsart.value,
                    f"{modul.ects} ECTS",
                    self._termin_text(modul)
                )

        titel = f"Module im aktuellen Semester (S{semester.nummer})"
        self._console.print(Panel(tabelle, title=titel, border_style="white", box=box.ROUNDED))
        self._console.print(
            "Legende: [green][✓][/green] Bestanden   "
            "[yellow][~][/yellow] In Bearbeitung   "
            "[dim][ ][/dim] Offen\n"
        )



    # ------------ Formatierung ------------

    def _semester_zeile(self, semester: Semester, ects_soll: int, aktiv_nr: int) -> Text:
        erreicht = semester.berechne_erreichte_ects()
        prozent = min(100.0, (erreicht / ects_soll) * 100.0) if ects_soll > 0 else 0.0
        stil = "bold cyan" if semester.nummer == aktiv_nr else "bold"

        zeile = Text()
        zeile.append(f"S{semester.nummer:<2} ", style=stil)
        zeile.append(self._erstelle_balken(prozent, erreicht >= ects_soll, breite=24))
        zeile.append(f" {erreicht:>2}/{ects_soll}")
        return zeile

    @staticmethod
    def _erstelle_balken(prozent: float, im_plan: bool, breite: int = 18) -> Text:
        """Fortschrittsbalken und begrenzt Werte auf 0–100 %, damit nichts überläuft."""
        gefuellt = max(0, min(breite, int(round((prozent / 100.0) * breite))))
        balken = Text("[")
        balken.append("█" * gefuellt, style="green" if im_plan else "yellow")
        balken.append("░" * (breite - gefuellt), style="dim")
        balken.append("]")
        return balken

    @staticmethod
    def _termin_text(modul: Modul) -> str:
        """relevantester Termin eines Moduls wird hier angezeigt (Bestehensdatum vor Frist)."""
        leistung = modul.pruefungsleistung
        if leistung is None:
            return ""
        if leistung.bestanden_am is not None:
            return f"✓ {DashboardUI._datum(leistung.bestanden_am)}"
        if leistung.stichtag is not None:
            return f"Frist: {DashboardUI._datum(leistung.stichtag)}"
        return ""

    @staticmethod
    def _datum(datum: date) -> str:
        return datum.strftime("%d.%m.%Y")