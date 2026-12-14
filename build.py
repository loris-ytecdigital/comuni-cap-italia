#!/usr/bin/env python3
"""Rigenera dati/comuni.csv e dati/cap.csv dalle fonti ufficiali (solo libreria standard).

Fonti:
- ISTAT, Elenco dei comuni italiani (CC BY 4.0): comuni, codice ISTAT, provincia, regione.
- GeoNames, codici postali IT (CC BY 4.0): CAP e localita'.
Il codice ISTAT serve solo come chiave: non va mostrato all'utente finale.
"""
import csv, io, re, sys, unicodedata, urllib.request, zipfile, collections

ISTAT = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"
GEONAMES = "https://download.geonames.org/export/zip/IT.zip"
SARDEGNA = {"CA", "CI", "VS", "OG", "OT", "SS", "NU", "OR", "SU"}


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": "comuni-cap-italia"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def chiave(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def comuni_istat(raw):
    righe = list(csv.reader(io.StringIO(raw.decode("cp1252")), delimiter=";"))
    h = [c.replace("\n", " ") for c in righe[0]]
    col = lambda nome: next(i for i, c in enumerate(h) if c.startswith(nome))
    i_cod, i_nome, i_alt = col("Codice Comune formato alfanumerico"), col("Denominazione in italiano"), col("Denominazione (Italiana e straniera)")
    i_sig, i_prov, i_reg = col("Sigla automobilistica"), col("Denominazione dell'Unit"), col("Denominazione Regione")
    out = []
    for r in righe[1:]:
        if len(r) > i_sig and r[i_cod].strip():
            out.append({"codice_istat": r[i_cod].strip(), "comune": r[i_nome].strip(), "altri_nomi": r[i_alt].strip(),
                        "sigla_provincia": r[i_sig].strip(), "provincia": r[i_prov].strip(), "regione": r[i_reg].strip()})
    return out


def cap_geonames(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        testo = z.read("IT.txt").decode("utf-8")
    # colonne: paese, cap, localita', regione, cod. regione, provincia, sigla, ...
    return [(r[1], r[2], r[6]) for r in (l.split("\t") for l in testo.splitlines()) if len(r) > 6]


def abbina(comuni, geo):
    per_nome = collections.defaultdict(set)
    for c in comuni:
        for nome in {c["comune"], *c["altri_nomi"].split("/")}:
            per_nome[(c["sigla_provincia"], chiave(nome))].add(c["codice_istat"])
    # GeoNames usa ancora le province sarde soppresse (CI, VS, OG, OT): in Sardegna si confronta per regione
    sardi = collections.defaultdict(set)
    for (sig, k), cods in per_nome.items():
        if sig in SARDEGNA:
            sardi[k] |= cods
    righe, cap_comuni, resto = set(), collections.defaultdict(set), []
    # 1) la localita' ha il nome del comune (stessa provincia; in Sardegna stessa regione)
    for cap, loc, sig in geo:
        cod = per_nome.get((sig, chiave(loc))) or (sardi.get(chiave(loc)) if sig in SARDEGNA else None)
        if cod and len(cod) == 1:
            c = next(iter(cod)); righe.add((c, cap, loc)); cap_comuni[cap].add(c)
        else:
            resto.append((cap, loc, sig))
    # 2) frazioni: si tengono solo se il loro CAP appartiene a un solo comune
    for cap, loc, sig in resto:
        if len(cap_comuni.get(cap, ())) == 1:
            righe.add((next(iter(cap_comuni[cap])), cap, loc))
    # 3) comuni ancora senza CAP (fusioni, nomi cambiati): nome GeoNames contenuto nel nome ISTAT, stessa provincia
    con_cap = {r[0] for r in righe}
    for c in comuni:
        if c["codice_istat"] in con_cap:
            continue
        k = chiave(c["comune"])
        for cap, loc, sig in geo:
            kl = chiave(loc)
            if (sig == c["sigla_provincia"] or {sig, c["sigla_provincia"]} <= SARDEGNA) and len(kl) >= 5 and k.startswith(kl) and len(cap_comuni.get(cap, ())) <= 1:
                righe.add((c["codice_istat"], cap, loc))
    return sorted(righe)


def main():
    comuni = comuni_istat(scarica(ISTAT))
    righe = abbina(comuni, cap_geonames(scarica(GEONAMES)))
    if len(comuni) < 7000 or len(righe) < 8000:
        sys.exit(f"Dati sospetti: {len(comuni)} comuni, {len(righe)} righe CAP. Nessun file scritto.")
    campi = ["codice_istat", "comune", "sigla_provincia", "provincia", "regione"]
    with open("dati/comuni.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, campi, extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(sorted(comuni, key=lambda c: c["codice_istat"]))
    with open("dati/cap.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["codice_istat", "cap", "localita"]); w.writerows(righe)
    senza = sorted(c["comune"] + " (" + c["sigla_provincia"] + ")" for c in comuni if c["codice_istat"] not in {r[0] for r in righe})
    with open("dati/comuni_senza_cap.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(senza) + ("\n" if senza else ""))
    print(f"{len(comuni)} comuni, {len(righe)} righe comune-CAP, {len({r[1] for r in righe})} CAP distinti, {len(senza)} comuni senza CAP")


if __name__ == "__main__":
    main()
