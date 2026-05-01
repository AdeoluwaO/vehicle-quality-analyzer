import os
import sys

# parent directory to path for imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from main import process
from models.image_case import ImageCase

# absolute paths based on project root
IMAGE_DIR = os.path.join(project_root, "data", "raw")
MASK_DIR = os.path.join(project_root, "data", "mask")

def run_tests():
    results = []
    errors = []

    for file_name in os.listdir(IMAGE_DIR):
        image_path = os.path.join(IMAGE_DIR, file_name)

        # Try to find corresponding mask file (with _maska suffix)
        name_without_ext = os.path.splitext(file_name)[0]
        mask_name = f"{name_without_ext}_maska.jpg"
        mask_path = os.path.join(MASK_DIR, mask_name)

        if not os.path.exists(mask_path):
            continue

        try:
            result = process(item=ImageCase(image=image_path, mask=mask_path))
            results.append(result)
        except ValueError as e:
            errors.append(f"{file_name}: {str(e)}")
            continue

    if errors:
        print(f"\n⚠️  Failed to process {len(errors)} files (corrupted or invalid images)")

    return results


if __name__ == "__main__":
    import json
    import argparse

    parser = argparse.ArgumentParser(description="Run vehicle quality analysis on test dataset")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--limit", type=int, default=5, help="Limit number of results shown (default: 5)")
    args = parser.parse_args()

    results = run_tests()

    if args.json:
        # Output as JSON array (spec-compliant format)
        json_results = [json.loads(r.to_spec_json()) for r in results[:args.limit]]
        print(json.dumps({
            "total_processed": len(results),
            "results": json_results
        }, indent=2))
    else:
        # Output as human-readable table
        print(f"\n{'='*60}")
        print(f"Results: {len(results)} images processed successfully")
        print(f"{'='*60}\n")

        for i, result in enumerate(results[:args.limit], 1):
            print(f"Image {i}: {result.image_name}")
            print(f"  Quality Score: {result.quality_score}")
            print(f"  Valid: {result.is_valid}")
            print(f"  Coverage: {result.coverage:.2%}")
            if result.reasons:
                print(f"  Issues: {', '.join(result.reasons)}")
            print()