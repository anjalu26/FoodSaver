
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import wraps

from models import (
    db,
    Korisnik,
    Ponuda,
    Artikal,
    SadrzajPonude,
    ProdajniObjekat,
    StatusPonude,
    JedinicaMere,
    Rezervacija,
    SadrzajRezervacije,
    StatusRezervacije,
    Otkazivanje,
    Preuzimanje,
    NacinPlacanja,
    Uplata,
    ZahtevZaObradu,
    PotvrdaTransakcije,
    ZahtevZaIzmenu,
    PotvrdaIzmene,
    NalogZaIsplatu,
    PotvrdaIsplate,
    IzvestajOProdaji,
    SadrzajIzvestaja
)


# =================================
# 1. PODESAVANJE APLIKACIJE
# =================================

app = Flask(__name__)

app.config["SECRET_KEY"] = "foodsaver-tajni-kljuc"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///foodsaver.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# =================================
# 2. ZASTITA RUTA
# =================================

def prijavljen(f):
    @wraps(f)
    def dekorator(*args, **kwargs):
        korisnik_id = session.get("korisnik_id")

        if not korisnik_id:
            flash("Morate se prijaviti da biste pristupili ovoj stranici.")
            return redirect(url_for("prijava"))

        korisnik = db.session.get(Korisnik, korisnik_id)
        if not korisnik:
            session.clear()
            flash("Prijavite se ponovo.")
            return redirect(url_for("prijava"))

        return f(*args, **kwargs)

    return dekorator


def zahtevaj_ulogu(uloga):
    def dekorator_rute(f):
        @wraps(f)
        @prijavljen
        def wrapper(*args, **kwargs):
            korisnik = db.session.get(Korisnik, session.get("korisnik_id"))

            if not korisnik or korisnik.uloga != uloga:
                flash("Nemate dozvolu za pristup ovoj stranici.")
                if korisnik and korisnik.uloga == "prodavac":
                    return redirect(url_for("prodavac"))
                return redirect(url_for("kupac"))

            return f(*args, **kwargs)

        return wrapper
    return dekorator_rute


# =================================
# 3. POCETNA STRANICA
# =================================

@app.route("/")
def pocetna():
    return render_template(
        "pocetna.html",
        naslov="Food Saver 🍃"
    )


# =================================
# 4. KUPAC I PRODAVAC
# =================================

@app.route("/kupac")
@zahtevaj_ulogu("kupac")
def kupac():
    return render_template("kupac.html")


@app.route("/prodavac")
@zahtevaj_ulogu("prodavac")
def prodavac():
    return render_template("prodavac.html")


# =================================
# 5. REGISTRACIJA
# =================================

@app.route("/registracija", methods=["GET", "POST"])
def registracija():

    if request.method == "POST":

        ime = request.form.get("ime", "").strip()
        prezime = request.form.get("prezime", "").strip()
        email = request.form.get("email", "").strip().lower()
        telefon = request.form.get("telefon", "").strip()
        lozinka = request.form.get("lozinka", "")
        uloga = request.form.get("uloga", "kupac").strip().lower()
 
        if uloga not in ["kupac", "prodavac"]:
            flash("Izaberite ispravnu vrstu naloga.")
            return redirect(url_for("registracija"))

        if not all([ime, prezime, email, lozinka]):
            flash("Popunite sva obavezna polja.")
            return redirect(url_for("registracija"))

        if len(lozinka) < 6:
            flash("Lozinka mora imati najmanje 6 karaktera.")
            return redirect(url_for("registracija"))

        postojeci = Korisnik.query.filter_by(email=email).first()

        if postojeci:
            flash("Korisnik sa ovom email adresom već postoji.")
            return redirect(url_for("registracija"))

        novi_korisnik = Korisnik(
            ime=ime,
            prezime=prezime,
            email=email,
            telefon=telefon or None,
            lozinka=generate_password_hash(lozinka),
            uloga=uloga
        )

        db.session.add(novi_korisnik)
        db.session.commit()

        flash("Registracija je uspešna! Sada se možete prijaviti.")
        return redirect(url_for("prijava"))

    return render_template("registracija.html")


# =================================
# 6. PRIJAVA
# =================================

@app.route("/prijava", methods=["GET", "POST"])
def prijava():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        lozinka = request.form.get("lozinka", "")
        korisnik = Korisnik.query.filter_by(email=email).first()

        if korisnik and check_password_hash(korisnik.lozinka, lozinka):
            session.clear()
            session["korisnik_id"] = korisnik.sifra_korisnika
            flash("Uspešno ste se prijavili!")

            if korisnik.uloga == "prodavac":
                return redirect(url_for("prodavac"))
            return redirect(url_for("kupac"))

        flash("Pogrešan email ili lozinka.")

    return render_template("prijava.html")


# =================================
# 7. ODJAVA
# =================================

