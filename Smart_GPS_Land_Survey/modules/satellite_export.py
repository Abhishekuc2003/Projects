import math
import requests

from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


TILE_URL = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "World_Imagery/MapServer/tile/{z}/{y}/{x}"
)

ZOOM = 19
TILE_SIZE = 256

IMAGE_WIDTH = 1400
IMAGE_HEIGHT = 1000

ATTRIBUTION = "Satellite imagery © Esri and its imagery providers"


def lonlat_to_pixel(lon, lat, zoom):

    lat = max(min(lat, 85.05112878), -85.05112878)

    scale = TILE_SIZE * (2 ** zoom)

    x = (lon + 180) / 360 * scale

    lat_rad = math.radians(lat)

    y = (
        1 - math.asinh(math.tan(lat_rad)) / math.pi
    ) / 2 * scale

    return x, y


def load_font(size):

    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def download_tile(x, y, zoom):

    url = TILE_URL.format(
        z=zoom,
        x=x,
        y=y
    )

    response = requests.get(
        url,
        timeout=30,
        headers={
            "User-Agent": "SmartAgriculturalLandSurvey/1.0"
        }
    )

    response.raise_for_status()

    return Image.open(
        BytesIO(response.content)
    ).convert("RGB")


def generate_satellite_png(
    points,
    survey_id,
    output_directory="maps"
):

    if not 3 <= len(points) <= 10:
        raise ValueError(
            "Survey must contain 3 to 10 GPS points."
        )

    coordinates = []

    for index, point in enumerate(points, start=1):

        if int(point["Point"]) != index:
            raise ValueError(
                "GPS points must be in boundary order."
            )

        lat = float(point["Latitude"])
        lon = float(point["Longitude"])

        if not math.isfinite(lat) or not math.isfinite(lon):
            raise ValueError("Invalid GPS coordinates.")

        if not -90 <= lat <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= lon <= 180:
            raise ValueError("Invalid longitude.")

        coordinates.append((lon, lat))

    # Convert GPS coordinates into global map pixels.
    pixel_points = [
        lonlat_to_pixel(lon, lat, ZOOM)
        for lon, lat in coordinates
    ]

    # Determine image bounds with padding.
    min_x = min(p[0] for p in pixel_points)
    max_x = max(p[0] for p in pixel_points)

    min_y = min(p[1] for p in pixel_points)
    max_y = max(p[1] for p in pixel_points)

    span_x = max(max_x - min_x, 200)
    span_y = max(max_y - min_y, 200)

    padding_x = max(IMAGE_WIDTH * 0.15, span_x * 0.25)
    padding_y = max(IMAGE_HEIGHT * 0.15, span_y * 0.25)

    left = min_x - padding_x
    right = max_x + padding_x

    top = min_y - padding_y
    bottom = max_y + padding_y

    # Ensure image dimensions are proportional.
    center_x = (left + right) / 2
    center_y = (top + bottom) / 2

    required_width = right - left
    required_height = bottom - top

    target_ratio = IMAGE_WIDTH / IMAGE_HEIGHT

    if required_width / required_height < target_ratio:
        required_width = required_height * target_ratio
    else:
        required_height = required_width / target_ratio

    left = center_x - required_width / 2
    right = center_x + required_width / 2

    top = center_y - required_height / 2
    bottom = center_y + required_height / 2

    # Determine required satellite tiles.
    first_tile_x = int(left // TILE_SIZE)
    last_tile_x = int(right // TILE_SIZE)

    first_tile_y = int(top // TILE_SIZE)
    last_tile_y = int(bottom // TILE_SIZE)

    mosaic = Image.new(
        "RGB",
        (
            (last_tile_x - first_tile_x + 1) * TILE_SIZE,
            (last_tile_y - first_tile_y + 1) * TILE_SIZE
        ),
        "white"
    )

    for tile_x in range(first_tile_x, last_tile_x + 1):

        for tile_y in range(first_tile_y, last_tile_y + 1):

            tile = download_tile(
                tile_x,
                tile_y,
                ZOOM
            )

            position = (
                (tile_x - first_tile_x) * TILE_SIZE,
                (tile_y - first_tile_y) * TILE_SIZE
            )

            mosaic.paste(tile, position)

    # Crop the required image area.
    crop_left = round(left - first_tile_x * TILE_SIZE)
    crop_top = round(top - first_tile_y * TILE_SIZE)

    crop_right = round(right - first_tile_x * TILE_SIZE)
    crop_bottom = round(bottom - first_tile_y * TILE_SIZE)

    satellite = mosaic.crop(
        (
            crop_left,
            crop_top,
            crop_right,
            crop_bottom
        )
    ).resize(
        (IMAGE_WIDTH, IMAGE_HEIGHT),
        Image.Resampling.LANCZOS
    )

    draw = ImageDraw.Draw(satellite)

    # Convert global pixels into final image pixels.
    def image_position(global_x, global_y):

        x = (
            (global_x - left)
            / (right - left)
            * IMAGE_WIDTH
        )

        y = (
            (global_y - top)
            / (bottom - top)
            * IMAGE_HEIGHT
        )

        return int(x), int(y)

    boundary_pixels = [
        image_position(x, y)
        for x, y in pixel_points
    ]

    # Draw boundary.
    draw.line(
        boundary_pixels + [boundary_pixels[0]],
        fill="#00FF66",
        width=6,
        joint="curve"
    )

    # Draw numbered GPS markers.
    font = load_font(25)

    for index, position in enumerate(
        boundary_pixels,
        start=1
    ):

        x, y = position

        radius = 19

        draw.ellipse(
            (
                x - radius,
                y - radius,
                x + radius,
                y + radius
            ),
            fill="#1976D2",
            outline="white",
            width=4
        )

        label = str(index)

        box = draw.textbbox(
            (0, 0),
            label,
            font=font
        )

        text_width = box[2] - box[0]
        text_height = box[3] - box[1]

        draw.text(
            (
                x - text_width / 2,
                y - text_height / 2 - box[1]
            ),
            label,
            fill="white",
            font=font
        )

    # Add title.
    title_font = load_font(30)

    draw.rounded_rectangle(
        (20, 20, 500, 75),
        radius=8,
        fill="white"
    )

    draw.text(
        (35, 30),
        "AGRICULTURAL LAND BOUNDARY",
        fill="#176B45",
        font=title_font
    )

    # Add attribution.
    attribution_font = load_font(14)

    draw.rectangle(
        (
            10,
            IMAGE_HEIGHT - 35,
            IMAGE_WIDTH - 10,
            IMAGE_HEIGHT - 8
        ),
        fill="white"
    )

    draw.text(
        (20, IMAGE_HEIGHT - 32),
        ATTRIBUTION,
        fill="black",
        font=attribution_font
    )

    # Save image.
    output_path = Path(output_directory)
    output_path.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = (
        output_path /
        f"{survey_id}_satellite.png"
    )

    satellite.save(
        file_path,
        format="PNG",
        optimize=True
    )

    return str(file_path.resolve())