from app import db
from app.feature_flags import is_flag_enabled


def create_user(name: str, email: str, business_id: str) -> dict:
    """
    Create a new user with optional enhanced business fields.
    Auto-creates a wallet for the user.
    """
    db.user_counter += 1
    user_id = str(db.user_counter)

    user = {
        "id": user_id,
        "name": name,
        "email": email,
        "business_id": business_id,
    }

    # Add enhanced fields if flag is enabled
    if is_flag_enabled("ff_b2b_enhanced_user", business_id):
        user.update({
            "type": "business",
            "company_name": "",
            "role": "",
            "department": "",
            "business_tier": "standard",
        })
    else:
        user["type"] = "standard"

    db.users[user_id] = user

    # Auto-create wallet
    db.wallets[user_id] = {
        "user_id": user_id,
        "balance": 0.0,
        "transactions": [],
    }

    return user


def get_user(user_id: str) -> dict | None:
    """Get a user by ID."""
    return db.users.get(user_id)
