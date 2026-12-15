"""Perceived-safety scoring for the pilot area.

These scores compare route environments. They do not predict crime or
guarantee personal safety. Every edge gets five components in [0, 1] for each
night hour; activity and refuge change through the night as venues close and
streets empty, the other three stay the same. The composite weights the
components by how often women in the YourGround NSW survey gave the matching
reason for feeling unsafe.
"""

from __future__ import annotations

import re
from math import inf, log1p
from typing import Any, Mapping, Sequence


Point = tuple[float, float]

COMPONENT_KEYS = (
    "lighting",
    "activity",
    "surveillance",
    "refuge",
    "enclosure",
)

# Share of the 729 unsafe pins in YourGround NSW (CrowdSpot and Monash XYX Lab,
# June 2024, Table D6.1) that gave the reason closest to each component:
# "Lighting is bad" 57%, "There are no people around" 39%, "No passive
# surveillance" 17%, "Feels isolated" 42% (no one to turn to) and "Feel trapped
# here" 17%. Normalised so the weights sum to 1.
UNSAFE_PIN_SHARES = {
    "lighting": 57,
    "activity": 39,
    "surveillance": 17,
    "refuge": 42,
    "enclosure": 17,
}
COMPONENT_WEIGHTS = {
    component: share / sum(UNSAFE_PIN_SHARES.values())
    for component, share in UNSAFE_PIN_SHARES.items()
}

NIGHT_HOURS = (19, 20, 21, 22, 23, 0, 1, 2)
SURVEY_HOURS = NIGHT_HOURS[:5]
# The hour whose composite is also exported as an edge's single `safety`.
REFERENCE_HOUR = 21

LIGHT_RADIUS_M = 25
# About one light every 33 m along the edge counts as fully lit.
WELL_LIT_PER_100_M = 3
ADDRESS_RADIUS_M = 40
# About the 90th percentile of edges in the pilot area.
BUSY_ADDRESSES_PER_100_M = 400
FRONTAGE_RADIUS_M = 25
VENUE_RADIUS_M = 120
# Distance-weighted open venues at which the venue part of activity tops out.
BUSY_VENUE_WEIGHT = 6
REFUGE_NEAR_M = 50
REFUGE_FAR_M = 400
# Campus Security patrols the Camperdown/Darlington campus around the clock;
# its emergency help points, scored by distance like a staffed place, lift
# the edges near them above this floor.
CAMPUS_REFUGE = 0.55
PEDESTRIAN_MATCH_RADIUS_M = 150

# Lighting a path's class implies when no light is mapped beside it. Public
# roads are lit by Ausgrid, whose lights are not published; paths away from
# roads often are not lit at all.
LIGHT_BASE = {
    "primary": 0.80,
    "primary_link": 0.80,
    "secondary": 0.80,
    "secondary_link": 0.80,
    "tertiary": 0.75,
    "tertiary_link": 0.75,
    "unclassified": 0.65,
    "residential": 0.65,
    "living_street": 0.65,
    "pedestrian": 0.60,
    "corridor": 0.70,
    "service": 0.40,
    "cycleway": 0.45,
    "footway": 0.45,
    "path": 0.30,
    "steps": 0.35,
    "track": 0.20,
}
SIDEWALK_LIGHT_BASE = 0.65

# Passers-by and traffic a street class brings at 19:00 without venues; scaled
# down through the night by the City's continuous pedestrian counters.
STREET_BASE = {
    "primary": 0.55,
    "primary_link": 0.45,
    "secondary": 0.50,
    "secondary_link": 0.45,
    "tertiary": 0.45,
    "tertiary_link": 0.40,
    "unclassified": 0.35,
    "residential": 0.30,
    "living_street": 0.30,
    "pedestrian": 0.35,
    "corridor": 0.30,
    "service": 0.15,
    "cycleway": 0.20,
    "footway": 0.25,
    "path": 0.10,
    "steps": 0.15,
    "track": 0.05,
}

# Closing hours run past 24 after midnight (02:00 is 26); 30 means all night.
ALL_NIGHT = 30.0

