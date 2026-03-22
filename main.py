from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date

app = FastAPI(title="Library Book Management System")


# -------------------------------
# Pydantic Models
# -------------------------------

class BookCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    author: str = Field(..., min_length=2, max_length=50)
    category: str = Field(..., min_length=2, max_length=30)
    year: int = Field(..., ge=1900, le=2100)
    available: bool = True


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    author: Optional[str] = Field(None, min_length=2, max_length=50)
    category: Optional[str] = Field(None, min_length=2, max_length=30)
    year: Optional[int] = Field(None, ge=1900, le=2100)
    available: Optional[bool] = None


class MemberCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)


class MemberUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[str] = Field(None, min_length=5, max_length=100)


class BorrowRequest(BaseModel):
    book_id: int
    member_id: int


# -------------------------------
# In-memory Data
# -------------------------------

books = [
    {
        "id": 1,
        "title": "Python Basics",
        "author": "John Smith",
        "category": "Programming",
        "year": 2020,
        "available": True
    },
    {
        "id": 2,
        "title": "FastAPI Guide",
        "author": "Alice Brown",
        "category": "Backend",
        "year": 2023,
        "available": True
    }
]

members = [
    {"id": 1, "name": "Dev", "email": "dev@example.com"},
    {"id": 2, "name": "Rahul", "email": "rahul@example.com"}
]

borrow_records = []


# -------------------------------
# Helper Functions
# -------------------------------

def find_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    return None


def find_member(member_id: int):
    for member in members:
        if member["id"] == member_id:
            return member
    return None


def find_borrow_record(borrow_id: int):
    for record in borrow_records:
        if record["id"] == borrow_id:
            return record
    return None


def get_next_book_id():
    return max([book["id"] for book in books], default=0) + 1


def get_next_member_id():
    return max([member["id"] for member in members], default=0) + 1


def get_next_borrow_id():
    return max([record["id"] for record in borrow_records], default=0) + 1


# -------------------------------
# 1. Home Route
# -------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to Library Book Management System"}


# -------------------------------
# 2. List All Books
# -------------------------------

@app.get("/books")
def get_all_books():
    return {"books": books}


# -------------------------------
# 3. Fixed route first
# -------------------------------

@app.get("/books/summary/count")
def get_books_count():
    return {"total_books": len(books)}


# -------------------------------
# 4. Search Books
# -------------------------------

@app.get("/books/search")
def search_books(
    keyword: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    category: Optional[str] = Query(None)
):
    result = books

    if keyword is not None:
        result = [book for book in result if keyword.lower() in book["title"].lower()]

    if author is not None:
        result = [book for book in result if author.lower() in book["author"].lower()]

    if category is not None:
        result = [book for book in result if category.lower() in book["category"].lower()]

    return {"results": result}


# -------------------------------
# 5. Sort Books
# -------------------------------

@app.get("/books/sort")
def sort_books(
    sort_by: str = Query("title", pattern="^(title|year)$"),
    order: str = Query("asc", pattern="^(asc|desc)$")
):
    sorted_books = sorted(books, key=lambda x: x[sort_by])
    if order == "desc":
        sorted_books.reverse()

    return {"sorted_books": sorted_books}


# -------------------------------
# 6. Paginate Books
# -------------------------------

@app.get("/books/paginate")
def paginate_books(
    page: int = Query(1, ge=1),
    limit: int = Query(5, ge=1)
):
    start = (page - 1) * limit
    end = start + limit
    return {
        "page": page,
        "limit": limit,
        "data": books[start:end]
    }


# -------------------------------
# 7. Combined Browse Endpoint
# -------------------------------

@app.get("/books/browse")
def browse_books(
    keyword: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sort_by: str = Query("title", pattern="^(title|year)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(5, ge=1)
):
    result = books

    if keyword is not None:
        result = [book for book in result if keyword.lower() in book["title"].lower()]

    if category is not None:
        result = [book for book in result if category.lower() in book["category"].lower()]

    result = sorted(result, key=lambda x: x[sort_by])

    if order == "desc":
        result.reverse()

    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "limit": limit,
        "total_results": len(result),
        "data": result[start:end]
    }