@app.route("/odjava")
def odjava():

    session.clear()

    flash("Uspešno ste se odjavili.")

    return redirect(url_for("pocetna"))


# =================================
# 8. PRIKAZ PONUDA
# =================================

@app.route("/ponude")
@zahtevaj_ulogu("kupac")
def ponude():
    stavke = (
        db.session.query(
            SadrzajPonude,
            Ponuda,
            Artikal,
            ProdajniObjekat,
            StatusPonude,
            JedinicaMere
        )
        .join(Ponuda, SadrzajPonude.sifra_ponude == Ponuda.sifra_ponude)
        .join(Artikal, SadrzajPonude.sifra_artikla == Artikal.sifra_artikla)
        .join(ProdajniObjekat, Ponuda.sifra_objekta == ProdajniObjekat.sifra_objekta)
        .join(StatusPonude, Ponuda.sifra_statusa_ponude == StatusPonude.sifra_statusa_ponude)
        .join(JedinicaMere, Artikal.sifra_jedinice == JedinicaMere.sifra_jedinice)
        .filter(
            StatusPonude.opis_statusa == "Aktivna",
            Ponuda.rok_vazenja >= date.today()
        )
        .order_by(Ponuda.rok_vazenja.asc())
        .all()
    )

    return render_template("ponude.html", stavke=stavke, date=date)


# =================================
# 9. DODAVANJE PRODAJNOG OBJEKTA
# =================================

@app.route("/novi-objekat", methods=["GET", "POST"])
@zahtevaj_ulogu("prodavac")
def novi_objekat():
    if request.method == "POST":
        naziv = request.form.get("naziv_objekta", "").strip()
        adresa = request.form.get("adresa_objekta", "").strip()
        mesto = request.form.get("mesto", "").strip()
        telefon = request.form.get("telefon_objekta", "").strip()

        if not naziv or not adresa or not mesto:
            flash("Popunite obavezna polja.")
            return redirect(url_for("novi_objekat"))

        objekat = ProdajniObjekat(
            naziv_objekta=naziv,
            adresa_objekta=adresa,
            mesto=mesto,
            telefon_objekta=telefon or None,
            sifra_korisnika=session["korisnik_id"]
        )

        db.session.add(objekat)
        db.session.commit()
        flash("Prodajni objekat je uspešno dodat!")
        return redirect(url_for("prodavac"))

    return render_template("novi_objekat.html")


# =================================
# 10. DODAVANJE ARTIKLA
# =================================

@app.route("/novi-artikal", methods=["GET", "POST"])
@zahtevaj_ulogu("prodavac")
def novi_artikal():

    jedinice = JedinicaMere.query.all()

    if request.method == "POST":

        naziv = request.form.get("naziv_artikla", "").strip()
        opis = request.form.get("opis_artikla", "").strip()
        sifra_jedinice = request.form.get("sifra_jedinice", "")

        if not naziv or not sifra_jedinice:
            flash("Unesite naziv artikla i izaberite jedinicu mere.")
            return redirect(url_for("novi_artikal"))

        jedinica = db.session.get(
            JedinicaMere,
            int(sifra_jedinice)
        ) if sifra_jedinice.isdigit() else None

        if not jedinica:
            flash("Izabrana jedinica mere ne postoji.")
            return redirect(url_for("novi_artikal"))

        novi = Artikal(
            naziv_artikla=naziv,
            opis_artikla=opis or None,
            sifra_jedinice=jedinica.sifra_jedinice
        )

        db.session.add(novi)
        db.session.commit()

        flash("Artikal je uspešno dodat!")
        return redirect(url_for("prodavac"))

    return render_template(
        "novi_artikal.html",
        jedinice=jedinice
    )


# =================================
# 11. KREIRANJE PONUDE
# =================================


