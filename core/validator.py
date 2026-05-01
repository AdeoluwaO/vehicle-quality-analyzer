from models.validator_result import ValidatorResult
from core.reasons import ReasonCode
import numpy as np

MIN_IMAGE_WIDTH = 300
MIN_IMAGE_HEIGHT = 300

def validate_input(image: np.ndarray, mask: np.ndarray) -> ValidatorResult:
    reasons = []

    if image is None:
        reasons.append(ReasonCode.INVALID_IMAGE)

    if mask is None:
        reasons.append(ReasonCode.INVALID_MASK)

    if image is not None and mask is not None:
        if image.shape[:2] != mask.shape[:2]:
            reasons.append(ReasonCode.SIZE_MISMATCH)

        if mask.sum() == 0:
            reasons.append(ReasonCode.EMPTY_MASK)

        # Check resolution
        h, w = image.shape[:2]
        if w < MIN_IMAGE_WIDTH or h < MIN_IMAGE_HEIGHT:
            reasons.append(ReasonCode.LOW_RESOLUTION)

    return ValidatorResult(is_valid=(len(reasons) == 0), reasons=reasons)
