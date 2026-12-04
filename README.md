# pyzoocomfort <img src="docs/logo.png" align="right" height="139" alt="pyzoocomfort logo" />

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21886543.svg)](https://doi.org/10.5281/zenodo.21886543)

Pacchetto Python IBE CNR per le previsioni/monitoraggio animale basato su WBGT (Wet Bulb Globe
Temperature) orari in livelli di rischio da stress termico per **cane**,
**gatto**, **cavallo**, **bovino** e **ovino**,**Broiler** e **Galline Ovaiole**  con metriche derivate (ore
a rischio , durata massima di episodi consecutivi). 

## Installazione

```bash
pip install git+https://github.com/alfcrisci/pyzoocomfort.git    # installazione in modalita' editabile
```

## Attendibilita' delle soglie

| Specie   | Fonte soglie                                    | Stato                              |
|----------|---------------------------------------------------|--------------------------------------|
| Cavallo  | Standard FEI (Schroter & Marlin 1996)             | Validato, ufficiale, nativo in WBGT  |
| Bovino   | Armstrong (1994), J. Dairy Sci.                   | Standard di riferimento zootecnico   |
| Ovino    | Song et al. (2022), Front Vet Sci                 | Studio specifico, THI convertito     |
| Gatto    | Nunez Favre et al. (2022), Theriogenology         | Studio specifico, THI convertito     |
| Cane     | Adattato da policy operative K9                   | Prudenziale, punto critico confermato (Burgio et al. 2024) |
| Broiler  | Studio in camera climatica, THI 67-84 (2024)      | Estremi documentati, banda intermedia interpolata |
| Ovaiola  | Soglia calo produzione uova, THI=74 (PMC9897533)  | Un solo punto di rottura documentato, resto estrapolato |

Per bovino, ovino, gatto e cane le soglie originali sono in THI
(temperatura + umidita') e sono state convertite in WBGT equivalente:
vedi le docstring in `thresholds.py` per il dettaglio completo di ogni
conversione e i suoi limiti.

## Esempio d'uso

```python
import xarray as xr
from pyzoocomfort import (
    classify_wbgt, hours_at_risk, max_consecutive_risk,
    risk_summary, process_animal_risk,
)

wbgt = xr.open_dataarray("wbgt_hourly.nc")  # dimensione 'time' + spaziali

# elaborazione completa per tutte e cinque le specie
risultati = process_animal_risk(
    wbgt,
    species=["horse", "dog", "cat", "cattle", "sheep"],
    critical_level=3,
    outdir="output_animal_risk",
)

risk_summary(risultati["horse"]["classified"], "horse")

# solo classificazione, senza scrittura su disco
r_class_cane = classify_wbgt(wbgt, "dog")
r_ore_cane = hours_at_risk(r_class_cane, level=3)
r_durata_cane = max_consecutive_risk(r_class_cane, level=3)
```

## Funzioni principali

- `thresholds_wbgt(species)` — lista di `Band` (soglie/etichette) per specie
- `classify_wbgt(wbgt, species)` — classifica il DataArray orario in livelli di rischio
- `hours_at_risk(r_class, level)` — conteggio ore a rischio per pixel
- `max_consecutive_risk(r_class, level)` — durata massima episodio consecutivo
- `risk_summary(r_class, species)` — riepilogo percentuale per livello
- `process_animal_risk(wbgt, species, critical_level, outdir)` — wrapper end-to-end

# IBE CNR 

## Licenza

Quest'opera è distribuita con licenza **Creative Commons Attribuzione 4.0 Internazionale (CC BY 4.0)**.

© 2026 Alfonso Crisci, Marco Morabito, Felicia Menicucci e Andrea Viviano.

Se utilizzi, modifichi o distribuisci questo codice o i relativi dati, sei tenuto a citare gli autori originali e a includere un collegamento alla licenza ufficiale.

*   Visualizza il [Riassunto della Licenza](https://creativecommons.org/licenses/by/4.0/deed.it)
*   Leggi il [Testo Legale Completo](https://creativecommons.org)