@app.route("/nova-ponuda", methods=["GET", "POST"])
@zahtevaj_ulogu("prodavac")
def nova_ponuda():

    # Prikazujemo samo objekte prijavljenog prodavca
    objekti = ProdajniObjekat.query.filter_by(
        sifra_korisnika=session["korisnik_id"]
    ).all()

    jedinice = JedinicaMere.query.all()
    statusi = StatusPonude.query.all()

    if request.method == "POST":

        sifra_objekta = request.form.get("sifra_objekta", "")
        sifra_statusa = request.form.get("sifra_statusa", "")
        naziv_artikla = request.form.get("naziv_artikla", "").strip()
        sifra_jedinice = request.form.get("sifra_jedinice", "")

        kolicina = request.form.get("kolicina", "").strip()
        redovna_cena = request.form.get("redovna_cena", "").strip()
        akcijska_cena = request.form.get("akcijska_cena", "").strip()

        rok_vazenja = request.form.get("rok_vazenja", "")
        rok_trajanja = request.form.get("rok_trajanja", "")

        if not all([
            sifra_objekta,
            sifra_statusa,
            naziv_artikla,
            sifra_jedinice,
            kolicina,
            akcijska_cena,
            rok_vazenja
        ]):
            flash("Popunite sva obavezna polja.")
            return redirect(url_for("nova_ponuda"))

        try:
            kolicina = Decimal(kolicina)
            akcijska_cena = Decimal(akcijska_cena)

            redovna_cena = (
                Decimal(redovna_cena)
                if redovna_cena else None
            )

            datum_vazenja = date.fromisoformat(rok_vazenja)

            datum_trajanja = (
                date.fromisoformat(rok_trajanja)
                if rok_trajanja else None
            )

        except (InvalidOperation, ValueError, TypeError):
            flash("Unesite ispravne količine, cene i datume.")
            return redirect(url_for("nova_ponuda"))

        if kolicina <= 0 or akcijska_cena <= 0:
            flash("Količina i akcijska cena moraju biti veće od nule.")
            return redirect(url_for("nova_ponuda"))

        if datum_vazenja < date.today():
            flash("Rok važenja ponude ne može biti u prošlosti.")
            return redirect(url_for("nova_ponuda"))

        if datum_trajanja and datum_trajanja < date.today():
            flash("Rok trajanja artikla ne može biti u prošlosti.")
            return redirect(url_for("nova_ponuda"))

        if redovna_cena is not None:
            if redovna_cena <= 0 or akcijska_cena >= redovna_cena:
                flash("Redovna cena mora biti veća od akcijske cene.")
                return redirect(url_for("nova_ponuda"))

        # PROVERA DA LI OBJEKAT PRIPADA PRIJAVLJENOM PRODAVCU
        objekat = ProdajniObjekat.query.filter_by(
            sifra_objekta=int(sifra_objekta),
            sifra_korisnika=session["korisnik_id"]
        ).first() if sifra_objekta.isdigit() else None

        status = db.session.get(
            StatusPonude, int(sifra_statusa)
        ) if sifra_statusa.isdigit() else None

        jedinica = db.session.get(
            JedinicaMere, int(sifra_jedinice)
        ) if sifra_jedinice.isdigit() else None

        if not objekat or not status or not jedinica:
            flash("Izabrani podaci ne postoje ili nemate dozvolu za objekat.")
            return redirect(url_for("nova_ponuda"))

        artikal = Artikal.query.filter_by(
            naziv_artikla=naziv_artikla,
            sifra_jedinice=jedinica.sifra_jedinice
        ).first()

        if not artikal:
            artikal = Artikal(
                naziv_artikla=naziv_artikla,
                sifra_jedinice=jedinica.sifra_jedinice
            )
            db.session.add(artikal)
            db.session.flush()

        nova = Ponuda(
            datum_objave=date.today(),
            rok_vazenja=datum_vazenja,
            sifra_objekta=objekat.sifra_objekta,
            sifra_statusa_ponude=status.sifra_statusa_ponude
        )

        db.session.add(nova)
        db.session.flush()

        sadrzaj = SadrzajPonude(
            sifra_ponude=nova.sifra_ponude,
            sifra_artikla=artikal.sifra_artikla,
            kolicina=kolicina,
            redovna_cena=redovna_cena,
            akcijska_cena=akcijska_cena,
            rok_trajanja=datum_trajanja
        )

        db.session.add(sadrzaj)
        db.session.commit()

        flash("Ponuda je uspešno kreirana!")
        return redirect(url_for("prodavac"))

    return render_template(
        "nova_ponuda.html",
        objekti=objekti,
        jedinice=jedinice,
        statusi=statusi
    )



# =================================
# 12. REZERVISANJE PONUDE
# =================================

