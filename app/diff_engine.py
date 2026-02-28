import hashlib

def calculate_hash(text: str) -> str:
    """Calculate SHA-256 hash of a given text."""
    if not text:
        return ""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def compare_policies(old_text: str, new_text: str) -> dict:
    """
    Compare old and new policy texts to detect changes.
    Returns a dictionary with diff summary and materiality.
    """
    old_hash = calculate_hash(old_text)
    new_hash = calculate_hash(new_text)

    if old_hash == new_hash:
        return {"changed": False}

    # Mocking advanced diff logic
    if "share your data with third parties" in new_text and "share your data with third parties" not in (old_text or ""):
        return {
            "changed": True,
            "change_category": "DATA_USAGE_EXPANSION",
            "materiality_score": 4, # Significant change
            "diff_summary": "Added clause allowing data sharing with third parties."
        }

    if "binding arbitration" in new_text and "binding arbitration" not in (old_text or ""):
        return {
            "changed": True,
            "change_category": "ARBITRATION_CLAUSE_ADDED",
            "materiality_score": 3,
            "diff_summary": "Added binding arbitration clause."
        }

    return {
        "changed": True,
        "change_category": "GENERAL_UPDATE",
        "materiality_score": 1, # Minor change
        "diff_summary": "Minor wording updates."
    }
