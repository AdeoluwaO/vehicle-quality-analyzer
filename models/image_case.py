
import json
import numpy as np

class ImageCase: 
    def __init__(self, image: np.ndarray, mask: np.ndarray):
        self.image = image
        self.mask = mask
    
    def to_dict(self):
        return {
            "image": self.image,
            "mask": self.mask
        }
    
    def to_json(self):
        return json.dumps(self.to_dict())
    