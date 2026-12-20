"""Bot juge : combine cours, nouvelles, valorisation et analystes en un score et un classement.
Lit nouvelles.csv, valorisation.csv et analystes.csv (produits par les autres bots) et écrit juge.csv.
Même méthode que l'onglet 5-Juge. Outil d'aide à la réflexion, pas un conseil financier."""
import csv
import datetime as dt
import sys

import pandas as pd
import yfinance as yf

# --- Réglages : gardez-les identiques à ceux de l'onglet 5-Juge (colonnes K et L) ---
POIDS = {"nouvelles": 0.15, "momentum": 0.15, "valorisation": 0.40, "analystes": 0.30}
ECART_MAX = 0.30      # écart qui donne la note maximale
SEUIL = 0.25          # au-delà de +/- ce seuil : Favorable / Défavorable
AGE_MAX_JOURS = {"nouvelles.csv": 4, "analystes.csv": 10}   # au-delà, la donnée est jugée périmée
SORTIE = "juge.csv"
COMPAGNIES = {
    "GMIN.TO": ("G Mining", "Mines"),
    "AEM.TO": ("Agnico Eagle", "Mines"),
    "ABX.TO": ("Barrick", "Mines"),
    "WPM.TO": ("Wheaton", "Mines"),
    "FNV.TO": ("Franco-Nevada", "Mines"),
    "K.TO": ("Kinross", "Mines"),
    "LUG.TO": ("Lundin Gold", "Mines"),
    "PAAS.TO": ("Pan American Silver", "Mines"),
    "AGI.TO": ("Alamos", "Mines"),
    "EQX.TO": ("Equinox Gold", "Mines"),
    "EDV.TO": ("Endeavour", "Mines"),
    "IMG.TO": ("IAMGOLD", "Mines"),
    "BTO.TO": ("B2Gold", "Mines"),
    "ELD.TO": ("Eldorado", "Mines"),
    "OR.TO": ("OR Royalties", "Mines"),
    "TXG.TO": ("Torex", "Mines"),
    "DPM.TO": ("DPM Metals", "Mines"),
    "TECK-B.TO": ("Teck", "Mines"),
    "FM.TO": ("First Quantum", "Mines"),
    "IVN.TO": ("Ivanhoe", "Mines"),
    "LUN.TO": ("Lundin Mining", "Mines"),
    "HBM.TO": ("Hudbay", "Mines"),
    "CS.TO": ("Capstone Copper", "Mines"),
    "CCO.TO": ("Cameco", "Mines"),
    "NTR.TO": ("Nutrien", "Mines"),
    "CNQ.TO": ("Canadian Natural", "Énergie"),
    "SU.TO": ("Suncor", "Énergie"),
    "CVE.TO": ("Cenovus", "Énergie"),
    "IMO.TO": ("Imperial Oil", "Énergie"),
    "TOU.TO": ("Tourmaline", "Énergie"),
    "WCP.TO": ("Whitecap", "Énergie"),
    "ENB.TO": ("Enbridge", "Énergie"),
    "TRP.TO": ("TC Energy", "Énergie"),
    "PPL.TO": ("Pembina", "Énergie"),
    "KEY.TO": ("Keyera", "Énergie"),
    "PEY.TO": ("Peyto", "Énergie"),
    "TVE.TO": ("Tamarack Valley", "Énergie"),
    "BTE.TO": ("Baytex", "Énergie"),
    "ATH.TO": ("Athabasca Oil", "Énergie"),
    "NVA.TO": ("NuVista", "Énergie"),
    "POU.TO": ("Paramount", "Énergie"),
    "FRU.TO": ("Freehold", "Énergie"),
    "TPZ.TO": ("Topaz", "Énergie"),
    "PSK.TO": ("PrairieSky", "Énergie"),
    "XOM": ("Exxon Mobil", "Énergie"),
    "CVX": ("Chevron", "Énergie"),
    "COP": ("ConocoPhillips", "Énergie"),
    "EOG": ("EOG Resources", "Énergie"),
    "OXY": ("Occidental", "Énergie"),
    "SLB": ("SLB", "Énergie"),
    "SHOP.TO": ("Shopify", "Technologie"),
    "CSU.TO": ("Constellation Software", "Technologie"),
    "GIB-A.TO": ("CGI", "Technologie"),
    "OTEX.TO": ("OpenText", "Technologie"),
    "DSG.TO": ("Descartes", "Technologie"),
    "KXS.TO": ("Kinaxis", "Technologie"),
    "CLS.TO": ("Celestica", "Technologie"),
    "BB.TO": ("BlackBerry", "Technologie"),
    "LSPD.TO": ("Lightspeed", "Technologie"),
    "DCBO.TO": ("Docebo", "Technologie"),
    "MSFT": ("Microsoft", "Technologie"),
    "AAPL": ("Apple", "Technologie"),
    "NVDA": ("Nvidia", "Technologie"),
    "GOOGL": ("Alphabet", "Technologie"),
    "AMZN": ("Amazon", "Technologie"),
    "META": ("Meta", "Technologie"),
    "AVGO": ("Broadcom", "Technologie"),
    "AMD": ("AMD", "Technologie"),
    "TSM": ("TSMC", "Technologie"),
    "ASML": ("ASML", "Technologie"),
    "ORCL": ("Oracle", "Technologie"),
    "CRM": ("Salesforce", "Technologie"),
    "ADBE": ("Adobe", "Technologie"),
    "MU": ("Micron", "Technologie"),
    "PLTR": ("Palantir", "Technologie"),
    "RY.TO": ("Banque Royale", "Finance"),
    "TD.TO": ("Banque TD", "Finance"),
    "BMO.TO": ("BMO", "Finance"),
    "BNS.TO": ("Scotia", "Finance"),
    "CM.TO": ("CIBC", "Finance"),
    "NA.TO": ("Banque Nationale", "Finance"),
    "EQB.TO": ("EQB", "Finance"),
    "MFC.TO": ("Manuvie", "Finance"),
    "SLF.TO": ("Sun Life", "Finance"),
    "GWO.TO": ("Great-West", "Finance"),
    "IAG.TO": ("iA Groupe financier", "Finance"),
    "IFC.TO": ("Intact", "Finance"),
    "FFH.TO": ("Fairfax", "Finance"),
    "DFY.TO": ("Definity", "Finance"),
    "BN.TO": ("Brookfield", "Finance"),
    "BAM.TO": ("Brookfield Asset Mgmt", "Finance"),
    "POW.TO": ("Power Corporation", "Finance"),
    "IGM.TO": ("IGM", "Finance"),
    "X.TO": ("Groupe TMX", "Finance"),
    "JPM": ("JPMorgan", "Finance"),
    "BAC": ("Bank of America", "Finance"),
    "GS": ("Goldman Sachs", "Finance"),
    "MS": ("Morgan Stanley", "Finance"),
    "V": ("Visa", "Finance"),
    "MA": ("Mastercard", "Finance"),
    "LMT": ("Lockheed Martin", "Défense"),
    "RTX": ("RTX", "Défense"),
    "NOC": ("Northrop Grumman", "Défense"),
    "GD": ("General Dynamics", "Défense"),
    "LHX": ("L3Harris", "Défense"),
    "HII": ("Huntington Ingalls", "Défense"),
    "LDOS": ("Leidos", "Défense"),
    "BAH": ("Booz Allen Hamilton", "Défense"),
    "TXT": ("Textron", "Défense"),
    "HWM": ("Howmet Aerospace", "Défense"),
    "TDG": ("TransDigm", "Défense"),
    "CW": ("Curtiss-Wright", "Défense"),
    "BWXT": ("BWX Technologies", "Défense"),
    "CACI": ("CACI International", "Défense"),
    "KTOS": ("Kratos Defense", "Défense"),
    "AVAV": ("AeroVironment", "Défense"),
    "MRCY": ("Mercury Systems", "Défense"),
    "DRS": ("Leonardo DRS", "Défense"),
    "RKLB": ("Rocket Lab", "Défense"),
    "SAIC": ("SAIC", "Défense"),
    "CAE.TO": ("CAE", "Défense"),
    "MDA.TO": ("MDA Space", "Défense"),
    "MAL.TO": ("Magellan Aerospace", "Défense"),
    "CGY.TO": ("Calian", "Défense"),
    "BBD-B.TO": ("Bombardier", "Défense"),
}


