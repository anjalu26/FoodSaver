# Food Saver – opis projekta

## 1. Osnovna ideja

Food Saver je veb-aplikacija za smanjenje bacanja hrane. Omogućava prodajnim i ugostiteljskim objektima da objavljuju ponude hrane po sniženim cenama, a kupcima da pregledaju dostupne ponude i rezervišu željene artikle.

Aplikacija je razvijena kao studentski projekat korišćenjem Python-a, Flask-a, Flask-SQLAlchemy-ja, SQLite baze, HTML-a i CSS-a.

## 2. Cilj sistema

Cilj je da se neprodata hrana ponudi kupcima po povoljnijim cenama umesto da bude bačena. Sistem podržava evidenciju ponuda, rezervacija, preuzimanja, uplata i izveštaja o prodaji.

## 3. Korisničke uloge

### Kupac
- Registruje se i prijavljuje na sistem.
- Pregleda aktivne ponude koje nisu istekle.
- Rezerviše raspoloživu količinu artikla.
- Pregleda svoje rezervacije.
- Otkazuje rezervaciju dok je u statusu „Kreirana“.
- Evidentira preuzimanje i uplatu u skladu sa pravilima aplikacije.

### Prodavac
- Registruje se i prijavljuje na sistem.
- Dodaje prodajni objekat.
- Dodaje artikle i kreira ponude.
- Pregleda i obrađuje podatke vezane za svoje objekte.
- Kreira naloge za isplatu i evidentira njihovo izvršenje.
- Kreira izveštaje o prodaji i pregleda detalje izveštaja.

## 4. Glavne funkcionalnosti

1. Registracija, prijava i odjava korisnika.
2. Razdvajanje pristupa na uloge kupca i prodavca.
3. Evidencija prodajnih objekata, artikala, jedinica mere i statusa ponuda.
4. Kreiranje i pregled ponuda.
5. Rezervisanje raspoložive količine artikla.
6. Otkazivanje rezervacije i oslobađanje rezervisane količine kroz status rezervacije.
7. Evidentiranje preuzimanja i uplata.
8. Evidencija zahteva za obradu i potvrda transakcija.
9. Kreiranje naloga i potvrda isplata.
10. Kreiranje i pregled izveštaja o prodaji.

## 5. Tehnologije

- **Python** – serverska logika.
- **Flask** – veb-okvir.
- **Flask-SQLAlchemy / SQLAlchemy** – ORM i pristup bazi.
- **SQLite** – relaciona baza podataka.
- **HTML** – struktura korisničkog interfejsa.
- **CSS** – izgled i stilizacija stranica.

## 6. Obim i ograničenja trenutne verzije

Dokumentacija opisuje funkcionalnosti pronađene u dostavljenom kodu (`app.py` i `models.py`). U trenutnoj verziji nisu pronađeni model ni korisnički tok za donacije, niti integracija sa stvarnim platnim procesorom. Evidentiranje uplate u aplikaciji predstavlja evidenciju u bazi, a ne stvarno terećenje platne kartice.

Aplikacija je studentski prototip. Pre produkcione upotrebe potrebno je dodatno obezbediti konfiguraciju tajnog ključa, zaštitu formi, bezbednosne provere, migracije baze, obradu grešaka i produkciono pokretanje.
