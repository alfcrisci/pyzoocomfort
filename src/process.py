"""Elaborazione end-to-end del rischio da stress termico per una o piu' specie."""

import os
from typing import Dict, Iterable, Optional, Union

import xarray as xr

from .classify import classify_wbgt
from .risk_metrics import hours_at_risk, max_consecutive_risk
from .thresholds import SPECIES


def process_animal_risk(
    wbgt: xr.DataArray,
    species: Iterable[str] = SPECIES,
    critical_level: Union[int, Dict[str, int]] = 3,
    outdir: Optional[str] = None,
    time_dim: str = "time",
) -> Dict[str, Dict[str, xr.DataArray]]:
    """
    Funzione di comodo che incatena classify_wbgt(), hours_at_risk() e
    max_consecutive_risk() per una o piu' specie, con scrittura opzionale
    su disco (NetCDF) dei raster prodotti.

    Parameters
    ----------
    wbgt : xarray.DataArray
        Valori WBGT orari in gradi Celsius (dimensione temporale +
        opzionalmente spaziali).
    species : iterable of str
        Specie da elaborare. Default: tutte e cinque ("horse", "dog",
        "cat", "cattle", "sheep").
    critical_level : int or dict
        Livello critico da usare per hours_at_risk/max_consecutive_risk.
        Se intero singolo, applicato a tutte le specie. Se dict, chiavi
        = nomi specie, valori = livello critico per quella specie.
    outdir : str, optional
        Se fornito, directory in cui scrivere i risultati (NetCDF). Se
        None, i raster non vengono scritti su disco.
    time_dim : str
        Nome della dimensione temporale in ``wbgt``.

    Returns
    -------
    dict
        Dizionario nominato per specie, ciascuno con chiavi
        "classified", "hours", "max_run" (xarray.DataArray).
    """
    species = list(species)
    for sp in species:
        if sp not in SPECIES:
            raise ValueError(f"Specie non valida: {sp!r}. Usa tra {SPECIES}.")

    if isinstance(critical_level, dict):
        levels = critical_level
    else:
        levels = {sp: critical_level for sp in species}

    if outdir is not None:
        os.makedirs(outdir, exist_ok=True)

    risultati: Dict[str, Dict[str, xr.DataArray]] = {}

    for sp in species:
        livello = levels.get(sp)
        if livello is None:
            raise ValueError(f"Livello critico non specificato per la specie: {sp}")

        print(f"Elaborazione specie: {sp}")
        r_class = classify_wbgt(wbgt, sp)
        r_hours = hours_at_risk(r_class, livello, time_dim=time_dim)
        r_run = max_consecutive_risk(r_class, livello, time_dim=time_dim)

        if outdir is not None:
            r_class.to_netcdf(os.path.join(outdir, f"{sp}_rischio_orario.nc"))
            r_hours.to_netcdf(os.path.join(outdir, f"{sp}_ore_a_rischio.nc"))
            r_run.to_netcdf(os.path.join(outdir, f"{sp}_durata_max_episodio.nc"))

        risultati[sp] = {
            "classified": r_class,
            "hours": r_hours,
            "max_run": r_run,
        }

    return risultati
