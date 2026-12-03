"""Einstiegspunkt des Studien-Dashboards."""

from darstellung.dashboard_ui import DashboardUI
from speicherung.json_speicher import JsonSpeicher
from steuerung.dashboard_app import DashboardApp


def main() -> None:
    speicher = JsonSpeicher()
    ui = DashboardUI()
    app = DashboardApp(speicher=speicher, ui=ui)
    app.starten()


if __name__ == "__main__":
    main()