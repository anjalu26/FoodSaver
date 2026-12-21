# Food Saver – poslovna pravila

Ovaj dokument opisuje pravila koja se mogu prepoznati u trenutnoj implementaciji aplikacije.

## Korisnički nalozi i pristup

1. Korisnik mora uneti ime, prezime, email i lozinku prilikom registracije.
2. Dozvoljene uloge su `kupac` i `prodavac`.
3. Lozinka mora imati najmanje šest karaktera.
4. Email adresa mora biti jedinstvena.
5. Lozinka se čuva kao heš, a ne kao običan tekst.
6. Stranice namenjene kupcu ili prodavcu zahtevaju prijavu i odgovarajuću ulogu.

## Prodajni objekti i artikli

7. Prodajni objekat mora imati naziv, adresu i mesto.
8. Prodajni objekat se povezuje sa korisnikom koji ga je uneo.
9. Prodavac može da bira samo svoje prodajne objekte pri kreiranju ponude i izveštaja.
10. Artikal mora imati naziv i jedinicu mere.

## Ponude

11. Ponuda mora biti povezana sa postojećim prodajnim objektom i statusom ponude.
12. Pri kreiranju ponude obavezni su objekat, status, naziv artikla, jedinica mere, količina, akcijska cena i rok važenja.
13. Količina i akcijska cena moraju biti veće od nule.
14. Rok važenja ponude ne može biti u prošlosti.
15. Ako je uneta redovna cena, ona mora biti veća od nule i veća od akcijske cene.
16. Kupcima se prikazuju ponude sa statusom „Aktivna“ i rokom važenja koji nije istekao.

## Rezervacije

17. Rezervaciju može kreirati prijavljeni kupac.
18. Rezervacija mora se odnositi na postojeću stavku ponude.
19. Ponuda mora biti aktivna i ne sme biti istekla.
20. Količina rezervacije mora biti veća od nule i ne sme biti veća od trenutno raspoložive količine.
21. Raspoloživa količina računa se kao količina iz ponude umanjena za količine rezervacija koje nisu otkazane.
22. Datum preuzimanja ne može biti u prošlosti niti posle roka važenja ponude.
23. Kupac može otkazati samo svoju rezervaciju koja je u statusu „Kreirana“.
24. Otkazana rezervacija menja status u „Otkazana“ i evidentira se zapis o otkazivanju.
25. Potvrda preuzimanja dozvoljena je za sopstvenu rezervaciju u statusu „Kreirana“; nakon potvrde status postaje „Preuzeta“.

## Uplate i izveštaji

26. Uplata se evidentira tek nakon preuzimanja rezervacije.
27. Za jednu rezervaciju nije dozvoljeno evidentirati drugu uplatu ako već postoji evidentirana uplata.
28. Nalog za isplatu mora biti povezan sa prodajnim objektom.
29. Prodavac može potvrditi isplatu samo za objekat koji pripada njegovom nalogu.
30. Isplata se može potvrditi samo dok je njen status „Kreirana“.
31. Period izveštaja mora imati početni datum koji nije posle krajnjeg datuma.
32. Prodavac može kreirati i pregledati izveštaje samo za svoje prodajne objekte.

## Napomena o pravilima koja treba dodatno proveriti

- Trenutni kod ne sadrži funkcionalnost donacija.
- U kodu nije pronađena posebna CRUD stranica za izmenu i brisanje ponuda. Postoje zahtevi za izmenu ponude kao modeli baze, ali to nije isto što i kompletna korisnička funkcionalnost izmene ponude.
- Provera raspoložive količine postoji u toku rezervacije, ali zaštitu od istovremenih rezervacija više korisnika treba dodatno testirati.
- Zaštita od CSRF napada i ograničenje metoda za odjavu treba dodatno razmotriti.
