from typing import List, Dict, Any
import re

from config import SUSPICION_THRESHOLD

class CorruptionDetector:
    """Rule-based corruption detector using keyword matching.

    This is a simple, explainable baseline for your semester project.
    Later, you can plug in a trained ML/NLP model here.
    """

    def __init__(self, suspicious_keywords: List[str]):
        # Normalize keywords to lowercase
        self.keywords = [kw.lower() for kw in suspicious_keywords]

    def analyze_transcript(self, transcript: str) -> Dict[str, Any]:
        """Analyze the given transcript for corruption cues.

        Args:
            transcript: Full conversation text (possibly multi-line).

        Returns:
            dict with:
              - verdict: 'NORMAL' or 'SUSPICIOUS'
              - score: float 0..1 (rough heuristic)
              - matched_keywords: list of strings
              - explanation: human-readable description
        """
        text = transcript.lower()

        matched = []
        for kw in self.keywords:
            # Use simple substring match; could be upgraded to regex/token-based
            if kw in text:
                matched.append(kw)

        # Simple heuristic score:
        # - 0 if nothing matched
        # - up to 1 as number of matches grows
        if not matched:
            score = 0.0
            verdict = "NORMAL"
            explanation = (
                "No suspicious keywords/phrases were detected in the conversation. "
                "Based on the current rule-based model, the interaction appears normal."
            )
        else:
            # Cap score at 1.0
            score = min(1.0, 0.2 * len(set(matched)))
            verdict = "SUSPICIOUS" if score >= SUSPICION_THRESHOLD else "NORMAL (LOW CONFIDENCE SUSPICION)"
            explanation = (
                "The following phrases related to possible off-record payment or adjustment "
                f"were detected: {', '.join(sorted(set(matched)))}. "
                "This suggests that there might have been an attempt to handle the fine "
                "informally instead of issuing a proper challan. "
                "A human supervisor should review this interaction."
            )

        return {
            "verdict": verdict,
            "score": score,
            "matched_keywords": sorted(set(matched)),
            "explanation": explanation,
        }