def lire(fichier):
    try:
        with open(fichier, newline="", encoding="utf-8-sig") as f:
            lignes = list(csv.DictReader(f))
    except FileNotFoundError:
        sys.exit(f"{fichier} introuvable : lancez d'abord le bot correspondant.")
    limite = AGE_MAX_JOURS.get(fichier)
    out = {}
    for r in lignes:
        if limite and r.get("Date"):
            age = (dt.date.today() - dt.date.fromisoformat(r["Date"])).days
            if age > limite:
                continue          # donnée périmée : traitée comme manquante
        out[r["Symbole"]] = r
    return out


def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def borne(x):
    return max(-1.0, min(1.0, x / ECART_MAX))


nouv, valo, anal = lire("nouvelles.csv"), lire("valorisation.csv"), lire("analystes.csv")
prix = yf.download(list(COMPAGNIES), period="8mo", auto_adjust=False, progress=False)
if prix.empty:
    sys.exit("Aucun cours reçu : juge.csv non modifié.")
prix = prix["Close"]

resultats = []
for sym, (nom, secteur) in COMPAGNIES.items():
    s = prix[sym].dropna() if sym in prix else pd.Series(dtype=float)
    dernier = float(s.iloc[-1]) if len(s) else None
    ancien = s[s.index <= s.index[-1] - pd.DateOffset(months=6)] if len(s) else s
    mom = dernier / float(ancien.iloc[-1]) - 1 if dernier and not ancien.empty else None

    ton = nombre(nouv.get(sym, {}).get("Ton (-1, 0, 1)"))
    a, m = nombre(valo.get(sym, {}).get("Multiple actuel")), nombre(valo.get(sym, {}).get("Multiple des comparables"))
    pot_val = m / a - 1 if a and m else None
    cible = nombre(anal.get(sym, {}).get("Cours cible"))
    pot_ana = cible / dernier - 1 if cible and dernier else None

    manquants = [n for n, v in (("nouvelles", ton), ("cours", mom), ("valorisation", pot_val), ("analystes", pot_ana)) if v is None]
    if manquants:
        score, verdict = None, "Données manquantes"
        expl = "Manquant : " + ", ".join(manquants) + "."
    else:
        score = (ton * POIDS["nouvelles"] + borne(mom) * POIDS["momentum"]
                 + borne(pot_val) * POIDS["valorisation"] + borne(pot_ana) * POIDS["analystes"])
        verdict = "Favorable" if score > SEUIL else "Défavorable" if score < -SEUIL else "Neutre"
        mot = {1: "positives", 0: "neutres", -1: "négatives"}[int(ton)]
        expl = (f"Nouvelles {mot} ; cours {mom:+.0%} sur 6 mois ; "
                f"multiple {a:.1f} vs {m:.1f} pour le secteur ({pot_val:+.0%}) ; "
                f"cible des analystes {pot_ana:+.0%} vs cours actuel.")
        if abs(pot_val) > ECART_MAX or abs(pot_ana) > ECART_MAX:
            expl += " Écart plafonné dans le calcul."
    resultats.append({"sym": sym, "nom": nom, "secteur": secteur, "score": score, "verdict": verdict, "expl": expl})

notes = sorted((r for r in resultats if r["score"] is not None), key=lambda r: -r["score"])
for i, r in enumerate(notes, 1):
    r["rang"] = i
compteur = {}
for r in notes:
    compteur[r["secteur"]] = compteur.get(r["secteur"], 0) + 1
    r["rang_sect"] = compteur[r["secteur"]]
ordre = notes + [r for r in resultats if r["score"] is None]

if len(notes) < len(COMPAGNIES) * 0.3:
    sys.exit(f"Seulement {len(notes)} compagnies notées : juge.csv non modifié.")

with open(SORTIE, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Rang", "Rang secteur", "Symbole", "Compagnie", "Secteur", "Score", "Verdict", "Explication"])
    for r in ordre:
        w.writerow([r.get("rang", ""), r.get("rang_sect", ""), r["sym"], r["nom"], r["secteur"],
                    "" if r["score"] is None else round(r["score"], 2), r["verdict"], r["expl"]])
print(f"Terminé : {len(notes)} compagnies notées, {len(resultats) - len(notes)} avec données manquantes.")
for r in notes[:5]:
    print("Haut :", r["sym"], round(r["score"], 2))
for r in notes[-5:]:
    print("Bas  :", r["sym"], round(r["score"], 2))
