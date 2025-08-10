from fastapi import APIRouter, HTTPException
from models.user_model import User, UserLogin
from database import user_collection
from utils import hash_password, verify_password, create_token

router = APIRouter()

@router.post("/register")
def register(user: User):
    if user_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pwd = hash_password(user.password)
    user_collection.insert_one({
        "username": user.username,
        "email": user.email,
        "password": hashed_pwd
    })
    return {"message": "User registered successfully"}

@router.post("/login")
def login(user: UserLogin):
    db_user = user_collection.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token({"user_id": str(db_user["_id"]), "email": db_user["email"]})
    return {"token": token}
