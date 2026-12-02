# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Datenmodell (SQLAlchemy, SQLite oder PostgreSQL)."""
from datetime import date, datetime

from sqlalchemy import (Boolean, Column, Date, DateTime, ForeignKey, Integer,
                        String, Table, Text, UniqueConstraint, create_engine)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Basis = declarative_base()


# Katalog (wird aus der OSCAL-Datei der Stand-der-Technik-Bibliothek gelesen)
class KatalogInfo(Basis):
    __tablename__ = "katalog_info"
    id = Column(Integer, primary_key=True)
    titel = Column(String(300))
    version = Column(String(100))
    oscal_version = Column(String(20))
    quelle = Column(String(500))
    datei = Column(String(500))
    importiert_am = Column(DateTime, default=datetime.now)
    anzahl = Column(Integer)


class Praktik(Basis):
    __tablename__ = "praktik"
    kuerzel = Column(String(10), primary_key=True)
    titel = Column(String(200))
    reihenfolge = Column(Integer)


class Anforderung(Basis):
    __tablename__ = "anforderung"
    id = Column(String(40), primary_key=True)  # z. B. KONF.8.1
    titel = Column(String(300))
    praktik = Column(String(10), index=True)
    themenbereich = Column(String(40))
    themenbereich_titel = Column(String(300))
    eltern_id = Column(String(40), index=True)
    klasse = Column(String(100))
    methodik = Column(Boolean, default=False)
    niveau = Column(String(20))  # normal-SdT oder erhöht
    modalverb = Column(String(10))  # MUSS, SOLLTE, KANN
    zielobjektkategorien = Column(Text, default="")  # kommagetrennt
    aufwand = Column(String(5))
    schutzziele = Column(String(200))
    gefaehrdungen = Column(Text)
    tags = Column(Text)
    text_roh = Column(Text)  # Anforderungstext mit Platzhaltern
    hinweis = Column(Text)
    reihenfolge = Column(Integer, index=True)

    def zok_liste(self):
        return [z.strip() for z in (self.zielobjektkategorien or "").split(",") if z.strip()]


class Parameter(Basis):
    __tablename__ = "parameter"
    id = Column(String(60), primary_key=True)  # z. B. ber.3.12-prm1
    anforderung_id = Column(String(40), index=True)
    bezeichnung = Column(String(500))  # label im Katalog
    vorgabe = Column(String(500))  # vom Katalog bereits gesetzter Wert


class Zielobjektkategorie(Basis):
    __tablename__ = "zielobjektkategorie"
    name = Column(String(100), primary_key=True)
    eltern = Column(String(100))
    typ = Column(String(100))
    definition = Column(Text)
    beispiel = Column(Text)


# Daten der Institution
massnahme_anforderung = Table(
    "massnahme_anforderung", Basis.metadata,
    Column("massnahme_id", Integer, ForeignKey("massnahme.id", ondelete="CASCADE"), primary_key=True),
    Column("bewertung_id", Integer, ForeignKey("bewertung.id", ondelete="CASCADE"), primary_key=True),
)


class Informationsverbund(Basis):
    __tablename__ = "informationsverbund"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    institution = Column(String(200))
    beschreibung = Column(Text)
    sicherheitsniveau = Column(String(20), default="normal-SdT")
    erstellt_am = Column(DateTime, default=datetime.now)
    berechnet_am = Column(DateTime)

    assets = relationship("Asset", back_populates="verbund", cascade="all, delete-orphan",
                          order_by="Asset.name")
    bewertungen = relationship("Bewertung", back_populates="verbund", cascade="all, delete-orphan")
    massnahmen = relationship("Massnahme", back_populates="verbund", cascade="all, delete-orphan")
    parameterwerte = relationship("Parameterwert", back_populates="verbund",
                                  cascade="all, delete-orphan")


class Asset(Basis):
    __tablename__ = "asset"
    id = Column(Integer, primary_key=True)
    verbund_id = Column(Integer, ForeignKey("informationsverbund.id", ondelete="CASCADE"))
    name = Column(String(200), nullable=False)
    beschreibung = Column(Text)
    verantwortlich = Column(String(200))
    anzahl = Column(String(50))
    zielobjektkategorien = Column(Text, default="")  # kommagetrennt
    verbund = relationship("Informationsverbund", back_populates="assets")

    def zok_liste(self):
        return [z.strip() for z in (self.zielobjektkategorien or "").split(",") if z.strip()]


