from models.geometry import Geometry
import numpy as np

def extract_geometry(mask: np.ndarray, image_shape: tuple = None) -> Geometry:
    ys, xs = np.where(mask > 0)

    if len(xs) == 0:
        return Geometry(bbox=[0, 0, 0, 0], centroid=[0, 0], ground_contact_y=0, recommended_crop=[0, 0, 0, 0])

    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()

    centroid_x = xs.mean()
    centroid_y = ys.mean()

    recommended_crop = compute_crop_region(
        bbox=[x_min, y_min, x_max, y_max],
        image_shape=image_shape if image_shape else mask.shape
    )

    return Geometry(
        bbox=[int(x_min), int(y_min), int(x_max), int(y_max)],
        centroid=[float(centroid_x), float(centroid_y)],
        ground_contact_y=int(y_max),
        recommended_crop=recommended_crop
    )


def compute_crop_region(bbox: list, image_shape: tuple, padding_ratio: float = 0.2) -> list:
    """
    Calculate a recommended crop region around the vehicle.

    The crop region expands the bounding box by a padding percentage,
    ensuring it stays within image bounds.

    Args:
        bbox: [x_min, y_min, x_max, y_max] - vehicle bounding box
        image_shape: (height, width, channels) - image dimensions
        padding_ratio: padding as a ratio of bbox size (0.2 = 20% padding)

    Returns:
        list: [crop_x_min, crop_y_min, crop_x_max, crop_y_max]
    """
    x_min, y_min, x_max, y_max = bbox
    h, w = image_shape[:2]

    # Calculate bounding box dimensions
    bbox_width = x_max - x_min
    bbox_height = y_max - y_min

    # Calculate padding (20% of bbox size)
    x_padding = int(bbox_width * padding_ratio)
    y_padding = int(bbox_height * padding_ratio)

    # Apply padding and clamp to image bounds
    crop_x_min = max(0, x_min - x_padding)
    crop_y_min = max(0, y_min - y_padding)
    crop_x_max = min(w - 1, x_max + x_padding)
    crop_y_max = min(h - 1, y_max + y_padding)

    return [int(crop_x_min), int(crop_y_min), int(crop_x_max), int(crop_y_max)]

    


