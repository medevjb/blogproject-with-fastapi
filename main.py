from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, SessionLocal
import models, schemas
from auth import create_access_token, verify_token, verify_password
from passlib.context import CryptContext

from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

import utils.transport
import utils.session
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

#Password Hashing Configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Fake dummy user database for demonstration purposes
fake_users_db = {
    "user": {
        "username": "user",
        "hashed_password": pwd_context.hash("password")
    }
}


@app.post("/login")
def login(from_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users_db.get(from_data.username)

    if not user or not verify_password(from_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

#Home
@app.get("/")
def home():
    return{
        "message": "Blog project run"
    }


#Create Blog
@app.post("/blogs", response_model=schemas.BlogCreateResponse, status_code=status.HTTP_201_CREATED)
def create_blog(blog:schemas.BlogCreate, db:Session= Depends(get_db)):
    try:
        new_blog = models.Blog(
            title = blog.title,
            body = blog.body
        )
        db.add(new_blog)
        db.commit()
        db.refresh(new_blog)

        return {
            "message": "Blog created Successfull",
            "data": new_blog
        }
    except:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Something went wrong")

#Get All Blogs
@app.get("/blogs", response_model=list[schemas.BlogResponse])
def get_blogs(db: Session = Depends(get_db)):
    return db.query(models.Blog).all()

#Get Single Blog
@app.get("/blogs/{id}", response_model = schemas.BlogCreateResponse)
def get_blog(id:int, db: Session = Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == id).first()

    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog Not Found")
    return{
        "message": "Blog Fetch Successfull",
        "data": blog 
    }

@app.put("/blogs/{id}", response_model = schemas.BlogCreateResponse)
def update_blog(id:int, blog:schemas.BlogCreate, db: Session = Depends(get_db)):
    try:
        ex_blog = db.query(models.Blog).filter(models.Blog.id == id).first()
        if not ex_blog:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog Not Found")

        ex_blog.title = blog.title
        ex_blog.body = blog.body
        
        db.commit()

        return {
            "message": "Blog Updated Successfull",
            "data": ex_blog
        }
    except:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Something went wrong")


@app.delete('/blogs/{id}', response_model = schemas.BlogCreateResponse)
def delete_blog(id:int, db: Session = Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == id).first()
    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog Not Found")

    db.delete(blog)
    db.commit()

    return {
            "message": "Blog Deleted Successfull",
            "data": blog
        }