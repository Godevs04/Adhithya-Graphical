"""Server-side validation of click points submitted by the browser."""

import math

from django.conf import settings


class PointValidationError(ValueError):
    """The submitted points are malformed. The message is safe to show users."""


def required_point_count():
    return settings.GRAPHICAL_PASSWORD["CLICK_POINTS"]


def parse_points(raw_points):
    """
    Convert the JSON list sent by the browser into a list of (x, y) floats.

    Rules (never trust the browser):
      * exactly CLICK_POINTS points – partial sequences are rejected;
      * every value is a finite number between 0 and 1 (normalised);
      * each point is {"x": .., "y": ..} or [x, y].
    """
    expected = required_point_count()
    if not isinstance(raw_points, list):
        raise PointValidationError("Click points are missing.")
    if len(raw_points) != expected:
        raise PointValidationError(f"Exactly {expected} click points are required.")

    points = []
    for item in raw_points:
        try:
            if isinstance(item, dict):
                x, y = float(item["x"]), float(item["y"])
            else:
                x, y = float(item[0]), float(item[1])
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise PointValidationError("Click points are not in the expected format.") from error
        if not (math.isfinite(x) and math.isfinite(y)):
            raise PointValidationError("Click points are not valid numbers.")
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            raise PointValidationError("Click points must lie inside the image.")
        points.append((x, y))
    return points


def points_too_close(points, image_width, image_height):
    """
    Return True if any two points of the same sequence are closer than the
    tolerance radius. Such a sequence would be ambiguous and easy to guess,
    so enrollment rejects it.
    """
    from .services import normalized_distance, tolerance_fraction

    limit = tolerance_fraction()
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            if normalized_distance(points[i], points[j], image_width, image_height) < limit:
                return True
    return False
