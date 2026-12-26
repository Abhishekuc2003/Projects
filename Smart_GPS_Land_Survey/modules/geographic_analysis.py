import requests
from datetime import datetime, timezone

from shapely.geometry import Point, Polygon, LineString
from pyproj import CRS, Transformer


OVERPASS_URL = "https://overpass-api.de/api/interpreter"

SEARCH_RADIUS_METRES = 5000

FEATURE_CATEGORIES = {
    "Rivers and Streams": [
        ('["waterway"~"river|stream"]', "way"),
    ],
    "Canals and Drains": [
        ('["waterway"~"canal|drain|ditch"]', "way"),
    ],
    "Dams and Weirs": [
        ('["waterway"~"dam|weir"]', "way"),
        ('["man_made"~"dam|weir"]', "way"),
        ('["waterway"~"dam|weir"]', "node"),
        ('["man_made"~"dam|weir"]', "node"),
    ],
    "Reservoirs": [
        ('["water"="reservoir"]', "way"),
        ('["landuse"="reservoir"]', "way"),
        ('["man_made"="reservoir_covered"]', "way"),
        ('["water"="reservoir"]', "node"),
    ],
    "Lakes and Ponds": [
        ('["natural"="water"]', "way"),
        ('["water"~"lake|pond"]', "way"),
        ('["natural"="water"]', "node"),
    ],
    "Roads": [
        ('["highway"~"primary|secondary|tertiary|unclassified"]', "way"),
    ],
    "Settlements": [
        ('["place"~"village|town|hamlet|suburb"]', "node"),
    ],
    "Agricultural Infrastructure": [
        ('["man_made"="water_well"]', "node"),
        ('["landuse"="farmland"]', "way"),
    ],
    "Markets": [
        ('["amenity"="marketplace"]', "node"),
        ('["shop"="farm"]', "node"),
    ],
}


def create_projected_geometry(points):

    if len(points) < 3:
        raise ValueError("At least 3 GPS points are required.")

    coordinates = [
        (float(point["Longitude"]), float(point["Latitude"]))
        for point in points
    ]

    polygon = Polygon(coordinates)

    if not polygon.is_valid or polygon.is_empty:
        raise ValueError("Invalid land boundary polygon.")

    if polygon.area == 0:
        raise ValueError("Land boundary has zero area.")

    centroid = polygon.centroid

    local_crs = CRS.from_proj4(
        f"+proj=aeqd +lat_0={centroid.y} "
        f"+lon_0={centroid.x} +datum=WGS84 +units=m +no_defs"
    )

    transformer = Transformer.from_crs(
        "EPSG:4326",
        local_crs,
        always_xy=True
    )

    from shapely.ops import transform

    projected_polygon = transform(
        transformer.transform,
        polygon
    )

    return projected_polygon, transformer


def build_overpass_query(latitude, longitude):

    selectors = []

    for category, entries in FEATURE_CATEGORIES.items():

        for tag_filter, element_type in entries:

            selectors.append(
                f'{element_type}(around:{SEARCH_RADIUS_METRES},'
                f'{latitude},{longitude}){tag_filter};'
            )

    return (
        "[out:json][timeout:60];\n("
        + "\n".join(selectors)
        + "\n);out center geom;"
    )


def fetch_osm_features(latitude, longitude):

    query = build_overpass_query(latitude, longitude)

    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        timeout=90,
        headers={
            "User-Agent": "SmartAgriculturalLandSurvey/1.0"
        }
    )

    response.raise_for_status()

    data = response.json()

    return data.get("elements", [])


def get_feature_category(tags):
    """Classify mapped features using their OpenStreetMap tags."""
    waterway = str(tags.get("waterway", "")).lower()
    man_made = str(tags.get("man_made", "")).lower()
    water = str(tags.get("water", "")).lower()
    natural = str(tags.get("natural", "")).lower()
    landuse = str(tags.get("landuse", "")).lower()

    if waterway in {"river", "stream"}:
        return "Rivers and Streams"
    if waterway in {"canal", "drain", "ditch"}:
        return "Canals and Drains"
    if waterway in {"dam", "weir"} or man_made in {"dam", "weir"}:
        return "Dams and Weirs"
    if water == "reservoir" or landuse == "reservoir" or man_made == "reservoir_covered":
        return "Reservoirs"
    if natural == "water" or water in {"lake", "pond"}:
        return "Lakes and Ponds"
    if tags.get("highway") in {"primary", "secondary", "tertiary", "unclassified"}:
        return "Roads"
    if tags.get("place") in {"village", "town", "hamlet", "suburb"}:
        return "Settlements"
    if man_made == "water_well":
        return "Agricultural Infrastructure"
    if landuse == "farmland":
        return "Agricultural Infrastructure"
    if tags.get("amenity") == "marketplace" or tags.get("shop") == "farm":
        return "Markets"
    return "Other"


def build_feature_geometry(element, transformer):

    from shapely.ops import transform

    geometry = element.get("geometry", [])

    if geometry:

        coordinates = [
            (float(point["lon"]), float(point["lat"]))
            for point in geometry
            if point.get("lon") is not None and point.get("lat") is not None
        ]

        if len(coordinates) == 1:
            feature = Point(coordinates[0])
        elif len(coordinates) >= 4 and coordinates[0] == coordinates[-1]:
            candidate = Polygon(coordinates)
            if candidate.is_empty or not candidate.is_valid:
                return None
            feature = candidate
        elif len(coordinates) >= 2:
            feature = LineString(coordinates)
        else:
            return None

        return transform(transformer.transform, feature)

    center = element.get("center")

    if center:
        feature = Point(
            float(center["lon"]),
            float(center["lat"])
        )

        return transform(transformer.transform, feature)

    if element["type"] == "node":
        feature = Point(
            float(element["lon"]),
            float(element["lat"])
        )

        return transform(transformer.transform, feature)

    return None


def analyze_geographic_features(points):

    polygon, transformer = create_projected_geometry(points)

    centroid = polygon.centroid

    inverse_transformer = Transformer.from_crs(
        transformer.target_crs,
        "EPSG:4326",
        always_xy=True
    )

    latitude, longitude = (
        inverse_transformer.transform(
            centroid.x,
            centroid.y
        )[1],
        inverse_transformer.transform(
            centroid.x,
            centroid.y
        )[0]
    )

    elements = fetch_osm_features(latitude, longitude)

    results = []

    seen = set()

    for element in elements:

        tags = element.get("tags", {})

        feature_id = (
            element["type"],
            element["id"]
        )

        if feature_id in seen:
            continue

        seen.add(feature_id)

        feature_geometry = build_feature_geometry(
            element,
            transformer
        )

        if feature_geometry is None:
            continue

        distance = polygon.distance(feature_geometry)

        if distance > SEARCH_RADIUS_METRES:
            continue

        results.append({
            "name": (
                tags.get("name")
                or tags.get("name:en")
                or "Unnamed mapped feature"
            ),
            "category": get_feature_category(tags),
            "distance_metres": round(distance, 2),
            "distance_km": round(distance / 1000, 3),
            "osm_type": element["type"],
            "osm_id": element["id"],
            "tags": tags
        })

    results.sort(
        key=lambda item: item["distance_metres"]
    )

    return {
        "search_radius_km": SEARCH_RADIUS_METRES / 1000,
        "search_center": {
            "latitude": round(latitude, 7),
            "longitude": round(longitude, 7),
        },
        "features_found": len(results),
        "features": results,
        "data_source": "OpenStreetMap Overpass API",
        "attribution": "© OpenStreetMap contributors",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }