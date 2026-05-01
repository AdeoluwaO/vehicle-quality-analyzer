from models.score import Score
from models.metrics import Metrics
from core.reasons import ReasonCode

def compute_score(metrics: Metrics) -> Score:
    score = 100
    reasons = []

    if metrics.blur < 100:
        score -= 20
        reasons.append(ReasonCode.BLUR_DETECTED)

    if metrics.coverage < 0.1:
        score -= 20
        reasons.append(ReasonCode.COVERAGE_TOO_SMALL)

    if metrics.border.bottom < 5:
        score -= 15
        reasons.append(ReasonCode.CAR_TOUCHES_BORDER)

    if metrics.centroid_offset > 0.3:
        score -= 10
        reasons.append(ReasonCode.CAR_NOT_CENTERED)

    if metrics.empty_space_ratio > 0.5:
        score -= 15
        reasons.append(ReasonCode.EXCESS_EMPTY_SPACE)

    return Score(max(score, 0), reasons)
