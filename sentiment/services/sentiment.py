
"""Sentiment analysis using the Hugging Face model."""

from __future__ import annotations

import logging
from typing import Any

import torch
import torch.nn.functional as F

logger = logging.getLogger(__name__)

SENTIMENT_LABELS = ("negative", "neutral", "positive")


def confidence_level(percentage: float) -> str:
    if percentage >= 70:
        return "High"
    if percentage >= 40:
        return "Medium"
    return "Low"


def analyze_text(tokenizer, model, text: str) -> dict[str, Any]:
    """
    Run sentiment analysis and return prediction with probability scores.

    The five-star probabilities are divided into three equally weighted
    sentiment categories.
    """

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    tokens = tokenizer.encode(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )

    with torch.no_grad():
        outputs = model(tokens)
        star_probs = F.softmax(
            outputs.logits,
            dim=-1
        ).squeeze().tolist()

    if not isinstance(star_probs, list):
        star_probs = [star_probs]

    # Equal-weight distribution across three sentiment categories.
    negative_score = round(
        (star_probs[0] + (2 / 3) * star_probs[1]) * 100, 1
    )

    neutral_score = round(
        ((1 / 3) * star_probs[1] + star_probs[2]
         + (1 / 3) * star_probs[3]) * 100, 1
    )

    positive_score = round(
        ((2 / 3) * star_probs[3] + star_probs[4]) * 100, 1
    )

    aggregated = {
        "negative": negative_score,
        "neutral": neutral_score,
        "positive": positive_score,
    }

    # Give Neutral priority when its score is very close
    # to either Positive or Negative.
    neutral_threshold = 5.0
    
    if (
    abs(neutral_score - positive_score) <= neutral_threshold
    or abs(neutral_score - negative_score) <= neutral_threshold
):
        predicted = "neutral"
    else:
        predicted = max(aggregated, key=aggregated.get)
    confidence = aggregated[predicted]

    result = {
        "sentiment": predicted,
        "confidence": confidence,
        "positive_score": positive_score,
        "neutral_score": neutral_score,
        "negative_score": negative_score,
        "confidence_level": confidence_level(confidence),
        "probabilities": aggregated,
    }

    logger.debug(
        "Analysis complete: %s (%.1f%%)",
        predicted,
        confidence,
    )

    return result
