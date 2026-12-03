"""Studentenprofil"""

from fachmodell.studiengang import Studiengang


class Student:

    def __init__(
        self,
        name: str,
        matrikelnummer: str,
        email: str,
        studiengang: Studiengang | None = None,
    ) -> None:
        self._name = ""
        self._matrikelnummer = ""
        self._email = ""
        self._studiengang: Studiengang | None = None

        self._validiere_name(name)
        self._validiere_matrikelnummer(matrikelnummer)
        self._validiere_email(email)
        self.studiengang = studiengang


    # ------------ Eigenschaften / Attribute ------------

    @property
    def name(self) -> str:
        return self._name

    @property
    def matrikelnummer(self) -> str:
        return self._matrikelnummer

    @property
    def email(self) -> str:
        return self._email

    @property
    def studiengang(self) -> Studiengang | None:
        return self._studiengang

    @studiengang.setter
    def studiengang(self, wert: Studiengang | None) -> None:
        if wert is not None and not isinstance(wert, Studiengang):
            raise TypeError("Ungültiges Studiengang-Objekt.")
        self._studiengang = wert

        # ------------ Profil- & Studiengangsaktionen ------------


    def aktualisiere_profil(self, name: str, email: str) -> None:
            """Aktualisiert Name und E-Mail-Adresse """
            self._validiere_name(name)
            self._validiere_email(email)

    def entferne_studiengang(self) -> None:
            """Kill-Switch"""
            self._studiengang = None


        # ------------ Validierungen ------------

    def _validiere_name(self, wert: str) -> None:
            # stellt sicher, dass ein geschriebener Text vorliegt, und Rand-Leerzeichen entfernen
            if not isinstance(wert, str) or not wert.strip():
                raise ValueError("Der Name darf nicht leer sein.")
            self._name = wert.strip()

    def _validiere_matrikelnummer(self, wert: str) -> None:
            # Matrikelnummer als Text prüfen (erhält auch führende Nullen) und bereinigen
            if not isinstance(wert, str) or not wert.strip():
                raise ValueError("Die Matrikelnummer darf nicht leer sein.")
            self._matrikelnummer = wert.strip()

    def _validiere_email(self, wert: str) -> None:
            # Grundstruktur prüfen: '@'-Zeichen vorhanden und mindestens ein Punkt im Domain-Teil dahinter
            if not isinstance(wert, str) or "@" not in wert or "." not in wert.split("@")[-1]:
                raise ValueError("Bitte eine gültige E-Mail-Adresse eingeben.")
            self._email = wert.strip()