
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Numeric

db = SQLAlchemy()


class StatusPonude(db.Model):
    __tablename__ = 'status_ponude'

    sifra_statusa_ponude = db.Column(db.Integer, primary_key=True)
    opis_statusa = db.Column(db.String(100), nullable=False)


class JedinicaMere(db.Model):
    __tablename__ = 'jedinice_mere'

    sifra_jedinice = db.Column(db.Integer, primary_key=True)
    naziv_jedinice = db.Column(db.String(50), nullable=False)


class ProdajniObjekat(db.Model):
    __tablename__ = 'prodajni_objekti'

    sifra_objekta = db.Column(db.Integer, primary_key=True)
    naziv_objekta = db.Column(db.String(100), nullable=False)
    adresa_objekta = db.Column(db.String(150), nullable=False)
    mesto = db.Column(db.String(100), nullable=False)
    telefon_objekta = db.Column(db.String(20))

    sifra_korisnika = db.Column(
        db.Integer,
        db.ForeignKey('korisnici.sifra_korisnika'),
        nullable=True
    )
class Ponuda(db.Model):
    __tablename__ = 'ponude'

    sifra_ponude = db.Column(db.Integer, primary_key=True)
    datum_objave = db.Column(db.Date, nullable=False)
    rok_vazenja = db.Column(db.Date, nullable=False)

    sifra_objekta = db.Column(
        db.Integer, db.ForeignKey('prodajni_objekti.sifra_objekta'),
        nullable=False
    )
    sifra_statusa_ponude = db.Column(
        db.Integer, db.ForeignKey('status_ponude.sifra_statusa_ponude'),
        nullable=False
    )


class Artikal(db.Model):
    __tablename__ = 'artikli'

    sifra_artikla = db.Column(db.Integer, primary_key=True)
    naziv_artikla = db.Column(db.String(100), nullable=False)
    opis_artikla = db.Column(db.Text)
    sifra_jedinice = db.Column(
        db.Integer, db.ForeignKey('jedinice_mere.sifra_jedinice'),
        nullable=False
    )

class IzvestajOProdaji(db.Model):
    __tablename__ = 'izvestaji_o_prodaji'

    sifra_izvestaja = db.Column(db.Integer, primary_key=True)
    period_od = db.Column(db.Date, nullable=False)
    period_do = db.Column(db.Date, nullable=False)
    datum_izvestaja = db.Column(db.Date, nullable=False)
    sifra_objekta = db.Column(
        db.Integer, db.ForeignKey('prodajni_objekti.sifra_objekta'),
        nullable=False
    )

class ZahtevZaIzmenu(db.Model):
    __tablename__ = 'zahtevi_za_izmenu'

    sifra_zahteva_izmene = db.Column(db.Integer, primary_key=True)
    datum_zahteva = db.Column(db.Date, nullable=False)
    opis_izmene = db.Column(db.Text)
    sifra_ponude = db.Column(
        db.Integer, db.ForeignKey('ponude.sifra_ponude'),
        nullable=False
    )

class SadrzajPonude(db.Model):
    __tablename__ = 'sadrzaj_ponude'

    sifra_ponude = db.Column(
        db.Integer,
        db.ForeignKey('ponude.sifra_ponude'),
        primary_key=True
    )
    sifra_artikla = db.Column(
        db.Integer,
        db.ForeignKey('artikli.sifra_artikla'),
        primary_key=True
    )

    kolicina = db.Column(Numeric(10, 2), nullable=False)
    redovna_cena = db.Column(Numeric(10, 2), nullable=True)
    akcijska_cena = db.Column(Numeric(10, 2))
    rok_trajanja = db.Column(db.Date)


class SadrzajIzvestaja(db.Model):
    __tablename__ = 'sadrzaj_izvestaja'

    sifra_izvestaja = db.Column(
        db.Integer,
        db.ForeignKey('izvestaji_o_prodaji.sifra_izvestaja'),
        primary_key=True
    )
    sifra_artikla = db.Column(
        db.Integer,
        db.ForeignKey('artikli.sifra_artikla'),
        primary_key=True
    )

    prodata_kolicina = db.Column(Numeric(10, 2), nullable=False)
    ostvaren_iznos = db.Column(Numeric(12, 2), nullable=False)


class PotvrdaIzmene(db.Model):
    __tablename__ = 'potvrde_izmene'

    sifra_potvrde_izmene = db.Column(db.Integer, primary_key=True)
    datum_potvrde = db.Column(db.Date, nullable=False)
    odgovor = db.Column(db.String(100), nullable=False)

    sifra_zahteva_izmene = db.Column(
        db.Integer,
        db.ForeignKey('zahtevi_za_izmenu.sifra_zahteva_izmene'),
        nullable=False
    )


class Korisnik(db.Model):
    __tablename__ = 'korisnici'

    sifra_korisnika = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120),unique=True, nullable=False)
    telefon = db.Column(db.String(20))
    lozinka = db.Column(db.String(255), nullable=False)
    uloga = db.Column(db.String(20),nullable=False,default="kupac")


