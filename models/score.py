import json

class Score:
    def __init__(self, value: float, reasons: list[str]):
        self.value = value
        self.reasons = reasons
    
    def to_dict(self):
        return {
            "value": self.value,
            "reasons": self.reasons
        }
    
    def to_json(self):
        return json.dumps(self.to_dict())