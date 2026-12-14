# comuni-cap-italia

Comuni italiani con codice ISTAT, sigla della provincia e CAP, in due CSV pronti da importare.
È pensato per suggerire città e provincia mentre si scrive un indirizzo.

## File

| File | Colonne | Note |
|---|---|---|
| `dati/comuni.csv` | `codice_istat, comune, sigla_provincia, provincia, regione` | Una riga per comune (elenco ISTAT in vigore) |
| `dati/cap.csv` | `codice_istat, cap, localita` | Una riga per coppia comune–CAP–località; i comuni grandi hanno più CAP (Roma 74, Milano 38) |
| `dati/comuni_senza_cap.txt` | nome (sigla) | Comuni nati da fusioni che GeoNames non conosce ancora: il CAP va completato a mano |

`codice_istat` serve **solo come chiave** per collegare i due file e non va mostrato all'utente finale.

## Come si usa

- **CAP → città:** se il CAP appartiene a un solo comune, città e provincia si compilano da sole, restando sempre modificabili. Se appartiene a più comuni, si sceglie da un elenco.
- **Città → CAP:** si scrive la città; se il comune ha più CAP, si sceglie fra i suoi, altrimenti il CAP si compila da solo.
- **Via e numero** restano testo libero, senza controlli.

## Aggiornamento

`python3 build.py` scarica le fonti e riscrive i file; usa solo la libreria standard di Python. Il workflow `aggiorna-dati` lo esegue il 1° di ogni mese e fa un commit solo se i dati sono cambiati.

## Fonti e licenze

- Comuni, codici ISTAT, province e regioni: [ISTAT – Codici statistici delle unità amministrative territoriali](https://www.istat.it/classificazione/codici-dei-comuni-delle-province-e-delle-regioni/), licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it).
- CAP e località: [GeoNames](https://www.geonames.org/), licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it).

I dati derivati in questo repository sono rilasciati con licenza CC BY 4.0, con attribuzione a ISTAT e GeoNames.
Poste Italiane non pubblica l'elenco completo dei CAP, quindi completezza e correttezza non sono garantite. Il CAP suggerito va sempre lasciato modificabile.
