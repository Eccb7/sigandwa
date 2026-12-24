"""
Which world indicators, if any, measure each pattern precondition.

This is an explicit, reviewable judgement, not a text match. An empty list means
nothing in the indicator set measures that precondition, and the engine reports it
as unmeasured instead of guessing. Every indicator listed must rise as the
precondition gets stronger.
"""

from typing import Dict, List

PRECONDITION_INDICATORS: Dict[str, List[str]] = {
    # Moral Decay -> Divine Judgment
    "moral_relativism": ["Moral Relativism"],
    "covenant_unfaithfulness": ["Apostasy", "Secularization"],
    "injustice": ["Income Inequality"],
    # Pride -> Humbling/Fall
    "military_success": [],
    "economic_prosperity": [],
    "self_deification": [],
    # Exile -> Restoration
    "military_defeat": [],
    # Persecution -> Growth
    "religious_distinctiveness": [],
    "state_hostility": ["Christian Persecution"],
    # Unity -> Fragmentation
    "succession_crisis": [],
    "doctrinal_disputes": [],
    "resource_competition": [],
    # Promise Delayed -> Eventually Fulfilled
    "divine_promise_given": [],
    "immediate_fulfillment_fails": [],
}

# Position on the indicator's own scale (0 to 1) from which a precondition counts as present.
# A convention, not an estimate: it has not been fitted to historical outcomes.
PRESENT_THRESHOLD = 0.6
