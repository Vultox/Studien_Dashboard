"""Abstrakte Klasse zum Laden und Speichern unabhängig ob in lokale Datei oder in Datenbank"""


from abc import ABC, abstractmethod

from fachmodell.student import Student


class Datenspeicher(ABC):

    @abstractmethod
    def speichern(self, student: Student) -> None:
        """Speichern"""

    @abstractmethod
    def laden(self) -> Student | None:
        """Laden."""