class StatusRezervacije(db.Model):
    __tablename__ = 'status_rezervacije'

    sifra_statusa_rez = db.Column(db.Integer, primary_key=True)
    opis_statusa = db.Column(db.String(100), nullable=False)


class Rezervacija(db.Model):
    __tablename__ = 'rezervacije'

    sifra_rezervacije = db.Column(db.Integer, primary_key=True)
    datum_rezervacije = db.Column(db.Date, nullable=False)
    rok_preuzimanja = db.Column(db.Date, nullable=False)
    sifra_korisnika = db.Column(
        db.Integer, db.ForeignKey('korisnici.sifra_korisnika'),
        nullable=False
    )
    sifra_statusa_rez = db.Column(
        db.Integer,
        db.ForeignKey('status_rezervacije.sifra_statusa_rez'),
        nullable=False
    )


class SadrzajRezervacije(db.Model):
    __tablename__ = 'sadrzaj_rezervacije'

    rb_stavke = db.Column(db.Integer, primary_key=True)

    sifra_rezervacije = db.Column(
        db.Integer, db.ForeignKey('rezervacije.sifra_rezervacije'),
        nullable=False
    )
    sifra_ponude = db.Column(
        db.Integer, db.ForeignKey('ponude.sifra_ponude'),
        nullable=False
    )
    sifra_artikla = db.Column(
        db.Integer, db.ForeignKey('artikli.sifra_artikla'),
        nullable=False
    )

    kolicina = db.Column(Numeric(10, 2), nullable=False)

class Otkazivanje(db.Model):
    __tablename__ = 'otkazivanja'

    sifra_otkazivanja = db.Column(db.Integer, primary_key=True)
    datum_otkazivanja = db.Column(db.Date, nullable=False)
    razlog_otkazivanja = db.Column(db.Text)

    sifra_rezervacije = db.Column(
        db.Integer, db.ForeignKey('rezervacije.sifra_rezervacije'),
        nullable=False
    )


class Preuzimanje(db.Model):
    __tablename__ = 'preuzimanja'

    sifra_preuzimanja = db.Column(db.Integer, primary_key=True)
    datum_preuzimanja = db.Column(db.Date, nullable=False)
    preuzeo = db.Column(db.String(100), nullable=False)
    sifra_rezervacije = db.Column(
        db.Integer, db.ForeignKey('rezervacije.sifra_rezervacije'),
        nullable=False
    )

class NacinPlacanja(db.Model):
    __tablename__ = 'nacini_placanja'

    sifra_nacina = db.Column(db.Integer, primary_key=True)
    naziv_nacina = db.Column(db.String(50), nullable=False)

class NalogZaIsplatu(db.Model):
    __tablename__ = 'nalozi_za_isplatu'

    sifra_naloga = db.Column(db.Integer, primary_key=True)
    datum_naloga = db.Column(db.Date, nullable=False)
    iznos_isplate = db.Column(Numeric(12, 2), nullable=False)

    sifra_objekta = db.Column(
        db.Integer, db.ForeignKey('prodajni_objekti.sifra_objekta'),
        nullable=False
    )

class Uplata(db.Model):
    __tablename__ = 'uplate'

    sifra_uplate = db.Column(db.Integer, primary_key=True)
    datum_uplate = db.Column(db.Date, nullable=False)
    iznos_uplate = db.Column(Numeric(12, 2), nullable=False)

    sifra_rezervacije = db.Column(
        db.Integer, db.ForeignKey('rezervacije.sifra_rezervacije'),
        nullable=False
    )
    sifra_nacina = db.Column(
        db.Integer, db.ForeignKey('nacini_placanja.sifra_nacina'),
        nullable=False
    )


class PotvrdaIsplate(db.Model):
    __tablename__ = 'potvrde_isplate'

    sifra_potvrde_isplate = db.Column(db.Integer, primary_key=True)
    datum_isplate = db.Column(db.Date, nullable=False)
    status_isplate = db.Column(db.String(50), nullable=False)

    sifra_naloga = db.Column(
        db.Integer, db.ForeignKey('nalozi_za_isplatu.sifra_naloga'),
        nullable=False
    )


class ZahtevZaObradu(db.Model):
    __tablename__ = 'zahtevi_za_obradu'

    sifra_zahteva = db.Column(db.Integer, primary_key=True)
    datum_zahteva = db.Column(db.Date, nullable=False)
    sifra_uplate = db.Column(
        db.Integer, db.ForeignKey('uplate.sifra_uplate'),
        nullable=False
    )

class PotvrdaTransakcije(db.Model):
    __tablename__ = 'potvrde_transakcije'

    sifra_potvrde = db.Column(db.Integer, primary_key=True)
    datum_potvrde = db.Column(db.Date, nullable=False)
    status_transakcije = db.Column(db.String(50), nullable=False)

    sifra_zahteva = db.Column(
        db.Integer, db.ForeignKey('zahtevi_za_obradu.sifra_zahteva'),
        nullable=False
    )
