from fastapi import APIRouter, Header, HTTPException, Depends
from database import book_collection
from models.book_model import Book
from utils import decode_token
from bson.objectid import ObjectId

router = APIRouter()

def get_user_id(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token format")
    token = authorization.split(" ")[1]
    try:
        payload = decode_token(token)
        return payload["user_id"]
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@router.post("/books")
def add_book(book: Book, user_id: str = Depends(get_user_id)):
    book_data = book.dict()
    book_data["user_id"] = user_id  # ✅ Assign user ID from token
    book_collection.insert_one(book_data)
    return {"message": "Book added"}

@router.get("/books")
def get_books(user_id: str = Depends(get_user_id)):
    books = list(book_collection.find({"user_id": user_id}))
    for b in books:
        b["_id"] = str(b["_id"])
    return books

@router.put("/books/{book_id}")
def update_book(book_id: str, book: Book, user_id: str = Depends(get_user_id)):
    result = book_collection.update_one(
        {"_id": ObjectId(book_id), "user_id": user_id},
        {"$set": book.dict()}
    )
    return {"message": "Updated successfully"}

@router.delete("/books/{book_id}")
def delete_book(book_id: str, user_id: str = Depends(get_user_id)):
    book_collection.delete_one({"_id": ObjectId(book_id), "user_id": user_id})
    return {"message": "Deleted successfully"}
