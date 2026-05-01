# Machine-readable reason codes for quality assessment
class ReasonCode:
    """Quality assessment reason codes"""
    BLUR_DETECTED = "blur_detected"
    COVERAGE_TOO_SMALL = "coverage_too_small"
    CAR_TOUCHES_BORDER = "car_touches_border"
    CAR_NOT_CENTERED = "car_not_centered"
    INVALID_IMAGE = "invalid_image"
    INVALID_MASK = "invalid_mask"
    EMPTY_MASK = "empty_mask"
    SIZE_MISMATCH = "size_mismatch"
    LOW_RESOLUTION = "low_resolution"
    EXCESS_EMPTY_SPACE = "excess_empty_space"


# Human-readable descriptions for reason codes
REASON_DESCRIPTIONS = {
    ReasonCode.BLUR_DETECTED: "Image is blurry (low sharpness)",
    ReasonCode.COVERAGE_TOO_SMALL: "Mask coverage is too small relative to image",
    ReasonCode.CAR_TOUCHES_BORDER: "Vehicle touches image border",
    ReasonCode.CAR_NOT_CENTERED: "Vehicle is not properly centered",
    ReasonCode.INVALID_IMAGE: "Image file is corrupted or unreadable",
    ReasonCode.INVALID_MASK: "Mask file is corrupted or unreadable",
    ReasonCode.EMPTY_MASK: "Mask contains no vehicle data",
    ReasonCode.SIZE_MISMATCH: "Image and mask dimensions do not match",
    ReasonCode.LOW_RESOLUTION: "Image resolution is too low",
    ReasonCode.EXCESS_EMPTY_SPACE: "Too much empty space around vehicle",
}
