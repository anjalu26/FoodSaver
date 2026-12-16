from flask import Flask
from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import (
    db, Korisnik, Ponuda, Artikal,
    SadrzajPonude, ProdajniObjekat, StatusPonude,JedinicaMere
)

app=Flask(__name__)

app.config['SECRET_KEY'] = 'foodsaver-tajni-kljuc'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///foodsaver.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


@app.route("/")
def pocetna():
    return render_template(
        "pocetna.html",
        naslov="Food Saver🍃"
    )

@app.route("/kupac") 
def kupac():
    return render_template(
        "kupac.html"
    )

@app.route("/ponude")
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
        .join(
            Ponuda,
            SadrzajPonude.sifra_ponude == Ponuda.sifra_ponude
        )
        .join(
            Artikal,
            SadrzajPonude.sifra_artikla == Artikal.sifra_artikla
        )
        .join(
            ProdajniObjekat,
            Ponuda.sifra_objekta == ProdajniObjekat.sifra_objekta
        )
        .join(
            StatusPonude,
            Ponuda.sifra_statusa_ponude ==
            StatusPonude.sifra_statusa_ponude
        ) 
        .join(
            JedinicaMere,
            Artikal.sifra_jedinice == JedinicaMere.sifra_jedinice
       
        )
    .all()

    )

    return render_template("ponude.html", stavke=stavke)



@app.route("/prodavac") 
def prodavac():
    return render_template(
        "prodavac.html"
    )

@app.route("/registracija", methods=["GET", "POST"])
def registracija():
    if request.method == "POST":
        ime = request.form.get("ime", "").strip()
        prezime = request.form.get("prezime", "").strip()
        email = request.form.get("email", "").strip().lower()
        telefon = request.form.get("telefon", "").strip()
        lozinka = request.form.get("lozinka", "")
        if not all([ime, prezime, email, lozinka]):
            flash("Popunite sva obavezna polja.")
            return redirect(url_for("registracija"))

        postojeci_korisnik = Korisnik.query.filter_by(email=email).first()

        if postojeci_korisnik:
            flash("Korisnik sa ovom email adresom već postoji.")
            return redirect(url_for("registracija"))

        novi_korisnik = Korisnik(
            ime=ime,
            prezime=prezime,
            email=email,
            telefon=telefon or None,
            lozinka=generate_password_hash(lozinka)
        )
        db.session.add(novi_korisnik)
        db.session.commit()

        flash("Registracija je uspešna! Sada se možete prijaviti.")
        return redirect(url_for("prijava"))

    return render_template("registracija.html")

@app.route("/prijava", methods=["GET", "POST"])
def prijava():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        lozinka = request.form.get("lozinka", "")

        korisnik = Korisnik.query.filter_by(email=email).first()

        if korisnik and check_password_hash(korisnik.lozinka, lozinka):
            session["korisnik_id"] = korisnik.sifra_korisnika
            flash("Uspešno ste se prijavili!")
            return redirect(url_for("kupac"))

        flash("Pogrešan email ili lozinka.")

    return render_template("prijava.html")  

@app.route("/odjava")
def odjava():
    session.pop("korisnik_id", None)
    flash("Uspešno ste se odjavili.")
    return redirect(url_for("pocetna"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)