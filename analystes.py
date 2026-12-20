"""Bot des analystes : cours cible moyen et recommandation de consensus (Yahoo Finance).
Écrit analystes.csv (5 colonnes, comme l'onglet 4-Analystes). Une ligne par compagnie."""
import csv
import datetime as dt
import sys
import time

import yfinance as yf

SORTIE = "analystes.csv"
COMPAGNIES = {
    "GMIN.TO": "Mines",
    "AEM.TO": "Mines",
    "ABX.TO": "Mines",
    "WPM.TO": "Mines",
    "FNV.TO": "Mines",
    "K.TO": "Mines",
    "LUG.TO": "Mines",
    "PAAS.TO": "Mines",
    "AGI.TO": "Mines",
    "EQX.TO": "Mines",
    "EDV.TO": "Mines",
    "IMG.TO": "Mines",
    "BTO.TO": "Mines",
    "ELD.TO": "Mines",
    "OR.TO": "Mines",
    "TXG.TO": "Mines",
    "DPM.TO": "Mines",
    "TECK-B.TO": "Mines",
    "FM.TO": "Mines",
    "IVN.TO": "Mines",
    "LUN.TO": "Mines",
    "HBM.TO": "Mines",
    "CS.TO": "Mines",
    "CCO.TO": "Mines",
    "NTR.TO": "Mines",
    "CNQ.TO": "Énergie",
    "SU.TO": "Énergie",
    "CVE.TO": "Énergie",
    "IMO.TO": "Énergie",
    "TOU.TO": "Énergie",
    "WCP.TO": "Énergie",
    "ENB.TO": "Énergie",
    "TRP.TO": "Énergie",
    "PPL.TO": "Énergie",
    "KEY.TO": "Énergie",
    "PEY.TO": "Énergie",
    "TVE.TO": "Énergie",
    "BTE.TO": "Énergie",
    "ATH.TO": "Énergie",
    "NVA.TO": "Énergie",
    "POU.TO": "Énergie",
    "FRU.TO": "Énergie",
    "TPZ.TO": "Énergie",
    "PSK.TO": "Énergie",
    "XOM": "Énergie",
    "CVX": "Énergie",
    "COP": "Énergie",
    "EOG": "Énergie",
    "OXY": "Énergie",
    "SLB": "Énergie",
    "SHOP.TO": "Technologie",
    "CSU.TO": "Technologie",
    "GIB-A.TO": "Technologie",
    "OTEX.TO": "Technologie",
    "DSG.TO": "Technologie",
    "KXS.TO": "Technologie",
    "CLS.TO": "Technologie",
    "BB.TO": "Technologie",
    "LSPD.TO": "Technologie",
    "DCBO.TO": "Technologie",
    "MSFT": "Technologie",
    "AAPL": "Technologie",
    "NVDA": "Technologie",
    "GOOGL": "Technologie",
    "AMZN": "Technologie",
    "META": "Technologie",
    "AVGO": "Technologie",
    "AMD": "Technologie",
    "TSM": "Technologie",
    "ASML": "Technologie",
    "ORCL": "Technologie",
    "CRM": "Technologie",
    "ADBE": "Technologie",
    "MU": "Technologie",
    "PLTR": "Technologie",
    "RY.TO": "Finance",
    "TD.TO": "Finance",
    "BMO.TO": "Finance",
    "BNS.TO": "Finance",
    "CM.TO": "Finance",
    "NA.TO": "Finance",
    "EQB.TO": "Finance",
    "MFC.TO": "Finance",
    "SLF.TO": "Finance",
    "GWO.TO": "Finance",
    "IAG.TO": "Finance",
    "IFC.TO": "Finance",
    "FFH.TO": "Finance",
    "DFY.TO": "Finance",
    "BN.TO": "Finance",
    "BAM.TO": "Finance",
    "POW.TO": "Finance",
    "IGM.TO": "Finance",
    "X.TO": "Finance",
    "JPM": "Finance",
    "BAC": "Finance",
    "GS": "Finance",
    "MS": "Finance",
    "V": "Finance",
    "MA": "Finance",
    "LMT": "Lockheed Martin",
    "RTX": "RTX",
    "NOC": "Northrop Grumman",
    "GD": "General Dynamics",
    "LHX": "L3Harris",
    "HII": "Huntington Ingalls",
    "LDOS": "Leidos",
    "BAH": "Booz Allen Hamilton",
    "TXT": "Textron",
    "HWM": "Howmet Aerospace",
    "TDG": "TransDigm",
    "CW": "Curtiss-Wright",
    "BWXT": "BWX Technologies",
    "CACI": "CACI International",
    "KTOS": "Kratos Defense",
    "AVAV": "AeroVironment",
    "MRCY": "Mercury Systems",
    "DRS": "Leonardo DRS",
    "RKLB": "Rocket Lab",
    "SAIC": "SAIC",
    "CAE.TO": "CAE",
    "MDA.TO": "MDA Space",
    "MAL.TO": "Magellan Aerospace",
    "CGY.TO": "Calian",
    "BBD-B.TO": "Bombardier",
}

MIN_ANALYSTES = 3      # en dessous, le consensus est trop mince : on laisse vide
TRADUCTION = {"strong_buy": "Achat fort", "buy": "Achat", "hold": "Conserver",
              "underperform": "Sous-performance", "sell": "Vendre"}
aujourdhui = dt.date.today().isoformat()


def consensus(symbole):
    info = yf.Ticker(symbole).info
    cible = info.get("targetMeanPrice")
    prix = info.get("currentPrice") or info.get("regularMarketPrice")
    nb = info.get("numberOfAnalystOpinions") or 0
    if not isinstance(cible, (int, float)) or not prix or nb < MIN_ANALYSTES:
        return None
    # garde-fou contre une devise différente (cible très loin du prix)
    if not 0.3 < cible / prix < 3:
        print(f"{symbole} : cible {cible} incohérente avec le prix {prix}, ignorée")
        return None
    return round(float(cible), 2), nb, TRADUCTION.get(info.get("recommendationKey"), "")


lignes, echecs = [], []
for symbole, nom in COMPAGNIES.items():
    try:
        r = consensus(symbole)
    except Exception as e:
        print(f"{symbole} : {e}")
        echecs.append(symbole)
        r = None
    if r:
        lignes.append([symbole, aujourdhui, f"Consensus ({r[1]} analystes)", r[0], r[2]])
    else:
        lignes.append([symbole, aujourdhui, "Consensus insuffisant ou indisponible", "", ""])
    time.sleep(1)

if len(echecs) > len(COMPAGNIES) / 2:
    sys.exit(f"{len(echecs)} échecs : analystes.csv non modifié.")

with open(SORTIE, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Symbole", "Date", "Firme", "Cours cible", "Recommandation"])
    w.writerows(lignes)
print(f"Terminé : {sum(1 for l in lignes if l[3] != '')} consensus valides, {len(echecs)} échecs.")
