from models.border import Border
import json

class Metrics:
    def __init__(self, blur: float, coverage: float, border: Border, centroid_offset: float, empty_space_ratio: float = 0.0):
        self.blur = blur
        self.coverage = coverage
        self.border = border
        self.centroid_offset = centroid_offset
        self.empty_space_ratio = empty_space_ratio

    def to_dict(self):
        return {
            "blur": self.blur,
            "coverage": self.coverage,
            "border": self.border.to_dict(),
            "centroid_offset": self.centroid_offset,
            "empty_space_ratio": self.empty_space_ratio
        }

    def to_json(self):
        return json.dumps(self.to_dict())