@app.route(
    "/rezervisi/<int:sifra_ponude>/<int:sifra_artikla>",
    methods=["GET", "POST"]
)
@zahtevaj_ulogu("kupac")
def rezervisi(sifra_ponude, sifra_artikla):

    korisnik = db.session.get(
        Korisnik, session["korisnik_id"]
    )

    if not korisnik:
        session.clear()
        flash("Prijavite se ponovo.")
        return redirect(url_for("prijava"))

    ponuda = db.session.get(Ponuda, sifra_ponude)
    artikal = db.session.get(Artikal, sifra_artikla)

    if not ponuda or not artikal:
        flash("Ponuda ili artikal ne postoje.")
        return redirect(url_for("ponude"))

    stavka = db.session.get(
        SadrzajPonude,
        (sifra_ponude, sifra_artikla)
    )

    if not stavka:
        flash("Artikal nije deo ove ponude.")
        return redirect(url_for("ponude"))

    if ponuda.rok_vazenja < date.today():
        flash("Rok važenja ponude je istekao.")
        return redirect(url_for("ponude"))

    status_ponude = db.session.get(
        StatusPonude,
        ponuda.sifra_statusa_ponude
    )

    if not status_ponude or status_ponude.opis_statusa != "Aktivna":
        flash("Ova ponuda trenutno nije aktivna.")
        return redirect(url_for("ponude"))

    status_kreirana = StatusRezervacije.query.filter_by(
        opis_statusa="Kreirana"
    ).first()

    status_otkazana = StatusRezervacije.query.filter_by(
        opis_statusa="Otkazana"
    ).first()

    if not status_kreirana or not status_otkazana:
        flash("Statusi rezervacija nisu podešeni.")
        return redirect(url_for("ponude"))

    rezervisano = (
        db.session.query(
            db.func.coalesce(
                db.func.sum(SadrzajRezervacije.kolicina), 0
            )
        )
        .join(
            Rezervacija,
            SadrzajRezervacije.sifra_rezervacije ==
            Rezervacija.sifra_rezervacije
        )
        .filter(
            SadrzajRezervacije.sifra_ponude == sifra_ponude,
            SadrzajRezervacije.sifra_artikla == sifra_artikla,
            Rezervacija.sifra_statusa_rez !=
            status_otkazana.sifra_statusa_rez
        )
        .scalar()
    )

    dostupno = (
        Decimal(str(stavka.kolicina)) -
        Decimal(str(rezervisano))
    )

    if dostupno <= 0:
        flash("Ovaj artikal trenutno nije dostupan.")
        return redirect(url_for("ponude"))

    if request.method == "POST":

        try:
            kolicina = Decimal(
                request.form.get("kolicina", "").strip()
            )

            rok_preuzimanja = date.fromisoformat(
                request.form.get("rok_preuzimanja", "")
            )

        except (InvalidOperation, ValueError, TypeError):
            flash("Unesite ispravnu količinu i datum.")
            return redirect(url_for(
                "rezervisi",
                sifra_ponude=sifra_ponude,
                sifra_artikla=sifra_artikla
            ))

        if kolicina <= 0 or kolicina > dostupno:
            flash("Uneta količina nije dostupna.")
            return redirect(url_for(
                "rezervisi",
                sifra_ponude=sifra_ponude,
                sifra_artikla=sifra_artikla
            ))

        if (
            rok_preuzimanja < date.today()
            or rok_preuzimanja > ponuda.rok_vazenja
        ):
            flash("Izaberite ispravan datum preuzimanja.")
            return redirect(url_for(
                "rezervisi",
                sifra_ponude=sifra_ponude,
                sifra_artikla=sifra_artikla
            ))

        nova_rezervacija = Rezervacija(
            datum_rezervacije=date.today(),
            rok_preuzimanja=rok_preuzimanja,
            sifra_korisnika=korisnik.sifra_korisnika,
            sifra_statusa_rez=status_kreirana.sifra_statusa_rez
        )

        db.session.add(nova_rezervacija)
        db.session.flush()

        sadrzaj = SadrzajRezervacije(
            sifra_rezervacije=nova_rezervacija.sifra_rezervacije,
            sifra_ponude=sifra_ponude,
            sifra_artikla=sifra_artikla,
            kolicina=kolicina
        )

        db.session.add(sadrzaj)
        db.session.commit()

        flash("Uspešno ste rezervisali artikal!")
        return redirect(url_for("moje_rezervacije"))

    return render_template(
        "rezervisi.html",
        stavka=stavka,
        ponuda=ponuda,
        dostupno=dostupno,
        artikal=artikal,
        date=date
    )


# =================================
# 13. OTKAZIVANJE REZERVACIJE
# =================================

@app.route(
    "/otkazi-rezervaciju/<int:sifra_rezervacije>",
    methods=["POST"]
)
@zahtevaj_ulogu("kupac")
def otkazi_rezervaciju(sifra_rezervacije):

    rezervacija = db.session.get(
        Rezervacija, sifra_rezervacije
    )

    if (
        not rezervacija
        or rezervacija.sifra_korisnika != session["korisnik_id"]
    ):
        flash("Rezervacija nije pronađena.")
        return redirect(url_for("moje_rezervacije"))

    status_kreirana = StatusRezervacije.query.filter_by(
        opis_statusa="Kreirana"
    ).first()

    status_otkazana = StatusRezervacije.query.filter_by(
        opis_statusa="Otkazana"
    ).first()

    if not status_kreirana or not status_otkazana:
        flash("Status rezervacije nije podešen.")
        return redirect(url_for("moje_rezervacije"))

    if rezervacija.sifra_statusa_rez != status_kreirana.sifra_statusa_rez:
        flash("Ova rezervacija ne može biti otkazana.")
        return redirect(url_for("moje_rezervacije"))

    otkazivanje = Otkazivanje(
        datum_otkazivanja=date.today(),
        razlog_otkazivanja="Otkazivanje od strane korisnika",
        sifra_rezervacije=rezervacija.sifra_rezervacije
    )

    rezervacija.sifra_statusa_rez = status_otkazana.sifra_statusa_rez

    db.session.add(otkazivanje)
    db.session.commit()

    flash("Rezervacija je uspešno otkazana!")
    return redirect(url_for("moje_rezervacije"))


