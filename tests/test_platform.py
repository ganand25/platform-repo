import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import db


@pytest.fixture(autouse=True)
def reset_db():
    """Reset database before each test."""
    db.reset()


client = TestClient(app)


class TestHealthEndpoint:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "healthy"


class TestCreateUser:
    def test_create_user_with_enhanced_fields_flag_on(self):
        """Test user creation with ff_b2b_enhanced_user enabled (b2b_corp)."""
        response = client.post("/users", json={
            "name": "John Doe",
            "email": "john@b2bcorp.com",
            "business_id": "b2b_corp"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["type"] == "business"
        assert "company_name" in data["data"]
        assert "role" in data["data"]
        assert "department" in data["data"]
        assert "business_tier" in data["data"]

    def test_create_user_without_enhanced_fields_flag_off(self):
        """Test user creation with ff_b2b_enhanced_user disabled (other_business)."""
        response = client.post("/users", json={
            "name": "Jane Smith",
            "email": "jane@otherbiz.com",
            "business_id": "other_business"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["type"] == "standard"
        assert "company_name" not in data["data"]
        assert "role" not in data["data"]
        assert "department" not in data["data"]
        assert "business_tier" not in data["data"]


class TestGetUser:
    def test_get_user_exists(self):
        """Test retrieving an existing user."""
        # Create user first
        create_response = client.post("/users", json={
            "name": "Test User",
            "email": "test@example.com",
            "business_id": "test_business"
        })
        user_id = create_response.json()["data"]["id"]

        # Get user
        response = client.get(f"/users/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == user_id
        assert data["data"]["name"] == "Test User"

    def test_get_user_not_found(self):
        """Test retrieving a non-existent user."""
        response = client.get("/users/999")
        assert response.status_code == 404


class TestChargeWallet:
    def test_charge_wallet_with_business_categorization_flag_on(self):
        """Test wallet charge with ff_b2b_bulk_charge enabled (b2b_corp)."""
        # Create user first
        create_response = client.post("/users", json={
            "name": "Business User",
            "email": "biz@b2bcorp.com",
            "business_id": "b2b_corp"
        })
        user_id = create_response.json()["data"]["id"]

        # Charge wallet
        response = client.post("/wallet/charge", json={
            "user_id": user_id,
            "amount": 100.50,
            "description": "Office supplies",
            "business_id": "b2b_corp"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["category"] == "business_expense"
        assert data["data"]["tax_deductible"] is True
        assert data["data"]["invoice_eligible"] is True

    def test_charge_wallet_without_business_categorization_flag_off(self):
        """Test wallet charge with ff_b2b_bulk_charge disabled (other_business)."""
        # Create user first
        create_response = client.post("/users", json={
            "name": "Regular User",
            "email": "user@otherbiz.com",
            "business_id": "other_business"
        })
        user_id = create_response.json()["data"]["id"]

        # Charge wallet
        response = client.post("/wallet/charge", json={
            "user_id": user_id,
            "amount": 50.25,
            "description": "Purchase",
            "business_id": "other_business"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["category"] == "general"
        assert "tax_deductible" not in data["data"]
        assert "invoice_eligible" not in data["data"]

    def test_charge_wallet_user_not_found(self):
        """Test charging wallet for non-existent user."""
        response = client.post("/wallet/charge", json={
            "user_id": "999",
            "amount": 100.0,
            "description": "Test",
            "business_id": "test"
        })
        assert response.status_code == 404


class TestGetBalance:
    def test_get_balance_with_detailed_breakdown_flag_on(self):
        """Test balance retrieval with ff_b2b_detailed_balance enabled (b2b_corp)."""
        # Create user
        create_response = client.post("/users", json={
            "name": "Business User",
            "email": "biz@b2bcorp.com",
            "business_id": "b2b_corp"
        })
        user_id = create_response.json()["data"]["id"]

        # Add multiple transactions
        client.post("/wallet/charge", json={
            "user_id": user_id,
            "amount": 100.0,
            "description": "Charge 1",
            "business_id": "b2b_corp"
        })
        client.post("/wallet/charge", json={
            "user_id": user_id,
            "amount": 50.0,
            "description": "Charge 2",
            "business_id": "b2b_corp"
        })

        # Get balance
        response = client.get(f"/wallet/{user_id}/balance?business_id=b2b_corp")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["balance"] == 150.0
        assert "breakdown" in data["data"]
        assert "transaction_count" in data["data"]
        assert data["data"]["transaction_count"] == 2
        assert data["data"]["breakdown"]["business_expense"] == 150.0

    def test_get_balance_without_detailed_breakdown_flag_off(self):
        """Test balance retrieval with ff_b2b_detailed_balance disabled (other_business)."""
        # Create user
        create_response = client.post("/users", json={
            "name": "Regular User",
            "email": "user@otherbiz.com",
            "business_id": "other_business"
        })
        user_id = create_response.json()["data"]["id"]

        # Add transaction
        client.post("/wallet/charge", json={
            "user_id": user_id,
            "amount": 75.0,
            "description": "Charge",
            "business_id": "other_business"
        })

        # Get balance
        response = client.get(f"/wallet/{user_id}/balance?business_id=other_business")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["balance"] == 75.0
        assert "breakdown" not in data["data"]
        assert "transaction_count" not in data["data"]

    def test_get_balance_user_not_found(self):
        """Test balance retrieval for non-existent user."""
        response = client.get("/wallet/999/balance?business_id=test")
        assert response.status_code == 404
