# In-memory feature flag store
FEATURE_FLAGS = {
    "b2b_corp": {
        "ff_b2b_enhanced_user": True,
        "ff_b2b_bulk_charge": True,
        "ff_b2b_detailed_balance": True,
    }
}


def is_flag_enabled(flag_name: str, business_id: str) -> bool:
    """Check if a feature flag is enabled for a given business."""
    if business_id not in FEATURE_FLAGS:
        return False
    return FEATURE_FLAGS[business_id].get(flag_name, False)