# =================================
# 14. MOJE REZERVACIJE
# =================================

@app.route("/moje-rezervacije")
@zahtevaj_ulogu("kupac")
def moje_rezervacije():

    rezervacije = (
        db.session.query(
            Rezervacija,
            SadrzajRezervacije,
            Ponuda,
            Artikal,
            StatusRezervacije,
            JedinicaMere,
            Uplata
        )
        .join(
            SadrzajRezervacije,
            Rezervacija.sifra_rezervacije ==
            SadrzajRezervacije.sifra_rezervacije
        )
        .join(
            Ponuda,
            SadrzajRezervacije.sifra_ponude ==
            Ponuda.sifra_ponude
        )
        .join(
            Artikal,
            SadrzajRezervacije.sifra_artikla ==
            Artikal.sifra_artikla
        )
        .join(
            StatusRezervacije,
            Rezervacija.sifra_statusa_rez ==
            StatusRezervacije.sifra_statusa_rez
        )
        .join(
            JedinicaMere,
            Artikal.sifra_jedinice ==
            JedinicaMere.sifra_jedinice
        )
        .outerjoin(
            Uplata,
            Rezervacija.sifra_rezervacije ==
            Uplata.sifra_rezervacije
        )
        .filter(
            Rezervacija.sifra_korisnika == session["korisnik_id"]
        )
        .all()
    )

    return render_template(
        "moje_rezervacije.html",
        rezervacije=rezervacije
    )


# =================================
# 15. POTVRDA PREUZIMANJA
# =================================

@app.route("/potvrdi-preuzimanje/<int:sifra_rezervacije>",
    methods=["POST"])
@zahtevaj_ulogu("kupac")
def potvrdi_preuzimanje(sifra_rezervacije):

    rezervacija = db.session.get(
        Rezervacija, sifra_rezervacije
    )

    if (
        not rezervacija
        or rezervacija.sifra_korisnika != session["korisnik_id"]
    ):
        flash("Rezervacija nije pronađena.")
        return redirect(url_for("moje_rezervacije"))

    status_kreirana = StatusRezervacije.query.filter_by(
        opis_statusa="Kreirana"
    ).first()

    status_preuzeta = StatusRezervacije.query.filter_by(
        opis_statusa="Preuzeta"
    ).first()

    if not status_kreirana or not status_preuzeta:
        flash("Status rezervacije nije podešen.")
        return redirect(url_for("moje_rezervacije"))

    if rezervacija.sifra_statusa_rez != status_kreirana.sifra_statusa_rez:
        flash("Ova rezervacija ne može biti preuzeta.")
        return redirect(url_for("moje_rezervacije"))

    korisnik = db.session.get(
        Korisnik, session["korisnik_id"]
    )

    preuzimanje = Preuzimanje(
        datum_preuzimanja=date.today(),
        preuzeo=f"{korisnik.ime} {korisnik.prezime}",
        sifra_rezervacije=rezervacija.sifra_rezervacije
    )

    rezervacija.sifra_statusa_rez = status_preuzeta.sifra_statusa_rez

    db.session.add(preuzimanje)
    db.session.commit()

    flash("Preuzimanje je uspešno evidentirano!")
    return redirect(url_for("moje_rezervacije"))


# =================================
# 16. EVIDENTIRANJE UPLATE
# =================================

@app.route("/uplata/<int:sifra_rezervacije>",
    methods=["GET", "POST"])
