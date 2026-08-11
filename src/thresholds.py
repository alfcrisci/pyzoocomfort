"""Soglie di classificazione WBGT per specie."""

from dataclasses import dataclass
from typing import List

SPECIES = ("horse", "dog", "cat", "cattle", "sheep", "broiler", "layer")


@dataclass(frozen=True)
class Band:
    """Un intervallo di rischio: [da, a) con etichetta e livello."""

    lo: float
    hi: float
    level: int
    label: str


# ----------------------------------------------------------------------
# CAVALLO - standard FEI (Schroter & Marlin, 1996), nativo in WBGT
# ----------------------------------------------------------------------
_HORSE = [
    Band(float("-inf"), 28, 1, "nessun rischio"),
    Band(28, 30, 2, "precauzioni"),
    Band(30, 32, 3, "raffreddamento aggressivo"),
    Band(32, 33, 4, "pericoloso"),
    Band(33, float("inf"), 5, "da evitare"),
]

# ----------------------------------------------------------------------
# BOVINO - THI classico da latte (Armstrong, 1994, J. Dairy Sci. 77:2044),
# convertito in WBGT equivalente assumendo RH di riferimento 60%.
# THI<=71 comfort, 72-79 lieve, 80-89 moderato, >=90 severo.
# ----------------------------------------------------------------------
_CATTLE = [
    Band(float("-inf"), 20, 1, "comfort"),
    Band(20, 25, 2, "stress lieve"),
    Band(25, 32, 3, "stress moderato"),
    Band(32, float("inf"), 4, "stress severo"),
]

# ----------------------------------------------------------------------
# OVINO - Song et al. (2022), Front Vet Sci 9:846981 (Turpan black sheep),
# convertito in WBGT equivalente assumendo RH di riferimento 60%.
# THI<=72 nessuno stress, 73-77 lieve, 78-89 moderato, >=90 severo.
# ----------------------------------------------------------------------
_SHEEP = [
    Band(float("-inf"), 21, 1, "nessuno stress"),
    Band(21, 24, 2, "stress lieve"),
    Band(24, 32, 3, "stress moderato"),
    Band(32, float("inf"), 4, "stress severo"),
]

# ----------------------------------------------------------------------
# CANE - soglia prudenziale NON ufficiale, da policy operativa K9
# (~30C aria come tetto per lavoro attivo continuo). Punto di rottura
# THI~72-74 confermato indipendentemente da Burgio et al. (2024).
# ----------------------------------------------------------------------
_DOG = [
    Band(float("-inf"), 24, 1, "sicuro"),
    Band(24, 27, 2, "attenzione"),
    Band(27, 30, 3, "pericolo - limitare attivita'"),
    Band(30, float("inf"), 4, "emergenza - sospendere attivita' fisica"),
]

# ----------------------------------------------------------------------
# GATTO - Nunez Favre et al. (2022), Theriogenology 187:182-187,
# doi:10.1016/j.theriogenology.2022.05.004. Soglie THI convertite in WBGT
# equivalente sui punti T/RH effettivamente riportati nello studio.
# THI<=72 nessun effetto, 72-78 stress moderato, >78 stress severo.
# NOTA: studio su qualita' seminale in gatti maschi, non su comfort
# generale: trattare come indicatore prudenziale.
# ----------------------------------------------------------------------
_CAT = [
    Band(float("-inf"), 20, 1, "sicuro"),
    Band(20, 24, 2, "stress moderato (soglia iniziale)"),
    Band(24, 26, 3, "stress moderato (soglia superiore)"),
    Band(26, float("inf"), 4, "stress severo"),
]

