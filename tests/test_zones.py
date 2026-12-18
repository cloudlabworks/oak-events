import pytest

from oak_events.events import Zone, parse_zones


def test_bare_list_matches_zones_object():
    zones = [{"name": "door", "bbox": [0.0, 0.0, 0.5, 1.0], "z_mm": [500, 2000]}]
    assert parse_zones(zones) == parse_zones({"zones": zones})
    assert parse_zones(zones) == [Zone("door", (0.0, 0.0, 0.5, 1.0), 500, 2000)]


@pytest.mark.parametrize("spec", [{"zones": 3}, 3, "door", None])
def test_not_a_list_is_rejected(spec):
    with pytest.raises(ValueError, match="zones must be a list or an object with a 'zones' list"):
        parse_zones(spec)


def test_zone_without_name_is_rejected():
    with pytest.raises(ValueError, match="each zone needs a name"):
        parse_zones([{"bbox": [0.0, 0.0, 0.5, 1.0]}])
    with pytest.raises(ValueError, match="each zone needs a name"):
        parse_zones(["door"])


@pytest.mark.parametrize("z_mm", [[1000], [500, 1000, 2000], []])
def test_z_mm_with_wrong_length_is_rejected(z_mm):
    with pytest.raises(ValueError, match=r"zone 'door': z_mm must be \[min, max\]"):
        parse_zones([{"name": "door", "z_mm": z_mm}])


def test_duplicate_names_are_rejected():
    with pytest.raises(ValueError, match="zone names must be unique"):
        parse_zones([{"name": "door"}, {"name": "desk"}, {"name": "door"}])


@pytest.mark.parametrize("spec", [[], {"zones": []}, {}])
def test_empty_list_falls_back_to_default_view_zone(spec):
    assert parse_zones(spec) == [Zone("view")]


def test_empty_zone_name_is_rejected():
    with pytest.raises(ValueError, match="zone name must not be empty"):
        Zone("")
    with pytest.raises(ValueError, match="zone name must not be empty"):
        parse_zones([{"name": ""}])


@pytest.mark.parametrize("z_min, z_max", [(2000, 1000), (1000, 1000)])
def test_z_min_not_below_z_max_is_rejected(z_min, z_max):
    with pytest.raises(ValueError, match=r"zone 'door': z_min_mm must be below z_max_mm"):
        Zone("door", z_min_mm=z_min, z_max_mm=z_max)
    with pytest.raises(ValueError, match=r"zone 'door': z_min_mm must be below z_max_mm"):
        parse_zones([{"name": "door", "z_mm": [z_min, z_max]}])


def test_contains_counts_box_edges_as_inside():
    zone = Zone("door", bbox=(0.2, 0.3, 0.6, 0.7))
    for cx, cy in [(0.2, 0.5), (0.6, 0.5), (0.4, 0.3), (0.4, 0.7), (0.2, 0.3), (0.6, 0.7)]:
        assert zone.contains(1000.0, cx, cy)
    for cx, cy in [(0.19, 0.5), (0.61, 0.5), (0.4, 0.29), (0.4, 0.71)]:
        assert not zone.contains(1000.0, cx, cy)


def test_contains_z_bounds_are_inclusive():
    zone = Zone("door", z_min_mm=500, z_max_mm=2000)
    assert zone.contains_z(500)
    assert zone.contains_z(2000)
    assert not zone.contains_z(499)
    assert not zone.contains_z(2001)
