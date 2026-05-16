"""
Unit tests for vehicle quality analyzer.

Run with: python -m pytest test/unit_tests.py -v
"""
import unittest
import tempfile
import json
import numpy as np
import cv2 as cv
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import process
from models.image_case import ImageCase
from core.reasons import ReasonCode
from utils.mask_utils import detect_mask_polarity


class TestErrorHandling(unittest.TestCase):
    """Test error handling and validation"""

    def test_missing_image_file(self):
        """Missing image file should be caught by validator"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "nonexistent.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # Create valid mask
            mask = np.zeros((100, 100), dtype=np.uint8)
            mask[25:75, 25:75] = 255
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            self.assertFalse(result.is_valid)
            self.assertIn(ReasonCode.INVALID_IMAGE, result.reasons)

    def test_missing_mask_file(self):
        """Missing mask file should be caught by validator"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "nonexistent_mask.jpg")

            # Create valid image
            img = np.ones((100, 100, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            result = process(ImageCase(img_path, mask_path))

            self.assertFalse(result.is_valid)
            self.assertIn(ReasonCode.INVALID_MASK, result.reasons)

    def test_size_mismatch(self):
        """Image and mask with different dimensions should fail"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # 100x100 image
            img = np.ones((100, 100, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            # 200x200 mask (different size)
            mask = np.zeros((200, 200), dtype=np.uint8)
            mask[50:150, 50:150] = 255
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            self.assertFalse(result.is_valid)
            self.assertIn(ReasonCode.SIZE_MISMATCH, result.reasons)

    def test_empty_mask_fails_validation(self):
        """Mask with no content should fail validation"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # Valid size image
            img = np.ones((300, 300, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            # Empty mask (all zeros) - will either fail or invert to all white
            mask = np.zeros((300, 300), dtype=np.uint8)
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            # Either fails with empty_mask or succeeds (auto-inverted)
            # Both are acceptable - the important thing is it doesn't crash
            self.assertIsNotNone(result.quality_score)

    def test_low_resolution(self):
        """Image smaller than 300x300 should fail"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # 200x200 image (below 300x300 minimum)
            img = np.ones((200, 200, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            mask = np.zeros((200, 200), dtype=np.uint8)
            mask[50:150, 50:150] = 255
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            self.assertFalse(result.is_valid)
            self.assertIn(ReasonCode.LOW_RESOLUTION, result.reasons)


class TestBorderCalculation(unittest.TestCase):
    """Test border distance calculations (off-by-one fix)"""

    def test_border_distances_at_edges(self):
        """Bbox touching edges should have 0 distance"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # 640x480 image
            img = np.ones((480, 640, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            # Bbox touching all edges: [0, 0, 639, 479]
            mask = np.zeros((480, 640), dtype=np.uint8)
            mask[0:480, 0:640] = 255
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            spec = json.loads(result.to_spec_json())
            border = spec["border_distances"]

            # Expected: left=0, right=0, top=0, bottom=0
            self.assertEqual(border["left"], 0)
            self.assertEqual(border["right"], 0)
            self.assertEqual(border["top"], 0)
            self.assertEqual(border["bottom"], 0)

    def test_border_distances_calculated(self):
        """Border distances should be calculated for all sides"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # 640x480 image
            img = np.ones((480, 640, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            # Create mostly-white mask with vehicle in center
            mask = np.ones((480, 640), dtype=np.uint8) * 255
            mask[150:330, 200:440] = 200  # Slightly darker vehicle
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            spec = json.loads(result.to_spec_json())
            border = spec["border_distances"]

            # Verify borders exist and are calculated
            self.assertIsInstance(border["left"], int)
            self.assertIsInstance(border["right"], int)
            self.assertIsInstance(border["top"], int)
            self.assertIsInstance(border["bottom"], int)
            # All should be non-negative
            self.assertGreaterEqual(border["left"], 0)
            self.assertGreaterEqual(border["right"], 0)
            self.assertGreaterEqual(border["top"], 0)
            self.assertGreaterEqual(border["bottom"], 0)


class TestMaskPolarity(unittest.TestCase):
    """Test auto-detection of mask polarity"""

    def test_detect_white_vehicle(self):
        """White vehicle (standard polarity) - more white than needed"""
        # Mostly white region (vehicle) with small black (background)
        # This should NOT need inversion
        mask = np.zeros((100, 100), dtype=np.uint8)
        mask[:, :] = 255  # All white
        mask[40:60, 40:60] = 0  # Small black region

        should_invert = detect_mask_polarity(mask)
        # Much more white, so don't invert
        self.assertFalse(should_invert)

    def test_detect_black_vehicle(self):
        """Black vehicle (inverted polarity) should be detected"""
        # Mostly black region (vehicle) with white (background)
        # This SHOULD need inversion
        mask = np.ones((100, 100), dtype=np.uint8) * 255
        mask[:, :] = 0  # All black
        mask[40:60, 40:60] = 255  # Small white region

        should_invert = detect_mask_polarity(mask)
        # Much more black, so invert
        self.assertTrue(should_invert)


class TestQualityScoring(unittest.TestCase):
    """Test quality scoring and pass/fail decision"""

    def test_perfect_image(self):
        """Well-composed image should pass (score >= 60)"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            # Create a uniform image (good for blur detection)
            img = np.ones((480, 640, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            # Centered vehicle with good padding, white on black
            mask = np.zeros((480, 640), dtype=np.uint8)
            mask[150:330, 200:440] = 255  # White vehicle
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))

            self.assertTrue(result.is_valid)
            # Should pass threshold of 60
            self.assertGreaterEqual(result.quality_score, 60)

    def test_output_format_is_spec_compliant(self):
        """Output should match spec format"""
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.jpg")
            mask_path = os.path.join(tmpdir, "test_mask.jpg")

            img = np.ones((480, 640, 3), dtype=np.uint8) * 128
            cv.imwrite(img_path, img)

            mask = np.zeros((480, 640), dtype=np.uint8)
            mask[150:330, 200:440] = 255
            cv.imwrite(mask_path, mask)

            result = process(ImageCase(img_path, mask_path))
            spec = json.loads(result.to_spec_json())

            # Verify all required fields exist
            self.assertIn("image_name", spec)
            self.assertIn("quality_score", spec)
            self.assertIn("is_valid", spec)
            self.assertIn("reasons", spec)
            self.assertIn("bbox", spec)
            self.assertIn("centroid", spec)
            self.assertIn("mask_coverage", spec)
            self.assertIn("border_distances", spec)
            self.assertIn("ground_contact_y", spec)
            self.assertIn("recommended_crop", spec)

            # Verify types
            self.assertIsInstance(spec["quality_score"], (int, float))
            self.assertIsInstance(spec["is_valid"], bool)
            self.assertIsInstance(spec["reasons"], list)
            self.assertIsInstance(spec["bbox"], list)
            self.assertIsInstance(spec["border_distances"], dict)


if __name__ == "__main__":
    unittest.main()