@zahtevaj_ulogu("kupac")
def evidentiraj_uplatu(sifra_rezervacije):

    rezervacija = db.session.get(
        Rezervacija, sifra_rezervacije
    )

    if (
        not rezervacija
        or rezervacija.sifra_korisnika != session["korisnik_id"]
    ):
        flash("Rezervacija nije pronađena.")
        return redirect(url_for("moje_rezervacije"))

    status_preuzeta = StatusRezervacije.query.filter_by(
        opis_statusa="Preuzeta"
    ).first()

    if (
        not status_preuzeta
        or rezervacija.sifra_statusa_rez != status_preuzeta.sifra_statusa_rez
    ):
        flash("Uplata je moguća tek nakon preuzimanja artikla.")
        return redirect(url_for("moje_rezervacije"))

    postojeca_uplata = Uplata.query.filter_by(
        sifra_rezervacije=sifra_rezervacije
    ).first()

    if postojeca_uplata:
        flash("Uplata za ovu rezervaciju je već evidentirana.")
        return redirect(url_for("moje_rezervacije"))

    sadrzaji = SadrzajRezervacije.query.filter_by(
        sifra_rezervacije=sifra_rezervacije
    ).all()

    ukupan_iznos = Decimal("0.00")

    for sadrzaj in sadrzaji:

        stavka_ponude = db.session.get(
            SadrzajPonude,
            (sadrzaj.sifra_ponude, sadrzaj.sifra_artikla)
        )

        if not stavka_ponude:
            flash("Podaci o ponudi nisu pronađeni.")
            return redirect(url_for("moje_rezervacije"))

        cena = stavka_ponude.akcijska_cena

        if cena is None:
            cena = stavka_ponude.redovna_cena

        if cena is None:
            flash("Cena artikla nije definisana.")
            return redirect(url_for("moje_rezervacije"))

        ukupan_iznos += (
            Decimal(str(cena)) *
            Decimal(str(sadrzaj.kolicina))
        )

    nacini = NacinPlacanja.query.all()

    if request.method == "POST":

        sifra_nacina = request.form.get("sifra_nacina", "")

        nacin = (
            db.session.get(NacinPlacanja, int(sifra_nacina))
            if sifra_nacina.isdigit()
            else None
        )

        if not nacin:
            flash("Izaberite ispravan način plaćanja.")
            return redirect(url_for(
                "evidentiraj_uplatu",
                sifra_rezervacije=sifra_rezervacije
            ))

        uplata = Uplata(
            datum_uplate=date.today(),
            iznos_uplate=ukupan_iznos,
            sifra_rezervacije=sifra_rezervacije,
            sifra_nacina=nacin.sifra_nacina
        )

        db.session.add(uplata)
        db.session.flush()

        zahtev = ZahtevZaObradu(
            datum_zahteva=date.today(),
            sifra_uplate=uplata.sifra_uplate
        )

        db.session.add(zahtev)
        db.session.flush()

        potvrda = PotvrdaTransakcije(
            datum_potvrde=date.today(),
            status_transakcije="Evidentirana",
            sifra_zahteva=zahtev.sifra_zahteva
        )

        db.session.add(potvrda)
        db.session.commit()

        flash("Uplata je uspešno evidentirana i poslata na obradu!")
        return redirect(url_for("moje_rezervacije"))

    return render_template(
        "uplata.html",
        rezervacija=rezervacija,
        ukupan_iznos=ukupan_iznos,
        nacini=nacini
    )


# =================================
# 17. NALOZI ZA ISPLATU
# =================================

@app.route("/nalozi-za-isplatu", methods=["GET", "POST"])
@zahtevaj_ulogu("prodavac")
def nalozi_za_isplatu():
    korisnik_id = session["korisnik_id"]
    objekti = ProdajniObjekat.query.filter_by(sifra_korisnika=korisnik_id).all()

    nalozi = (
        db.session.query(NalogZaIsplatu, ProdajniObjekat, PotvrdaIsplate)
        .join(ProdajniObjekat, NalogZaIsplatu.sifra_objekta == ProdajniObjekat.sifra_objekta)
        .outerjoin(PotvrdaIsplate, NalogZaIsplatu.sifra_naloga == PotvrdaIsplate.sifra_naloga)
        .filter(ProdajniObjekat.sifra_korisnika == korisnik_id)
        .order_by(NalogZaIsplatu.datum_naloga.desc())
        .all()
    )

    if request.method == "POST":
        sifra_objekta = request.form.get("sifra_objekta", "")
        objekat = (
            ProdajniObjekat.query.filter_by(
                sifra_objekta=int(sifra_objekta),
                sifra_korisnika=korisnik_id
            ).first()
            if sifra_objekta.isdigit() else None
        )

        if not objekat:
            flash("Izaberite svoj prodajni objekat.")
            return redirect(url_for("nalozi_za_isplatu"))

        rezervacije_objekta = (
            db.session.query(SadrzajRezervacije.sifra_rezervacije)
            .join(Ponuda, SadrzajRezervacije.sifra_ponude == Ponuda.sifra_ponude)
            .filter(Ponuda.sifra_objekta == objekat.sifra_objekta)
            .distinct()
            .subquery()
        )

        ukupno_uplaceno = (
            db.session.query(db.func.coalesce(db.func.sum(Uplata.iznos_uplate), 0))
            .join(rezervacije_objekta,
                  Uplata.sifra_rezervacije == rezervacije_objekta.c.sifra_rezervacije)
            .scalar()
        )

        prethodni_nalozi = (
            db.session.query(db.func.coalesce(db.func.sum(NalogZaIsplatu.iznos_isplate), 0))
            .filter(NalogZaIsplatu.sifra_objekta == objekat.sifra_objekta)
            .scalar()
        )

        iznos = Decimal(str(ukupno_uplaceno)) - Decimal(str(prethodni_nalozi))
        if iznos <= 0:
            flash("Nema novih uplata za isplatu.")
            return redirect(url_for("nalozi_za_isplatu"))

        nalog = NalogZaIsplatu(
            datum_naloga=date.today(),
            iznos_isplate=iznos,
            sifra_objekta=objekat.sifra_objekta
        )
        db.session.add(nalog)
        db.session.flush()

        potvrda = PotvrdaIsplate(
            datum_isplate=date.today(),
            status_isplate="Kreirana",
            sifra_naloga=nalog.sifra_naloga
        )
        db.session.add(potvrda)
        db.session.commit()
        flash("Nalog za isplatu je uspešno kreiran!")
        return redirect(url_for("nalozi_za_isplatu"))

    return render_template("nalozi_za_isplatu.html", objekti=objekti, nalozi=nalozi)


