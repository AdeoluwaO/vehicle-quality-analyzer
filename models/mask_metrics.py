from models.border import Border
import json

class MaskMetrics:
    def __init__(self, coverage: float, border: Border):
        self.coverage = coverage
        self.border = border
    
    def to_dict(self):
        return {
            "coverage": self.coverage,
            "border": self.border.to_dict()
        }
    
    def to_json(self):
        return json.dumps(self.to_dict())
    