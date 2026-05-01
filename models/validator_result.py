
import json

class ValidatorResult:
    def __init__(self, is_valid, reasons):
        self.is_valid = is_valid
        self.reasons = reasons
    
    def to_dict(self):
        return {
            "is_valid": self.is_valid,
            "reasons": self.reasons
        }
    
    def to_json(self):
        return json.dumps(self.to_dict())
    