# =================================
# 18. POTVRDA ISPLATE
# =================================

@app.route("/potvrdi-isplatu/<int:sifra_naloga>", methods=["POST"])
@zahtevaj_ulogu("prodavac")
def potvrdi_isplatu(sifra_naloga):
    nalog = db.session.get(NalogZaIsplatu, sifra_naloga)

    if not nalog:
        flash("Nalog nije pronađen.")
        return redirect(url_for("nalozi_za_isplatu"))

    objekat = db.session.get(ProdajniObjekat, nalog.sifra_objekta)
    if not objekat or objekat.sifra_korisnika != session["korisnik_id"]:
        flash("Nemate dozvolu za ovu isplatu.")
        return redirect(url_for("nalozi_za_isplatu"))

    potvrda = PotvrdaIsplate.query.filter_by(sifra_naloga=sifra_naloga).first()
    if not potvrda:
        flash("Potvrda isplate nije pronađena.")
        return redirect(url_for("nalozi_za_isplatu"))

    if potvrda.status_isplate != "Kreirana":
        flash("Isplata je već obrađena.")
        return redirect(url_for("nalozi_za_isplatu"))

    potvrda.status_isplate = "Izvršena"
    potvrda.datum_isplate = date.today()
    db.session.commit()
    flash("Isplata je uspešno evidentirana!")
    return redirect(url_for("nalozi_za_isplatu"))


# =================================
# 19. KREIRANJE IZVESTAJA O PRODAJI
# =================================

@app.route("/izvestaji-o-prodaji", methods=["GET", "POST"])
@zahtevaj_ulogu("prodavac")
def izvestaji_o_prodaji():

    objekti = ProdajniObjekat.query.filter_by(
        sifra_korisnika=session["korisnik_id"]
    ).all()

    if request.method == "POST":

        sifra_objekta = request.form.get("sifra_objekta", "")
        period_od_text = request.form.get("period_od", "")
        period_do_text = request.form.get("period_do", "")

        if not all([sifra_objekta, period_od_text, period_do_text]):
            flash("Popunite sva polja za izveštaj.")
            return redirect(url_for("izvestaji_o_prodaji"))

        try:
            period_od = date.fromisoformat(period_od_text)
            period_do = date.fromisoformat(period_do_text)

        except ValueError:
            flash("Unesite ispravne datume.")
            return redirect(url_for("izvestaji_o_prodaji"))

        if period_od > period_do:
            flash("Početni datum ne može biti posle krajnjeg datuma.")
            return redirect(url_for("izvestaji_o_prodaji"))

        objekat = (
            ProdajniObjekat.query.filter_by(
                sifra_objekta=int(sifra_objekta),
                sifra_korisnika=session["korisnik_id"]
            ).first()
            if sifra_objekta.isdigit()
            else None
        )

        if not objekat:
            flash("Izabrani prodajni objekat ne postoji.")
            return redirect(url_for("izvestaji_o_prodaji"))

        izvestaj = IzvestajOProdaji(
            period_od=period_od,
            period_do=period_do,
            datum_izvestaja=date.today(),
            sifra_objekta=objekat.sifra_objekta
        )

        db.session.add(izvestaj)
        db.session.flush()

        prodaja = (
            db.session.query(
                Artikal.sifra_artikla,
                db.func.sum(SadrzajRezervacije.kolicina),
                db.func.sum(
                    SadrzajRezervacije.kolicina *
                    db.func.coalesce(
                        SadrzajPonude.akcijska_cena,
                        SadrzajPonude.redovna_cena
                    )
                )
            )
            .join(
                SadrzajPonude,
                db.and_(
                    SadrzajPonude.sifra_ponude ==
                    SadrzajRezervacije.sifra_ponude,
                    SadrzajPonude.sifra_artikla ==
                    SadrzajRezervacije.sifra_artikla
                )
            )
            .join(
                Artikal,
                Artikal.sifra_artikla ==
                SadrzajRezervacije.sifra_artikla
            )
            .join(
                Ponuda,
                Ponuda.sifra_ponude ==
                SadrzajRezervacije.sifra_ponude
            )
            .join(
                Rezervacija,
                Rezervacija.sifra_rezervacije ==
                SadrzajRezervacije.sifra_rezervacije
            )
            .join(
                Uplata,
                Uplata.sifra_rezervacije ==
                Rezervacija.sifra_rezervacije
            )
            .filter(
                Ponuda.sifra_objekta == objekat.sifra_objekta,
                Uplata.datum_uplate >= period_od,
                Uplata.datum_uplate <= period_do
            )
            .group_by(Artikal.sifra_artikla)
            .all()
        )

        for sifra_artikla, kolicina, iznos in prodaja:

            stavka = SadrzajIzvestaja(
                sifra_izvestaja=izvestaj.sifra_izvestaja,
                sifra_artikla=sifra_artikla,
                prodata_kolicina=kolicina or 0,
                ostvaren_iznos=iznos or 0
            )

            db.session.add(stavka)

        db.session.commit()

        flash("Izveštaj je uspešno kreiran!")
        return redirect(url_for("izvestaji_o_prodaji"))

    izvestaji = (
        db.session.query(
            IzvestajOProdaji,
            ProdajniObjekat
        )
        .join(
            ProdajniObjekat,
            IzvestajOProdaji.sifra_objekta ==
            ProdajniObjekat.sifra_objekta
        )
        .filter(
            ProdajniObjekat.sifra_korisnika == session["korisnik_id"]
        )
        .order_by(
            IzvestajOProdaji.datum_izvestaja.desc()
        )
        .all()
    )

    return render_template(
        "izvestaji_o_prodaji.html",
        objekti=objekti,
        izvestaji=izvestaji
    )


