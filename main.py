from utils.image_loader import load_mask
from models.metrics import Metrics
from core.validator import validate_input
from utils.image_loader import load_image
from core.geometry import extract_geometry
from core.quality import compute_blur_score
from core.scoring import compute_score
from core.decision import decide
from utils.mask_utils import compute_mask_metrics, compute_empty_space_ratio, detect_mask_polarity
from models.image_case import ImageCase
from models.result import Result

def process(item: ImageCase) -> Result:
    image = load_image(item.image)
    raw_mask = load_mask(item.mask, invert=False)  # Load without inversion first

    # Auto-detect mask polarity
    if raw_mask is not None:
        should_invert = detect_mask_polarity(raw_mask)
        if should_invert:
            import cv2 as cv
            mask = cv.bitwise_not(raw_mask)
        else:
            mask = raw_mask
    else:
        mask = None

    validator_result = validate_input(image, mask)
    if not validator_result.is_valid:
        return Result(
            image_name=item.image,
            quality_score=0,
            is_valid=False,
            reasons=validator_result.reasons,
            geometry=None,
            coverage=0,
            border=0
        )

    geometry = extract_geometry(mask, image_shape=image.shape)
    
    mask_metrics = compute_mask_metrics(
        mask, geometry.bbox, image.shape
    )
    
    blur = compute_blur_score(image)

    empty_space = compute_empty_space_ratio(mask, geometry.bbox)
    centroid_offset = abs(geometry.centroid[0] / image.shape[1] - 0.5)

    metrics = Metrics(
        blur=blur,
        coverage=mask_metrics.coverage,
        border=mask_metrics.border,
        centroid_offset=centroid_offset,
        empty_space_ratio=empty_space
    )  

    score = compute_score(metrics)
    is_valid = decide(score.value)

    return Result(
        image_name=item.image,
        quality_score=score.value,
        is_valid=is_valid,
        reasons=score.reasons,
        geometry=geometry,
        coverage=mask_metrics.coverage,
        border=mask_metrics.border
    )


if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 3:
        print("Usage: python main.py <image_path> <mask_path>")
        print("\nExample:")
        print("  python main.py data/raw/car.jpg data/mask/car_maska.jpg")
        sys.exit(1)

    image_path = sys.argv[1]
    mask_path = sys.argv[2]

    try:
        result = process(ImageCase(image=image_path, mask=mask_path))
        output = json.loads(result.to_spec_json())
        print(json.dumps(output, indent=2))
    except Exception as e:
        print(json.dumps({
            "error": str(e),
            "image_path": image_path,
            "mask_path": mask_path
        }, indent=2))
        sys.exit(1)