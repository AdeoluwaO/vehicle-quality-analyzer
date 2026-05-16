# Vehicle Quality Analyzer

A Python application that analyzes vehicle images to assess quality metrics including blur detection, mask coverage, border proximity, and centroid positioning.

## Features

- **Image Validation**: Validates image and mask dimensions and completeness
- **Geometry Extraction**: Extracts bounding box, centroid, and ground contact information from masks
- **Blur Detection**: Computes Laplacian variance to detect image blur
- **Quality Scoring**: Generates a 0-100 quality score based on multiple metrics
- **Mask Metrics**: Analyzes coverage area and border distances

## Project Structure

```
vehicle-quality-analyzer/
├── main.py                 # Main processing pipeline
├── core/                   # Core analysis modules
│   ├── validator.py       # Input validation
│   ├── geometry.py        # Geometry extraction
│   ├── quality.py         # Blur scoring
│   ├── scoring.py         # Quality score calculation
│   └── decision.py        # Pass/fail decision
├── utils/                  # Utility functions
│   ├── image_loader.py    # Image and mask loading
│   └── mask_utils.py      # Mask processing
├── models/                 # Data models
│   ├── result.py          # Processing result
│   ├── metrics.py         # Quality metrics
│   ├── geometry.py        # Geometry data
│   ├── border.py          # Border distances
│   └── score.py           # Score data
├── test/                   # Testing
│   └── test_runner.py     # Batch test runner
└── data/                   # Data directories
    ├── raw/               # Input images
    └── mask/              # Corresponding masks
```

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd vehicle-quality-analyzer
```

2. **Install dependencies**
```bash
pip install opencv-python numpy
```

## Usage

### 1. Process Single Image (CLI)
Analyze a car image and output spec-compliant JSON:
```bash
python main.py data/raw/dkr1.jpg data/mask/dkr1_maska.jpg
```

### 2. Batch Processing
Process all images in the `data/` folder and see a summary:
```bash
python test/test_runner.py
```

Get batch results as JSON:
```bash
python test/test_runner.py --json --limit 10
```

## Quality Metrics & Scoring

The system starts with **100 points** and applies deductions for each issue found. An image is considered **valid** if its score is **≥ 60**.

| Metric | Penalty | Threshold | Reason Code |
| :--- | :--- | :--- | :--- |
| **Blur** | -20 pts | Variance < 100 | `blur_detected` |
| **Coverage** | -20 pts | Area < 10% | `coverage_too_small` |
| **Empty Space** | -15 pts | Ratio > 0.5 | `excess_empty_space` |
| **Border Contact** | -15 pts | Bottom < 5px | `car_touches_border` |
| **Centering** | -10 pts | Offset > 30% | `car_not_centered` |

### Critical Failures (Immediate Reject)
- `invalid_image`: File could not be read.
- `low_resolution`: Image is smaller than 300x300px.
- `size_mismatch`: Mask and image dimensions don't match.
- `empty_mask`: No vehicle detected in mask.

## Output Format (Spec-Compliant)
```json
{
  "image_name": "data/raw/dkr1.jpg",
  "quality_score": 85,
  "is_valid": true,
  "reasons": ["car_touches_border"],
  "bbox": [0, 0, 1279, 959],
  "centroid": [656.86, 453.79],
  "mask_coverage": 0.585,
  "border_distances": {
    "left": 0, "right": 1, "top": 0, "bottom": 1
  },
  "ground_contact_y": 959,
  "recommended_crop": [0, 0, 1279, 959]
}
```

## Implementation Approach

### Design Decisions

**Error Handling:** Errors are caught gracefully at validation layer (not at I/O), enabling consistent reason codes across the pipeline.

**Mask Polarity:** Auto-detected by comparing pixel distributions (white vs. black regions). Inverted if black pixels significantly outnumber white.

**Scoring Model:** Point-deduction (start at 100, subtract for issues) chosen over alternatives for clarity and composability.

**Border Calculation:** Accounts for 0-indexed pixel coordinates: `(width-1) - x_max` for right edge distance.

**Crop Region:** Expands bounding box by 20% padding on all sides, clamped to image bounds. Provides context for downstream AI.

### Architecture

```
core/          → Business logic (validation, geometry, quality, scoring)
utils/         → Reusable tools (file I/O, mask operations)
models/        → Data structures (Result, Metrics, Geometry, etc.)
test/          → Unit tests covering validation, calculations, and output
```

### Testing

11 unit tests verify:
- Missing/corrupted files handled gracefully
- Dimension mismatches detected
- Border distance calculations (pixel-accurate)
- Mask polarity auto-detection
- Output format spec-compliance

Run tests: `python test/unit_tests.py -v`

### Edge Cases Handled

- Grayscale images (converted before blur detection)
- Different mask polarities (auto-detected and inverted)
- Images at boundaries (crop region clamped)
- Corrupted files (validation catches, returns reason codes)