class Bewertung(Basis):
    """Auswahl und Umsetzungsstatus einer Anforderung je Verbund."""
    __tablename__ = "bewertung"
    __table_args__ = (UniqueConstraint("verbund_id", "anforderung_id"),)
    id = Column(Integer, primary_key=True)
    verbund_id = Column(Integer, ForeignKey("informationsverbund.id", ondelete="CASCADE"), index=True)
    anforderung_id = Column(String(40), index=True)
    im_paket = Column(Boolean, default=False)
    auswahl_grund = Column(String(300))
    manuell_aufgenommen = Column(Boolean, default=False)
    manuell_grund = Column(Text)
    # Umsetzungsstatus nach Kap. 4.1.1: offen, erfüllt, nicht erfüllt, nicht anwendbar
    status = Column(String(30), default="offen")
    nichterfuellung = Column(String(20))  # temporär oder dauerhaft (Kap. 4.1.2)
    begruendung = Column(Text)
    nachweis = Column(Text)
    zustaendig = Column(String(200))
    geprueft_am = Column(Date)
    geprueft_von = Column(String(200))
    geaendert_am = Column(DateTime)
    geaendert_von = Column(String(200))

    verbund = relationship("Informationsverbund", back_populates="bewertungen")
    anforderung = relationship("Anforderung", primaryjoin="foreign(Bewertung.anforderung_id) == Anforderung.id",
                               viewonly=True, lazy="joined")
    massnahmen = relationship("Massnahme", secondary=massnahme_anforderung, back_populates="bewertungen")


class Massnahme(Basis):
    """Konkrete Maßnahme der Umsetzungsplanung (Kap. 4.3 und 4.4)."""
    __tablename__ = "massnahme"
    id = Column(Integer, primary_key=True)
    verbund_id = Column(Integer, ForeignKey("informationsverbund.id", ondelete="CASCADE"), index=True)
    titel = Column(String(300), nullable=False)
    beschreibung = Column(Text)
    zustaendig = Column(String(200))
    zustaendig_operativ = Column(String(200))
    frist = Column(Date)
    prioritaet = Column(String(20), default="mittel")
    status = Column(String(30), default="geplant")  # geplant, in Umsetzung, umgesetzt, verworfen
    umgesetzt_am = Column(Date)
    nachweis = Column(Text)
    erstellt_am = Column(DateTime, default=datetime.now)
    geaendert_am = Column(DateTime)
    geaendert_von = Column(String(200))

    verbund = relationship("Informationsverbund", back_populates="massnahmen")
    bewertungen = relationship("Bewertung", secondary=massnahme_anforderung, back_populates="massnahmen")

    @property
    def ueberfaellig(self):
        return bool(self.frist and self.frist < date.today() and self.status not in ("umgesetzt", "verworfen"))


class Parameterwert(Basis):
    """Gestaltungsentscheidung nach BSI-Standard 300-1, Kap. 3.5."""
    __tablename__ = "parameterwert"
    __table_args__ = (UniqueConstraint("verbund_id", "parameter_id"),)
    id = Column(Integer, primary_key=True)
    verbund_id = Column(Integer, ForeignKey("informationsverbund.id", ondelete="CASCADE"))
    parameter_id = Column(String(60))
    wert = Column(String(500))
    verbund = relationship("Informationsverbund", back_populates="parameterwerte")


class Protokolleintrag(Basis):
    """Änderungsprotokoll (Historie nach Kap. 4.3: Zeitpunkt, Person, Werkzeug)."""
    __tablename__ = "protokoll"
    id = Column(Integer, primary_key=True)
    zeitpunkt = Column(DateTime, default=datetime.now, index=True)
    benutzer = Column(String(200))
    verbund_id = Column(Integer, index=True)
    aktion = Column(String(100))
    objekt = Column(String(200))
    details = Column(Text)


def erzeuge_sitzungsfabrik(db_url):
    engine = create_engine(db_url, future=True)
    Basis.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False, future=True)
