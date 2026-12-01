"""Décision à partir du score (ACCEPTED, MANUAL_REVIEW, REJECTED) et mesure de la latence."""

import time

from app.models import Decision

REASON_AI_SCORE = "AI_SCORE"


def decide_from_score(
    fraud_score: float,
    review_threshold: float,
    reject_threshold: float,
) -> Decision:
    """Décide du sort d'une transaction d'après son score de fraude."""
    if fraud_score >= reject_threshold:
        return Decision.REJECTED
    if fraud_score >= review_threshold:
        return Decision.MANUAL_REVIEW
    return Decision.ACCEPTED


def elapsed_ms(start: float) -> float:
    """Calcule le temps écoulé depuis "start", en millisecondes."""
    return round((time.perf_counter() - start) * 1000, 2)