# -------------------------------
# 8. Get Book By ID
# -------------------------------

@app.get("/books/{book_id}")
def get_book_by_id(book_id: int):
    book = find_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


# -------------------------------
# 9. Create Book
# -------------------------------

@app.post("/books", status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    new_book = {
        "id": get_next_book_id(),
        "title": book.title,
        "author": book.author,
        "category": book.category,
        "year": book.year,
        "available": book.available
    }
    books.append(new_book)
    return {"message": "Book added successfully", "book": new_book}


# -------------------------------
# 10. Update Book
# -------------------------------

@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: BookUpdate):
    book = find_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if updated_book.title is not None:
        book["title"] = updated_book.title
    if updated_book.author is not None:
        book["author"] = updated_book.author
    if updated_book.category is not None:
        book["category"] = updated_book.category
    if updated_book.year is not None:
        book["year"] = updated_book.year
    if updated_book.available is not None:
        book["available"] = updated_book.available

    return {"message": "Book updated successfully", "book": book}


# -------------------------------
# 11. Delete Book
# -------------------------------

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    book = find_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    books.remove(book)
    return {"message": "Book deleted successfully"}


# -------------------------------
# 12. List Members
# -------------------------------

@app.get("/members")
def get_all_members():
    return {"members": members}


# -------------------------------
# 13. Get Member By ID
# -------------------------------

@app.get("/members/{member_id}")
def get_member_by_id(member_id: int):
    member = find_member(member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


# -------------------------------
# 14. Create Member
# -------------------------------

@app.post("/members", status_code=status.HTTP_201_CREATED)
def create_member(member: MemberCreate):
    new_member = {
        "id": get_next_member_id(),
        "name": member.name,
        "email": member.email
    }
    members.append(new_member)
    return {"message": "Member added successfully", "member": new_member}


# -------------------------------
# 15. Update Member
# -------------------------------

@app.put("/members/{member_id}")
def update_member(member_id: int, updated_member: MemberUpdate):
    member = find_member(member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    if updated_member.name is not None:
        member["name"] = updated_member.name
    if updated_member.email is not None:
        member["email"] = updated_member.email

    return {"message": "Member updated successfully", "member": member}


# -------------------------------
# 16. Delete Member
# -------------------------------

@app.delete("/members/{member_id}")
def delete_member(member_id: int):
    member = find_member(member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    members.remove(member)
    return {"message": "Member deleted successfully"}


# -------------------------------
# 17. Borrow Book
# -------------------------------

@app.post("/borrow", status_code=status.HTTP_201_CREATED)
def borrow_book(request: BorrowRequest):
    book = find_book(request.book_id)
    member = find_member(request.member_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    if not book["available"]:
        raise HTTPException(status_code=400, detail="Book is already borrowed")

    record = {
        "id": get_next_borrow_id(),
        "book_id": request.book_id,
        "member_id": request.member_id,
        "borrow_date": str(date.today()),
        "return_date": None,
        "status": "borrowed"
    }

    borrow_records.append(record)
    book["available"] = False

    return {"message": "Book borrowed successfully", "record": record}


# -------------------------------
# 18. Return Book
# -------------------------------

@app.post("/return/{borrow_id}")
def return_book(borrow_id: int):
    record = find_borrow_record(borrow_id)
    if not record:
        raise HTTPException(status_code=404, detail="Borrow record not found")

    if record["status"] == "returned":
        raise HTTPException(status_code=400, detail="Book already returned")

    book = find_book(record["book_id"])
    if book:
        book["available"] = True

    record["status"] = "returned"
    record["return_date"] = str(date.today())

    return {"message": "Book returned successfully", "record": record}


# -------------------------------
# 19. Active Borrow Records
# -------------------------------

@app.get("/borrow/active")
def active_borrow_records():
    active_records = [record for record in borrow_records if record["status"] == "borrowed"]
    return {"active_borrows": active_records}


# -------------------------------
# 20. Borrow History
# -------------------------------

@app.get("/borrow/history")
def borrow_history():
    return {"history": borrow_records}