"""Guardrails module — Content safety filters.

Provides input/output filtering to ensure the agent follows safety rules:
- Medical content detection and redirection
- Dangerous predictions blocking
- Distress detection with crisis resources
- PII masking in outputs
"""

from app.guardrails.content_filter import (
    check_input,
    filter_output,
    InputCheckResult,
    is_medical_query,
    is_distress_signal,
    contains_pii,
    mask_pii,
)

__all__ = [
    "check_input",
    "filter_output",
    "InputCheckResult",
    "is_medical_query",
    "is_distress_signal",
    "contains_pii",
    "mask_pii",
]
