# Food Saver – plan ručnog testiranja

Ovaj dokument je plan i evidencija testiranja.

## Okruženje za testiranje

- Aplikacija: Food Saver (Flask)
- Baza: SQLite 
- Testiranje: ručno kroz veb-pregledač i proverom podataka u aplikaciji/bazi

## Testiranje:

### TEST-01 – Registracija novog kupca

- **Preduslov:** email adresa ne postoji u bazi.
- **Koraci:** otvoriti registraciju; uneti ime, prezime, jedinstven email, lozinku i ulogu-kupac; poslati formu.
- **Očekivano:** nalog se kreira i prikazuje se poruka o uspešnoj registraciji.
- **Stvarni rezultat:** Nalog je uspešno kreiran i kupaci ima uvid u dostupne ponude i rezervacije.

### TEST-02 – Sprečavanje duplog emaila

- **Preduslov:** korisnik sa test email adresom već postoji.
- **Koraci:** pokušati registraciju sa istom email adresom.
- **Očekivano:** registracija se odbija i prikazuje se poruka da korisnik već postoji.
- **Stvarni rezultat:** aplikacija izbacuje da email adresa već postoji.

### TEST-03 – Prijava sa pogrešnom lozinkom

- **Preduslov:** postoji registrovan nalog.
- **Koraci:** uneti ispravan email i pogrešnu lozinku.
- **Očekivano:** korisnik nije prijavljen; prikazuje se poruka o pogrešnim podacima.
- **Stvarni rezultat:** prijava nije uspešna, izbacuje da je pogrešna lozinka.

### TEST-04 – Zaštita stranica prema ulozi

- **Preduslov:** postoje  nalozi kupca i prodavca.
- **Koraci:** prijaviti se kao kupac i pokušati pristup stranici namenjenoj prodavcu, a zatim obrnuto.
- **Očekivano:** korisnik ne dobija pristup funkcionalnostima druge uloge i preusmerava se na odgovarajuću stranicu.
- **Stvarni rezultat:**aplikacija ne dozvoljav akupcu da vidi podatke koje unosi prodavac i obrnuto.


### TEST-05 – Dodavanje prodajnog objekta

- **Preduslov:** prijavljen je prodavac.
- **Koraci:** uneti naziv, adresu i mesto; sačuvati objekat.
- **Očekivano:** objekat se čuva i povezuje sa prijavljenim prodavcem.
- **Stvarni rezultat:** objekat je sačuvan i povezuje se sa prijavljenim prodavcem.


### TEST-06 – Kreiranje ponude sa ispravnim podacima

- **Preduslov:** prodavac ima prodajni objekat; postoje šifarnici statusa i jedinica mere.
- **Koraci:** kreirati ponudu sa važećim datumom, pozitivnom količinom i pozitivnom akcijskom cenom; ako je uneta redovna cena, neka bude veća od akcijske.
- **Očekivano:** ponuda i stavka ponude se čuvaju i kupac može da ih vidi ako je ponuda aktivna i nije istekla.
- **Stvarni rezultat:** ponuda i stavka ponude se čuvaju i kupac može da ih vidi ako je ponuda aktivna i nije istekla.

### TEST-07 – Neispravna količina ili cena ponude

- **Preduslov:** prijavljen je prodavac.
- **Koraci:** pokušati kreiranje ponude sa količinom 0 ili negativnom akcijskom cenom.
- **Očekivano:** sistem odbija unos i ne kreira ponudu.
- **Stvarni rezultat:** sistem odbija unos i ne kreira ponudu.


### TEST-08 – Kreiranje rezervacije u okviru raspoložive količine

- **Preduslov:** aktivna ponuda ima raspoloživu količinu najmanje 2; prijavljen je kupac.
- **Koraci:** rezervisati 2 jedinice i izabrati dozvoljen datum preuzimanja.
- **Očekivano:** rezervacija se kreira i prikazuje u „Moje rezervacije“.
- **Stvarni rezultat:**rezervacija se kreira i prikazuje u „Moje rezervacije“.

### TEST-09 – Rezervacija veće količine od raspoložive

- **Preduslov:** ponuda ima raspoloživu količinu 2.
- **Koraci:** pokušati rezervisati 3 jedinice.
- **Očekivano:** rezervacija se odbija i ne nastaje nova rezervacija.
- **Stvarni rezultat:** rezervacija je odbijena i nije evidentirana 


### TEST-10 – Otkazivanje rezervacije

- **Preduslov:** kupac ima sopstvenu rezervaciju u statusu „Kreirana“.
- **Koraci:** pokrenuti otkazivanje rezervacije.
- **Očekivano:** status postaje „Otkazana“, kreira se zapis u tabeli otkazivanja, a količina se ponovo računa kao raspoloživa.
- **Stvarni rezultat:** status postaje „Otkazana“, kreira se zapis u tabeli otkazivanja, a količina se ponovo računa kao raspoloživa.

### TEST-11 – Potvrda preuzimanja

- **Preduslov:** kupac ima sopstvenu rezervaciju u statusu „Kreirana“.
- **Koraci:** potvrditi preuzimanje.
- **Očekivano:** status rezervacije postaje „Preuzeta“ i kreira se zapis u tabeli preuzimanja.
- **Stvarni rezultat:**status rezervacije postaje „Preuzeta“ i kreira se zapis u tabeli preuzimanja.

### TEST-12 – Evidentiranje uplate

- **Preduslov:** rezervacija je u statusu „Preuzeta“ i još nema evidentiranu uplatu.
- **Koraci:** otvoriti uplatu, izabrati način plaćanja i potvrditi unos.
- **Očekivano:** uplata se evidentira u bazi.
- **Stvarni rezultat:** uplata se evidentira u bazi.



### TEST-13 – Kreiranje izveštaja sa ispravnim periodom

- **Preduslov:** prijavljen je prodavac i ima svoj prodajni objekat.
- **Koraci:** izabrati objekat i period u kome je početni datum pre ili jednak krajnjem datumu; kreirati izveštaj.
- **Očekivano:** izveštaj se čuva i prikazuje u listi izveštaja.
- **Stvarni rezultat:** izveštaj se čuva i prikazuje u listi izveštaja.


