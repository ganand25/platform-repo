# In-memory database
users = {}
wallets = {}
transactions = {}

# Counters for generating IDs
user_counter = 0
transaction_counter = 0


def reset():
    """Reset the in-memory database. Used for testing."""
    global users, wallets, transactions, user_counter, transaction_counter
    users = {}
    wallets = {}
    transactions = {}
    user_counter = 0
    transaction_counter = 0
