# Quick Start Guide

Analyze car images and get spec-compliant JSON results instantly.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Process a Single Image (JSON Output)
Run this command to analyze one image and its mask. It will print the exact JSON result required by the spec.

```bash
python main.py data/raw/dkr1.jpg data/mask/dkr1_maska.jpg
```

### 3. Run Batch Processing (All Images)
To process all images in the `data/raw` folder and see a summary:

To get batch results as JSON (first 5 images):
```bash
python test/test_runner.py --json --limit 5
```

```bash
python test/test_runner.py
```

### 4. Project Structure
- `main.py`: Entry point for single-image processing.
- `core/`: Core analysis logic (blur, geometry, scoring).
- `models/`: Data models for structured results.
- `utils/`: Helper functions for image and mask loading.
- `data/`: Raw images and masks.
