# pyzoocomfort

Pacchetto Python per la classificazione di raster WBGT (Wet Bulb Globe
Temperature) orari in livelli di rischio da stress termico per **cane**,
**gatto**, **cavallo**, **bovino** e **ovino**, con metriche derivate (ore
a rischio per pixel, durata massima di episodi consecutivi). Basato su
`xarray`, e' il gemello Python del pacchetto R `zoocomfort`: stesse
soglie, stesse fonti, stessa logica.

## Installazione

```bash
pip install -e .              # installazione in modalita' editabile
pip install -e ".[io]"        # + netCDF4/cfgrib per leggere GRIB2/NetCDF
pip install -e ".[dev]"       # + pytest per i test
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

## Sviluppo

```bash
pytest tests/
```

## Corrispondenza con il pacchetto R

| R                        | Python                     |
|---------------------------|----------------------------|
| `thresholds_wbgt()`       | `thresholds_wbgt()`        |
| `classify_wbgt()`         | `classify_wbgt()`          |
| `hours_at_risk()`         | `hours_at_risk()`          |
| `max_consecutive_risk()`  | `max_consecutive_risk()`   |
| `risk_summary()`          | `risk_summary()`           |
| `process_animal_risk()`   | `process_animal_risk()`    |
| `terra::SpatRaster`       | `xarray.DataArray`         |
