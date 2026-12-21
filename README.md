# Food Saver

Food Saver je studentska Flask veb-aplikacija za smanjenje bacanja hrane. Prodajni objekti mogu da objavljuju ponude hrane po sniženim cenama, a kupci mogu da pregledaju ponude i rezervišu raspoložive artikle.

## Funkcionalnosti

- Registracija, prijava i odjava.
- Korisničke uloge: kupac i prodavac.
- Dodavanje prodajnih objekata i artikala.
- Kreiranje i pregled ponuda.
- Rezervisanje raspoložive količine.
- Otkazivanje rezervacije i evidentiranje preuzimanja.
- Evidentiranje uplata.
- Nalozi i potvrde isplata.
- Izveštaji o prodaji.

## Tehnologije

- Python
- Flask
- Flask-SQLAlchemy / SQLAlchemy
- SQLite
- HTML i CSS

## Struktura projekta

FoodSaver/
├── app.py
├── models.py
├── requirements.txt
├── README.md
├── TESTOVI.md
├── docs/
│   ├── opis-projekta.md
│   ├── poslovna-pravila.md
│   ├── er-model.png
│   ├── dijagram-konteksta.png
│   ├── relacioni-model.md
│   ├── podela-rada.md
│   └── AI statement - Food Saver.docx
├── templates/
└── static/


## Pokretanje aplikacije na Windows-u

### 1. Instalirati Python

Instalirati Python.

### 2. Otvoriti folder projekta

U VS Code-u otvoriti folder `FoodSaver`. Terminal otvoriti preko **Terminal → New Terminal**.

### 3. Kreirati virtuelno okruženje

```powershell
py -m venv .venv
```

Aktivirati ga u PowerShell-u:

```powershell
.\.venv\Scripts\Activate.ps1
```

Ako PowerShell blokira aktivaciju, može se koristiti CMD:

```bat
.venv\Scripts\activate.bat
```

### 4. Instalirati biblioteke

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Pokrenuti aplikaciju

```powershell
python app.py
```

Aplikacija se u lokalnom okruženju otvara na:

http://127.0.0.1:5000

Pri prvom pokretanju aplikacija kreira SQLite bazu i početne šifarnike u folderu `instance/`.

## Baza podataka

Aplikacija koristi SQLite bazu `instance/foodsaver.db`. Lokalna baza nije deo Git repozitorijuma; aplikacija je kreira pri pokretanju.

Modeli i veze opisani su u `docs/relacioni-model.md`, a grafički prikaz nalazi se u `docs/er-model.png`.

## Dokumentacija i testiranje

- `docs/opis-projekta.md` – opis aplikacije i funkcionalnosti.
- `docs/poslovna-pravila.md` – poslovna pravila.
- `docs/podela-rada.md` – podela rada u timu .
- `docs/AI statement - Food Saver.docx` – popunjen nacrt u zvaničnom obrascu.
- `TESTOVI.md` – plan ručnog testiranja i evidencija rezultata.


## Poznate granice trenutne verzije

- U trenutnom kodu nisu pronađeni model i funkcionalnosti donacija.
- Nije pronađena posebna funkcionalnost za brisanje ponude niti opšta forma za izmenu ponude. Proveriti zahtev predmeta za kompletnu CRUD pokrivenost.
- Evidentiranje uplate nije integracija sa stvarnim platnim procesorom.
- Pre javnog produkcionog postavljanja potrebno je izdvojiti tajni ključ iz koda, isključiti debug režim, dodati odgovarajuću CSRF zaštitu i izvršiti bezbednosnu proveru.
