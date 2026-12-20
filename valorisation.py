"""Bot de valorisation : multiple actuel de chaque compagnie vs médiane de son secteur.
Écrit valorisation.csv (4 colonnes, comme l'onglet 3-Valorisation). Estimation relative, pas une valeur intrinsèque."""
import csv
import statistics
import sys
import time

import yfinance as yf

SORTIE = "valorisation.csv"
SECTEURS = {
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
    "LMT": "Défense",
    "RTX": "Défense",
    "NOC": "Défense",
    "GD": "Défense",
    "LHX": "Défense",
    "HII": "Défense",
    "LDOS": "Défense",
    "BAH": "Défense",
    "TXT": "Défense",
    "HWM": "Défense",
    "TDG": "Défense",
    "CW": "Défense",
    "BWXT": "Défense",
    "CACI": "Défense",
    "KTOS": "Défense",
    "AVAV": "Défense",
    "MRCY": "Défense",
    "DRS": "Défense",
    "RKLB": "Défense",
    "SAIC": "Défense",
    "CAE.TO": "Défense",
    "MDA.TO": "Défense",
    "MAL.TO": "Défense",
    "CGY.TO": "Défense",
    "BBD-B.TO": "Défense",
}

# secteur -> (nom de la méthode, champ Yahoo Finance)
METHODES = {
    "Mines": ("VE/BAIIA", "enterpriseToEbitda"),
    "Énergie": ("VE/BAIIA", "enterpriseToEbitda"),
    "Technologie": ("C/B prévisionnel", "forwardPE"),
    "Finance": ("C/B", "trailingPE"),
    "Défense": ("C/B prévisionnel", "forwardPE"),
}
MIN_PAIRS = 5          # nombre minimal de comparables valides pour calculer une médiane
MAX_MULTIPLE = 200     # au-delà, on considère la donnée aberrante


def multiple(symbole):
    champ = METHODES[SECTEURS[symbole]][1]
    v = yf.Ticker(symbole).info.get(champ)
    if isinstance(v, (int, float)) and 0 < v < MAX_MULTIPLE:
        return float(v)
    return None        # négatif, absent ou aberrant : on laisse vide


actuels, echecs = {}, []
for s in SECTEURS:
    try:
        actuels[s] = multiple(s)
    except Exception as e:
        print(f"{s} : {e}")
        echecs.append(s)
        actuels[s] = None
    time.sleep(1)

if len(echecs) > len(SECTEURS) / 2:
    sys.exit(f"{len(echecs)} échecs : valorisation.csv non modifié.")

medianes = {}
for secteur in METHODES:
    valides = [actuels[s] for s in SECTEURS if SECTEURS[s] == secteur and actuels[s] is not None]
    medianes[secteur] = round(statistics.median(valides), 2) if len(valides) >= MIN_PAIRS else None
    print(f"{secteur} : {len(valides)} comparables valides, médiane {medianes[secteur]}")

with open(SORTIE, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Symbole", "Méthode (C/B, VAE/BAIIA, C/VAN)", "Multiple actuel", "Multiple des comparables"])
    for s, secteur in SECTEURS.items():
        a = actuels[s]
        # sans multiple actuel valide, on n'affiche pas de comparable : le Juge verra « données manquantes »
        w.writerow([s, METHODES[secteur][0], "" if a is None else round(a, 2),
                    "" if a is None or medianes[secteur] is None else medianes[secteur]])
print(f"Terminé : {sum(v is not None for v in actuels.values())} multiples valides, {len(echecs)} échecs.")
