"""Metriche di rischio derivate: ore a rischio, episodi consecutivi, riepilogo."""

import numpy as np
import xarray as xr

from .thresholds import thresholds_wbgt


def hours_at_risk(r_class: xr.DataArray, level: int, time_dim: str = "time") -> xr.DataArray:
    """
    Numero di ore (layer lungo ``time_dim``) in cui il livello di rischio
    raggiunge o supera ``level``, per pixel. Analogo concettuale di un
    indice Work Time Loss (WTL) applicato al benessere animale.

    Parameters
    ----------
    r_class : xarray.DataArray
        Livelli di rischio, tipicamente prodotto da classify_wbgt().
    level : int
        Livello soglia (inclusivo).
    time_dim : str
        Nome della dimensione temporale su cui contare le ore.

    Returns
    -------
    xarray.DataArray
        Conteggio delle ore a rischio per pixel (dimensione temporale
        ridotta via somma).
    """
    r_bin = (r_class >= level).astype("int16")
    out = r_bin.sum(dim=time_dim)
    out.name = f"hours_at_risk_level_{level}"
    out.attrs["level"] = level
    return out


def _max_run_length(x: np.ndarray, level: int) -> int:
    """Lunghezza massima di una sequenza consecutiva con valore >= level."""
    mask = x >= level
    mask = np.nan_to_num(mask, nan=0).astype(bool)
    if not mask.any():
        return 0
    # trova i confini delle sequenze consecutive di True
    changes = np.diff(mask.astype(int))
    starts = np.where(changes == 1)[0] + 1
    ends = np.where(changes == -1)[0] + 1
    if mask[0]:
        starts = np.r_[0, starts]
    if mask[-1]:
        ends = np.r_[ends, mask.size]
    if starts.size == 0:
        return 0
    return int((ends - starts).max())


def max_consecutive_risk(r_class: xr.DataArray, level: int, time_dim: str = "time") -> xr.DataArray:
    """
    Durata massima (in ore) di un episodio in cui il livello di rischio e'
    rimasto costantemente pari o superiore a ``level``, per pixel. Utile
    per distinguere un picco isolato da un'ondata di calore prolungata.

    Parameters
    ----------
    r_class : xarray.DataArray
        Livelli di rischio, tipicamente prodotto da classify_wbgt().
    level : int
        Livello soglia (inclusivo).
    time_dim : str
        Nome della dimensione temporale lungo cui cercare gli episodi.

    Returns
    -------
    xarray.DataArray
        Durata massima dell'episodio piu' lungo per pixel (stessa unita'
        del passo temporale di ``r_class``, tipicamente ore).
    """
    out = xr.apply_ufunc(
        _max_run_length,
        r_class,
        input_core_dims=[[time_dim]],
        vectorize=True,
        kwargs={"level": level},
        dask="parallelized",
        output_dtypes=[int],
    )
    out.name = f"max_consecutive_hours_level_{level}"
    out.attrs["level"] = level
    return out


def risk_summary(r_class: xr.DataArray, species: str = None) -> dict:
    """
    Riepilogo della distribuzione percentuale delle ore-pixel per livello
    di rischio. Stampa il riepilogo e restituisce un dizionario.

    Parameters
    ----------
    r_class : xarray.DataArray
        Livelli di rischio, tipicamente prodotto da classify_wbgt().
    species : str, optional
        Specie usata per etichettare i livelli. Se None, viene letta
        dall'attributo "species" di ``r_class``, se presente.

    Returns
    -------
    dict
        Mappa livello -> {"label": str, "pct": float}.
    """
    if species is None:
        species = r_class.attrs.get("species")
        if species is None:
            raise ValueError("Specificare 'species' (attributo non trovato su r_class).")

    bands = thresholds_wbgt(species)
    label_by_level = {b.level: b.label for b in bands}

    values = r_class.values
    values = values[~np.isnan(values)] if np.issubdtype(values.dtype, np.floating) else values
    levels, counts = np.unique(values, return_counts=True)
    total = counts.sum()

    out = {}
    print(f"Distribuzione ore-pixel per livello di rischio ({species}):")
    for lv, cnt in zip(levels, counts):
        pct = 100 * cnt / total
        label = label_by_level.get(int(lv), "sconosciuto")
        out[int(lv)] = {"label": label, "pct": round(float(pct), 1)}
        print(f"  livello {int(lv)} ({label}): {pct:.1f}%")

    return out
