from app import db
from app.feature_flags import is_flag_enabled


def charge_wallet(user_id: str, amount: float, description: str, business_id: str) -> dict:
    """
    Charge a user's wallet with optional business expense categorization.
    """
    if user_id not in db.wallets:
        raise ValueError(f"Wallet not found for user {user_id}")

    db.transaction_counter += 1
    transaction_id = str(db.transaction_counter)

    transaction = {
        "id": transaction_id,
        "user_id": user_id,
        "amount": amount,
        "description": description,
    }

    # Add enhanced fields if flag is enabled
    if is_flag_enabled("ff_b2b_bulk_charge", business_id):
        transaction.update({
            "category": "business_expense",
            "tax_deductible": True,
            "invoice_eligible": True,
        })
    else:
        transaction["category"] = "general"

    # Update wallet
    db.wallets[user_id]["balance"] += amount
    db.wallets[user_id]["transactions"].append(transaction_id)
    db.transactions[transaction_id] = transaction

    return transaction


def get_balance(user_id: str, business_id: str) -> dict:
    """
    Get wallet balance with optional detailed breakdown.
    """
    if user_id not in db.wallets:
        raise ValueError(f"Wallet not found for user {user_id}")

    wallet = db.wallets[user_id]
    balance = wallet["balance"]

    # Return detailed breakdown if flag is enabled
    if is_flag_enabled("ff_b2b_detailed_balance", business_id):
        # Calculate breakdown by category
        breakdown = {}
        for txn_id in wallet["transactions"]:
            txn = db.transactions[txn_id]
            category = txn.get("category", "general")
            if category not in breakdown:
                breakdown[category] = 0.0
            breakdown[category] += txn["amount"]

        return {
            "balance": balance,
            "breakdown": breakdown,
            "transaction_count": len(wallet["transactions"]),
        }
    else:
        return {"balance": balance}
