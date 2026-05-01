import json

class Result: 
    def __init__(self, image_name, quality_score, is_valid, reasons, geometry, coverage, border):
        self.image_name = image_name
        self.quality_score = quality_score
        self.is_valid = is_valid
        self.reasons = reasons
        self.geometry = geometry
        self.coverage = coverage
        self.border = border

    def to_dict(self):
        return {
            "image_name": self.image_name,
            "quality_score": self.quality_score,
            "is_valid": self.is_valid,
            "reasons": self.reasons,
            "geometry": self.geometry.to_dict() if self.geometry else None,
            "coverage": self.coverage,
            "border": self.border.to_dict() if self.border else None
        }

    def to_json(self):
        return json.dumps(self.to_dict())

    def to_spec_dict(self):
        """
        Return output in the exact spec format:
        Flattened structure with border_distances and mask_coverage at root level
        """
        geom = self.geometry.to_dict() if self.geometry else {}
        border = self.border.to_dict() if self.border else {}

        return {
            "image_name": self.image_name,
            "quality_score": self.quality_score,
            "is_valid": self.is_valid,
            "reasons": self.reasons,
            "bbox": geom.get("bbox", []),
            "centroid": geom.get("centroid", []),
            "mask_coverage": self.coverage,
            "border_distances": {
                "left": border.get("left", 0),
                "right": border.get("right", 0),
                "top": border.get("top", 0),
                "bottom": border.get("bottom", 0)
            },
            "ground_contact_y": geom.get("ground_contact_y", 0),
            "recommended_crop": geom.get("recommended_crop", [])
        }

    def to_spec_json(self):
        """Return JSON in spec-compliant format"""
        return json.dumps(self.to_spec_dict())