# Closing hour assumed for an OSM point with no usable opening_hours.
VENUE_CLOSING_HOURS = {
    "bar": 24.0,
    "pub": 24.0,
    "nightclub": 27.0,
    "biergarten": 23.0,
    "restaurant": 22.0,
    "fast_food": 23.0,
    "food_court": 21.0,
    "ice_cream": 22.0,
    "cafe": 17.0,
    "cinema": 23.0,
    "theatre": 23.0,
    "arts_centre": 22.0,
    "library": 21.0,
    "community_centre": 21.0,
    "pharmacy": 20.0,
    "fuel": 24.0,
    "police": ALL_NIGHT,
    "hospital": ALL_NIGHT,
    "fire_station": ALL_NIGHT,
    "fitness_centre": 22.0,
    "sports_centre": 22.0,
}
SHOP_CLOSING_HOURS = {
    "convenience": 23.0,
    "supermarket": 22.0,
    "alcohol": 21.0,
}
OTHER_SHOP_CLOSES = 18.0

# Staffed places a walker could step into and ask for help.
REFUGE_KINDS = {
    "licensed_premises",
    "bar",
    "pub",
    "nightclub",
    "biergarten",
    "restaurant",
    "fast_food",
    "food_court",
    "cafe",
    "cinema",
    "theatre",
    "library",
    "community_centre",
    "pharmacy",
    "fuel",
    "police",
    "hospital",
    "fire_station",
    "convenience",
    "supermarket",
    "department_store",
    "mall",
}


def clamp(value: float) -> float:
    """Keep a score between 0 and 1."""
    return max(0.0, min(1.0, value))


_TIME_RANGE = re.compile(r"(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})")


def latest_closing_hour(opening_hours: str) -> float | None:
    """Latest closing time in a simple OSM opening_hours value, or None.

    Only the hours matter here, not the days: "Mo-Sa 10:00-03:00" closes at
    27 (03:00 the next morning). Values without a time range return None.
    """
    text = opening_hours.strip()
    if text == "24/7":
        return ALL_NIGHT
    closing_hours: list[float] = []
    for open_h, open_m, close_h, close_m in _TIME_RANGE.findall(text):
        opens = int(open_h) + int(open_m) / 60
        closes = int(close_h) + int(close_m) / 60
        if closes <= opens:
            closes += 24
        closing_hours.append(min(closes, ALL_NIGHT))
    return max(closing_hours) if closing_hours else None


def osm_venue(tags: Mapping[str, str]) -> tuple[str, float] | None:
    """(kind, closing hour) for an OSM point that draws people, else None."""
    amenity = tags.get("amenity", "")
    leisure = tags.get("leisure", "")
    shop = tags.get("shop", "")
    if amenity in VENUE_CLOSING_HOURS:
        kind, closes = amenity, VENUE_CLOSING_HOURS[amenity]
    elif leisure in VENUE_CLOSING_HOURS:
        kind, closes = leisure, VENUE_CLOSING_HOURS[leisure]
    elif shop:
        kind, closes = shop, SHOP_CLOSING_HOURS.get(shop, OTHER_SHOP_CLOSES)
    else:
        return None
    if tags.get("opening_hours"):
        stated = latest_closing_hour(tags["opening_hours"])
        if stated is not None:
            closes = stated
    return kind, closes


def licence_closing_hour(premises: Mapping[str, Any]) -> float:
    """Closing hour implied by a liquor licence's authorised trading hours.

    Standard hours end at midnight. "Reduced trading" means less than that by
    an unpublished amount, assumed here to be one hour. A licence to trade
    after midnight is assumed to close at 02:00, and one past 03:00 to stay
    open all night.
    """
    if premises.get("after3") or premises.get("after5"):
        return ALL_NIGHT
    if premises.get("after12"):
        return 26.0
    if premises.get("reduced"):
        return 23.0
    return 24.0


def is_open(closes: float, hour: int) -> bool:
    """Whether a venue closing at `closes` is open during clock hour `hour`.

    Evening venues are assumed to be open from 19:00, so only closing matters.
    """
    night_hour = hour + 24 if hour < 12 else hour
    return night_hour < closes


