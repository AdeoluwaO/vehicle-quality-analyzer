import json

class Geometry:
    def __init__(self, bbox, centroid, ground_contact_y, recommended_crop=None):
        self.bbox = bbox
        self.centroid = centroid
        self.ground_contact_y = ground_contact_y
        self.recommended_crop = recommended_crop or []

    def to_dict(self):
        return {
            "bbox": self.bbox,
            "centroid": self.centroid,
            "ground_contact_y": self.ground_contact_y,
            "recommended_crop": self.recommended_crop
        }

    def to_json(self):
        return json.dumps(self.to_dict())