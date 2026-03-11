from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from app.services import user_service, wallet_service


app = FastAPI(title="Platform Service")


class CreateUserRequest(BaseModel):
    name: str
    email: str
    business_id: str


class ChargeWalletRequest(BaseModel):
    user_id: str
    amount: float
    description: str
    business_id: str


class APIResponse(BaseModel):
    success: bool
    data: dict | None = None
    error: str | None = None


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return APIResponse(success=True, data={"status": "healthy"})


@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(request: CreateUserRequest):
    """Create a new user."""
    try:
        user = user_service.create_user(
            name=request.name,
            email=request.email,
            business_id=request.business_id,
        )
        return APIResponse(success=True, data=user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}")
def get_user(user_id: str):
    """Get a user by ID."""
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return APIResponse(success=True, data=user)


@app.post("/wallet/charge", status_code=status.HTTP_201_CREATED)
def charge_wallet(request: ChargeWalletRequest):
    """Charge a user's wallet."""
    try:
        transaction = wallet_service.charge_wallet(
            user_id=request.user_id,
            amount=request.amount,
            description=request.description,
            business_id=request.business_id,
        )
        return APIResponse(success=True, data=transaction)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/wallet/{user_id}/balance")
def get_balance(user_id: str, business_id: str = ""):
    """Get wallet balance for a user."""
    try:
        balance_data = wallet_service.get_balance(user_id, business_id)
        return APIResponse(success=True, data=balance_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