def calculate_lighting(
    tags: Mapping[str, str],
    length_m: float,
    light_count: int = 0,
) -> tuple[float, str]:
    """Score lighting from mapped council lights, the OSM lit tag or road class.

    `light_count` is the number of City lights and lit poles within
    LIGHT_RADIUS_M of the edge. Their density along the edge lifts the score
    from 0.65 (one light) to 0.95 (one every 33 m or closer).
    """
    lighting_tag = tags.get("lit", "").lower()
    base = LIGHT_BASE.get(tags.get("highway", ""), 0.40)
    if tags.get("footway") == "sidewalk":
        base = max(base, SIDEWALK_LIGHT_BASE)

    if light_count > 0:
        per_100_m = light_count / max(length_m, 30) * 100
        measured = 0.65 + 0.30 * min(1.0, per_100_m / WELL_LIT_PER_100_M)
        return round(max(base, measured), 3), "direct_city"

    if lighting_tag in {"yes", "automatic", "24/7"}:
        return max(base, 0.75), "direct_osm"

    if lighting_tag == "no":
        return 0.15, "direct_osm"

    return base, "road_class_inferred"


def street_activity(
    tags: Mapping[str, str],
    hour_ratio: float,
    count_score: float | None = None,
) -> float:
    """People on the street itself at one hour.

    A nearby City walking-count site gives a measured score; otherwise the road
    class gives an evening baseline, scaled by the citywide decline that hour.
    """
    baseline = STREET_BASE.get(tags.get("highway", ""), 0.20) * hour_ratio
    if count_score is None:
        return baseline
    return max(baseline, count_score)


def calculate_activity(
    open_venue_weight: float,
    street: float,
) -> float:
    """Combine open venues nearby with people on the street.

    `open_venue_weight` sums 1 - distance / VENUE_RADIUS_M over venues open
    that hour. Either source alone can make a street busy, so they combine
    like independent chances: 1 - (1 - venues) * (1 - street).
    """
    venues = 0.80 * min(
        1.0,
        log1p(max(0.0, open_venue_weight)) / log1p(BUSY_VENUE_WEIGHT),
    )
    return round(clamp(1 - (1 - venues) * (1 - street)), 3)


def calculate_surveillance(
    tags: Mapping[str, str],
    length_m: float,
    addresses: int = 0,
    frontage: float = 0.0,
) -> tuple[float, str]:
    """Estimate natural surveillance: homes and buildings overlooking the edge.

    `addresses` counts NSW address points within ADDRESS_RADIUS_M (each unit
    in a block is one more set of windows). `frontage` is the share of the
    edge within FRONTAGE_RADIUS_M of a mapped building, which also covers
    the University's buildings that carry no street address.
    """
    per_100_m = addresses / max(length_m, 20) * 100
    homes = min(1.0, log1p(per_100_m) / log1p(BUSY_ADDRESSES_PER_100_M))
    overlooked = max(homes, 0.5 * clamp(frontage))
    score = 0.15 + 0.70 * overlooked
    sidewalk = tags.get("sidewalk", "")
    if sidewalk in {"both", "left", "right", "yes"} or tags.get("footway") == "sidewalk":
        score += 0.10

    if addresses > 0:
        evidence = "address_points"
    elif frontage > 0:
        evidence = "building_frontage"
    else:
        evidence = "none_nearby"
    return round(clamp(score), 3), evidence


def _refuge_by_distance(distance_m: float) -> float:
    span = REFUGE_FAR_M - REFUGE_NEAR_M
    return 0.90 - 0.70 * clamp((distance_m - REFUGE_NEAR_M) / span)


def calculate_refuge(
    distance_m: float,
    on_campus: bool = False,
    help_point_distance_m: float = inf,
) -> tuple[float, str]:
    """Score how close the nearest help is at one hour.

    Help is an open, staffed place or a campus emergency help point, which
    calls Campus Security at any hour. Either scores 0.90 within
    REFUGE_NEAR_M, falling linearly to 0.20 at REFUGE_FAR_M. On the
    University campus, Campus Security patrols set a floor.
    """
    nearest = min(distance_m, help_point_distance_m)
    score = _refuge_by_distance(nearest)
    if distance_m <= REFUGE_FAR_M and distance_m <= help_point_distance_m:
        evidence = "open_venue"
    elif help_point_distance_m <= REFUGE_FAR_M:
        evidence = "help_point"
    elif on_campus:
        evidence = "campus_security"
    else:
        evidence = "none_nearby"
    if on_campus:
        score = max(score, CAMPUS_REFUGE)
    return round(score, 3), evidence


