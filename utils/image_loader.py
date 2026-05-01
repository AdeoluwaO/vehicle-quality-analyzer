import cv2 as cv 
from typing import Optional
import numpy as np

def load_image(path: str) -> Optional[np.ndarray]: 
    image = cv.imread(path)

    if image is None: 
        raise ValueError(f"Image not found at {path}")
    return image


# def load_mask(mask_path: str, isInverted: bool): 
#     mask = cv.imread(mask_path, cv.IMREAD_GRAYSCALE)

#     if mask is None:
#         raise ValueError(f"Mask not found at {mask_path}")
    
#     if isInverted: 
#         ref, binary_mask = cv.threshold(mask, 127, 255, cv.THRESH_BINARY_INV)
#         return binary_mask
    
#     ref, binary_mask = cv.threshold(mask, 127, 255, cv.THRESH_BINARY)
#     return binary_mask
    
def load_mask(mask_path: str, invert: bool = False):
    mask = cv.imread(mask_path, cv.IMREAD_GRAYSCALE)

    if mask is None:
        raise ValueError(f"Mask not found at {mask_path}")

    # Auto threshold (more robust)
    _, binary_mask = cv.threshold(
        mask, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU
    )

    if invert:
        binary_mask = cv.bitwise_not(binary_mask)

    # Normalize to 0/1
    binary_mask = (binary_mask > 0).astype(np.uint8)

    return binary_mask