# ----------------------------------------------------------------------
# BROILER (pollo da carne) - THI in condizioni controllate: termoneutro a
# THI=67 (21C/60%RH), stress severo testato a THI=84 (33C/60%RH), con
# calo del 30% dell'ingestione e del 51% dell'incremento ponderale.
# Fonte: studio su broiler in camera climatica, THI 67-84 (ScienceDirect
# 2024, "Effects of heat stress on growth performance, physiological
# responses, and carcass traits in broilers"). Soglie THI convertite in
# WBGT equivalente assumendo RH di riferimento 60%. La banda intermedia
# (stress lieve) e' interpolata tra i due estremi documentati, non
# misurata direttamente.
# ----------------------------------------------------------------------
_BROILER = [
    Band(float("-inf"), 17, 1, "comfort (termoneutro)"),
    Band(17, 23, 2, "stress lieve (interpolato)"),
    Band(23, 29, 3, "stress moderato-severo"),
    Band(29, float("inf"), 4, "stress estremo (oltre range sperimentale)"),
]

# ----------------------------------------------------------------------
# LAYER (gallina ovaiola) - soglia di calo della produzione di uova a
# THI=74, identificata come punto di rottura statistico in uno studio su
# galline native thailandesi Pradu Hang dum (THI medio annuo osservato
# 76.6, massimo 82). Fonte: "The genetic impact of heat stress on the egg
# production of Thai native chickens" (PMC9897533). Le ovaiole mostrano
# stress a THI piu' bassi dei broiler per il minore metabolismo (Swennen
# et al. 2007; Purswell et al. 2012). Soglie THI convertite in WBGT
# equivalente assumendo RH di riferimento 60%. Solo la prima soglia (74)
# e' un punto di rottura statisticamente identificato; la banda "severo"
# e' estrapolata oltre i valori tipici osservati nello studio.
# ----------------------------------------------------------------------
_LAYER = [
    Band(float("-inf"), 22, 1, "nessun effetto significativo"),
    Band(22, 26, 2, "stress moderato (calo produzione uova)"),
    Band(26, float("inf"), 3, "stress severo (estrapolato)"),
]

_TABLES = {
    "horse": _HORSE,
    "cattle": _CATTLE,
    "sheep": _SHEEP,
    "dog": _DOG,
    "cat": _CAT,
    "broiler": _BROILER,
    "layer": _LAYER,
}


def thresholds_wbgt(species: str) -> List[Band]:
    """
    Restituisce la lista di Band (soglie di rischio WBGT) per la specie
    indicata.

    Parameters
    ----------
    species : str
        Una tra "horse", "dog", "cat", "cattle", "sheep".

    Returns
    -------
    list of Band
        Bande ordinate per livello crescente di rischio.

    Fonti e limiti
    --------------
    - horse: standard ufficiale FEI, nativo in WBGT.
    - cattle: Armstrong (1994), standard zootecnico piu' citato in
      letteratura; soglie originali in THI, convertite in WBGT
      equivalente assumendo RH=60% (approssimazione).
    - sheep: Song et al. (2022, Front Vet Sci); stessa nota di conversione
      del bovino.
    - cat: Nunez Favre et al. (2022, Theriogenology); soglie convertite
      sui punti T/RH effettivamente misurati nello studio (piu' solide
      della conversione a RH fissa usata per bovino/ovino), ma lo studio
      originale misura qualita' seminale, non benessere generale.
    - dog: approssimazione prudenziale non ufficiale (policy K9); punto
      di rottura THI confermato in letteratura (Burgio et al. 2024).
    - broiler: studio in camera climatica (ScienceDirect 2024), THI
      67 (termoneutro) - 84 (stress severo testato, -30% ingestione,
      -51% incremento ponderale). Banda intermedia interpolata.
    - layer: soglia di calo produzione uova a THI=74 (studio su galline
      native thailandesi, PMC9897533); banda "severo" estrapolata oltre
      i valori tipici osservati nello studio (THI medio 76.6, max 82).
    """
    if species not in _TABLES:
        raise ValueError(
            f"Specie non valida: {species!r}. Usa una tra {SPECIES}."
        )
    return _TABLES[species]
