from models.border import Border
from models.mask_metrics import MaskMetrics

def compute_mask_metrics(mask, bbox, image_shape) -> MaskMetrics:
    h, w = image_shape[:2]

    mask_area = mask.sum()
    total_area = h * w

    coverage_area = mask_area / total_area

    x_min, y_min, x_max, y_max = bbox

    return MaskMetrics(coverage=coverage_area, border=Border(
        left=int(x_min),
        right=int((w - 1) - x_max),  # Account for 0-indexing
        top=int(y_min),
        bottom=int((h - 1) - y_max)  # Account for 0-indexing
    ))


def detect_mask_polarity(mask) -> bool:
    """
    Auto-detect whether mask needs inversion.

    Args:
        mask: Raw mask from cv.imread (before thresholding)

    Returns:
        True if mask should be inverted (black = vehicle)
        False if mask is correct (white = vehicle)
    """
    white_pixels = (mask > 127).sum()
    black_pixels = (mask <= 127).sum()

    # If significantly more black pixels, assume we need inversion
    # (vehicle is black, background is white)
    if black_pixels > white_pixels * 1.5:
        return True
    return False


def compute_empty_space_ratio(mask, bbox) -> float:
    """
    Calculate the ratio of empty space within the bounding box.

    A lower ratio means the vehicle fills the bounding box better (good).
    A higher ratio means lots of empty space within the bbox (bad).

    Args:
        mask: Binary mask where 1 = vehicle, 0 = empty
        bbox: [x_min, y_min, x_max, y_max]

    Returns:
        float: Ratio from 0 to 1 (0 = no empty space, 1 = all empty)
    """
    x_min, y_min, x_max, y_max = bbox

    # Extract the bounding box region from the mask
    bbox_region = mask[y_min:y_max + 1, x_min:x_max + 1]

    if bbox_region.size == 0:
        return 1.0  # All empty

    # Calculate what percentage of the bbox is filled with vehicle
    filled_pixels = bbox_region.sum()
    total_pixels = bbox_region.size

    # Return empty ratio (inverse of fill ratio)
    empty_ratio = 1.0 - (filled_pixels / total_pixels)

    return empty_ratio