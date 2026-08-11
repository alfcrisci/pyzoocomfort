"""
pyzoocomfort
==========

Classifica raster WBGT (Wet Bulb Globe Temperature) orari in livelli di
rischio da stress termico per cane, gatto, cavallo, bovino, ovino,
broiler e ovaiola, con metriche derivate (ore a rischio per pixel,
durata massima di episodi consecutivi) concettualmente analoghe agli
indici Work Time Loss (WTL) usati in biometeorologia umana.

Pacchetto gemello di zoocomfort (R): stessa logica, stesse fonti e soglie,
implementazione basata su xarray invece di terra.

Attendibilita' delle soglie (vedi thresholds.py per dettagli e citazioni):
    - cavallo: standard ufficiale FEI, nativo in WBGT
    - bovino:  Armstrong (1994), standard zootecnico di riferimento
    - ovino:   Song et al. (2022)
    - gatto:   Nunez Favre et al. (2022), Theriogenology
    - cane:    approssimazione prudenziale da policy K9
    - broiler: studio in camera climatica (THI 67-84)
    - ovaiola: soglia calo produzione uova (THI=74)

Per bovino, ovino, gatto, cane, broiler e ovaiola le soglie originali
sono in THI (temperatura + umidita') e sono state convertite in WBGT
equivalente: trattare come approssimazione, non come standard WBGT
nativo.
"""

from .thresholds import thresholds_wbgt, SPECIES
from .classify import classify_wbgt
from .risk_metrics import hours_at_risk, max_consecutive_risk, risk_summary
from .process import process_animal_risk

__all__ = [
    "thresholds_wbgt",
    "SPECIES",
    "classify_wbgt",
    "hours_at_risk",
    "max_consecutive_risk",
    "risk_summary",
    "process_animal_risk",
]

__version__ = "0.3.0"