def calculate_enclosure(
    tags: Mapping[str, str],
    in_park: bool = False,
) -> tuple[float, str]:
    """Score whether a segment is open, or enclosed or cut off with few exits."""
    if tags.get("tunnel") not in {None, "no"}:
        return 0.10, "direct_osm"

    if (
        tags.get("covered") == "yes"
        or tags.get("indoor") == "yes"
    ):
        return 0.25, "direct_osm"

    if in_park:
        return 0.45, "park"

    return 0.75, "open_segment_inferred"


def composite(components: Mapping[str, float]) -> float:
    """Weighted mean of the five components."""
    return round(
        clamp(
            sum(
                COMPONENT_WEIGHTS[component] * components[component]
                for component in COMPONENT_KEYS
            )
        ),
        3,
    )


def score_edge(
    tags: Mapping[str, str],
    length_m: float,
    *,
    light_count: int = 0,
    addresses: int = 0,
    frontage: float = 0.0,
    in_park: bool = False,
    on_campus: bool = False,
    help_point_distance: float = inf,
    open_venue_weights: Sequence[float] | None = None,
    refuge_distances: Sequence[float] | None = None,
    count_scores: Sequence[float] | None = None,
    hour_ratios: Sequence[float] | None = None,
    hours: Sequence[int] = NIGHT_HOURS,
) -> dict[str, Any]:
    """Score one edge for every hour in `hours`.

    The per-hour inputs are indexed like `hours`. Lighting, surveillance and
    enclosure are single values; activity, refuge and safety are lists.
    `safety` is the composite at REFERENCE_HOUR (or the first hour).
    """
    slots = len(hours)
    open_venue_weights = open_venue_weights or [0.0] * slots
    refuge_distances = refuge_distances or [inf] * slots
    hour_ratios = hour_ratios or [1.0] * slots

    lighting, lighting_evidence = calculate_lighting(tags, length_m, light_count)
    surveillance, surveillance_evidence = calculate_surveillance(
        tags, length_m, addresses, frontage
    )
    enclosure, enclosure_evidence = calculate_enclosure(tags, in_park)

    activity: list[float] = []
    refuge: list[float] = []
    safety_by_hour: list[float] = []
    refuge_evidence = "none_nearby"
    reference = hours.index(REFERENCE_HOUR) if REFERENCE_HOUR in hours else 0
    for slot in range(slots):
        street = street_activity(
            tags,
            hour_ratios[slot],
            count_scores[slot] if count_scores is not None else None,
        )
        activity_now = calculate_activity(open_venue_weights[slot], street)
        refuge_now, evidence_now = calculate_refuge(
            refuge_distances[slot], on_campus, help_point_distance
        )
        if slot == reference:
            refuge_evidence = evidence_now
        activity.append(activity_now)
        refuge.append(refuge_now)
        safety_by_hour.append(
            composite(
                {
                    "lighting": lighting,
                    "activity": activity_now,
                    "surveillance": surveillance,
                    "refuge": refuge_now,
                    "enclosure": enclosure,
                }
            )
        )

    if count_scores is not None:
        activity_evidence = "pedestrian_count"
    elif open_venue_weights[reference] > 0:
        activity_evidence = "open_venues"
    else:
        activity_evidence = "road_class_inferred"

    return {
        "lighting": lighting,
        "activity": activity,
        "surveillance": surveillance,
        "refuge": refuge,
        "enclosure": enclosure,
        "safety_by_hour": safety_by_hour,
        "safety": safety_by_hour[reference],
        "lighting_evidence": lighting_evidence,
        "activity_evidence": activity_evidence,
        "surveillance_evidence": surveillance_evidence,
        "refuge_evidence": refuge_evidence,
        "enclosure_evidence": enclosure_evidence,
    }
