from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import models
import schemas
from database import engine, SessionLocal

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Password hashing setup
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------- USER REGISTER --------------------
@app.post("/users/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):

    # Check if email already exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash password
    hashed_password = pwd_context.hash(user.password)

    db_user = models.User(
        name=user.name,
        email=user.email,
        password=hashed_password
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# -------------------- ADD SKILL --------------------
@app.post("/skills/", response_model=schemas.SkillResponse)
def create_skill(skill: schemas.SkillCreate, db: Session = Depends(get_db)):

    db_skill = models.Skill(
        name=skill.name,
        type=skill.type,
        user_id=skill.user_id
    )

    db.add(db_skill)
    db.commit()
    db.refresh(db_skill)
    return db_skill


# -------------------- MATCH USERS --------------------
@app.get("/match/{skill_name}")
def match_users(skill_name: str, db: Session = Depends(get_db)):

    teach_users = db.query(models.Skill).filter(
        models.Skill.name == skill_name,
        models.Skill.type == "teach"
    ).all()

    learn_users = db.query(models.Skill).filter(
        models.Skill.name == skill_name,
        models.Skill.type == "learn"
    ).all()

    return {
        "teach_users": teach_users,
        "learn_users": learn_users
    }
# -------------------- LOGIN --------------------
@app.post("/login/")
def login_user(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.email == login_data.email).first()

    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not pwd_context.verify(login_data.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    return {"message": "Login successful"}