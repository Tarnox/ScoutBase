from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .db import SessionLocal, engine, Base
from . import models, auth, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Scout Inventory", version="0.1.0")

# In production, serve UI from Caddy and call /api/*
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten when you know your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/auth/login", response_model=schemas.Token)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = auth.create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/api/auth/bootstrap", response_model=schemas.BootstrapResponse)
def bootstrap(payload: schemas.BootstrapRequest, db: Session = Depends(get_db)):
    """
    One-time admin creation. If an admin already exists, this endpoint is disabled.
    """
    if auth.admin_exists(db):
        raise HTTPException(status_code=400, detail="Bootstrap already completed")
    user = auth.create_user(db, username=payload.username, password=payload.password, role="admin")
    return {"created": True, "username": user.username}

@app.get("/api/me", response_model=schemas.UserOut)
def me(user=Depends(auth.current_user)):
    return user

# --- Minimal inventory endpoints (expand next) ---

@app.post("/api/items", response_model=schemas.ItemOut)
def create_item(payload: schemas.ItemCreate, db: Session = Depends(get_db), user=Depends(auth.require_role("quartermaster", "admin"))):
    item = models.Item(
        name=payload.name,
        category=payload.category,
        is_consumable=payload.is_consumable,
        unit=payload.unit,
        quantity=payload.quantity,
        condition=payload.condition,
        location=payload.location,
        barcode=payload.barcode,
        notes=payload.notes,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/api/items", response_model=list[schemas.ItemOut])
def list_items(db: Session = Depends(get_db), user=Depends(auth.current_user)):
    return db.query(models.Item).order_by(models.Item.name.asc()).all()

@app.get("/api/items/{item_id}", response_model=schemas.ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db), user=Depends(auth.current_user)):
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(404, "Item not found")
    return item
