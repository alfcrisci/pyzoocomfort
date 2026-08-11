"""Classificazione di un DataArray WBGT orario in livelli di rischio."""

import numpy as np
import xarray as xr

from .thresholds import thresholds_wbgt


def classify_wbgt(wbgt: xr.DataArray, species: str) -> xr.DataArray:
    """
    Classifica un DataArray WBGT orario in livelli di rischio per la
    specie indicata.

    Parameters
    ----------
    wbgt : xarray.DataArray
        Valori WBGT in gradi Celsius, con una dimensione temporale (es.
        "time") e opzionalmente dimensioni spaziali (es. "lat", "lon").
    species : str
        Una tra "horse", "dog", "cat", "cattle", "sheep".

    Returns
    -------
    xarray.DataArray
        Stessa shape/coordinate di ``wbgt``, con valori interi
        corrispondenti al livello di rischio (vedi thresholds_wbgt()).
        Gli attributi ``species`` e ``thresholds`` sono aggiunti per uso
        da parte di risk_summary().
    """
    if not isinstance(wbgt, xr.DataArray):
        raise TypeError("'wbgt' deve essere un xarray.DataArray.")

    bands = thresholds_wbgt(species)

    result = xr.full_like(wbgt, fill_value=np.nan, dtype=float)
    for band in bands:
        mask = (wbgt >= band.lo) & (wbgt < band.hi)
        result = xr.where(mask, band.level, result)

    result = result.astype("int16")
    result.name = f"{species}_risk_level"
    result.attrs["species"] = species
    result.attrs["long_name"] = f"Livello di rischio da stress termico ({species})"
    result.attrs["thresholds"] = "; ".join(
        f"{b.level}={b.label} [{b.lo},{b.hi})" for b in bands
    )
    return result
