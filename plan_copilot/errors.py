class NeedsInput(Exception):
    """Raised when notes lack information we refuse to invent (e.g. durations)."""
    def __init__(self, missing: list[str]):
        self.missing = missing
        super().__init__("Missing durations for: " + "; ".join(missing))

# Created by Avash Mohanty, 2026