# =================================
# 20. DETALJI IZVESTAJA
# =================================

@app.route("/izvestaj/<int:sifra_izvestaja>")
@zahtevaj_ulogu("prodavac")
def detalji_izvestaja(sifra_izvestaja):

    izvestaj = IzvestajOProdaji.query.get_or_404(
        sifra_izvestaja
    )

    objekat = db.session.get(ProdajniObjekat, izvestaj.sifra_objekta)
    if not objekat or objekat.sifra_korisnika != session["korisnik_id"]:
        flash("Nemate dozvolu za ovaj izveštaj.")
        return redirect(url_for("izvestaji_o_prodaji"))

    stavke = (
        db.session.query(
            SadrzajIzvestaja,
            Artikal,
            JedinicaMere
        )
        .join(
            Artikal,
            SadrzajIzvestaja.sifra_artikla ==
            Artikal.sifra_artikla
        )
        .join(
            JedinicaMere,
            Artikal.sifra_jedinice ==
            JedinicaMere.sifra_jedinice
        )
        .filter(
            SadrzajIzvestaja.sifra_izvestaja ==
            sifra_izvestaja
        )
        .all()
    )

    return render_template(
        "detalji_izvestaja.html",
        izvestaj=izvestaj,
        stavke=stavke
    )


# =================================
# 21. POCETNI PODACI I POKRETANJE
# =================================

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        # Dodavanje novih kolona u postojecu bazu
        with db.engine.begin() as konekcija:

            kolone_korisnika = [
                red[1] for red in konekcija.exec_driver_sql(
                    "PRAGMA table_info(korisnici)"
                ).fetchall()
            ]

            if "uloga" not in kolone_korisnika:
                konekcija.exec_driver_sql("""
                    ALTER TABLE korisnici
                    ADD COLUMN uloga VARCHAR(20) NOT NULL DEFAULT 'kupac'
                """)

            kolone_objekta = [
                red[1] for red in konekcija.exec_driver_sql(
                    "PRAGMA table_info(prodajni_objekti)"
                ).fetchall()
            ]

            if "sifra_korisnika" not in kolone_objekta:
                konekcija.exec_driver_sql("""
                    ALTER TABLE prodajni_objekti
                    ADD COLUMN sifra_korisnika INTEGER
                    REFERENCES korisnici(sifra_korisnika)
                """)

        # Statusi rezervacija
        for naziv in ["Kreirana", "Otkazana", "Preuzeta"]:
            if not StatusRezervacije.query.filter_by(
                opis_statusa=naziv
            ).first():
                db.session.add(StatusRezervacije(opis_statusa=naziv))

        # Jedinice mere
        for naziv in [
            "Kilogram", "Gram", "Litar",
            "Mililitar", "Komad", "Pakovanje"
        ]:
            if not JedinicaMere.query.filter_by(
                naziv_jedinice=naziv
            ).first():
                db.session.add(JedinicaMere(naziv_jedinice=naziv))

        # Statusi ponuda
        for naziv in ["Aktivna", "Istekla", "Neaktivna"]:
            if not StatusPonude.query.filter_by(
                opis_statusa=naziv
            ).first():
                db.session.add(StatusPonude(opis_statusa=naziv))

        # Nacini placanja
        for naziv in [
            "Gotovina", "Platna kartica", "Prenos na račun"
        ]:
            if not NacinPlacanja.query.filter_by(
                naziv_nacina=naziv
            ).first():
                db.session.add(NacinPlacanja(naziv_nacina=naziv))

        db.session.commit()

    app.run(host="0.0.0.0", port=5000, debug=True)
    
