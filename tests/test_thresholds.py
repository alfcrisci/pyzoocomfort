import math

import pytest

from pyzoocomfort.thresholds import thresholds_wbgt, SPECIES


@pytest.mark.parametrize("species", SPECIES)
def test_thresholds_valid_for_every_species(species):
    bands = thresholds_wbgt(species)
    assert len(bands) >= 3

    # copertura continua dell'asse reale
    for prev, curr in zip(bands, bands[1:]):
        assert prev.hi == curr.lo

    assert math.isinf(bands[0].lo) and bands[0].lo < 0
    assert math.isinf(bands[-1].hi) and bands[-1].hi > 0

    # livelli strettamente crescenti
    levels = [b.level for b in bands]
    assert levels == sorted(levels)


def test_thresholds_rejects_invalid_species():
    with pytest.raises(ValueError):
        thresholds_wbgt("elephant")
