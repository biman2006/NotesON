from fastapi import FastAPI, HTTPException, Query,Depends
from backend.schemas import Note_creation,Partial_update,Note_update,Note_Response,Note_Delete_response, Category_name, UserLogin, UserRegister, UserResponse, TokenResponse
from datetime import datetime,timezone
from backend.database import engine, Base , get_db
from backend.models.Note import Notes
from backend.models.category import Category
from backend.models.Users import User
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from fastapi.middleware.cors import CORSMiddleware
from backend.core.security import get_current_user, hashed_password, create_access_token, verify_password
import os


app=FastAPI()

DEFAULT_CATEGORIES = [
    "Personal",
    "Study",
    "Coding",
    "DSA",
    "Project"
]


def initialize_default_categories():
    db_generator=get_db()
    db = next(db_generator)


    try:
        for category_name in DEFAULT_CATEGORIES:
            existing_category = db.query(Category).filter(
                func.lower(Category.name) == category_name.lower()
            ).first()

            if existing_category is None:
                db.add(Category(name=category_name))

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:

        db_generator.close()

@app.on_event("startup")
def startup_event():
    initialize_default_categories()

FRONTEND_URL=os.getenv("FRONTEND_URL",
                       "http://127.0.0.1:5500")

app.add_middleware(
     CORSMiddleware,
     allow_origins=[FRONTEND_URL,
                    "http://127.0.0.1:5500"],

                    allow_credentials=True,
                    allow_methods=["*"],
                    allow_headers=["*"]
)

@app.get("/")
def health():
    return {"message":"Note maker is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

#db=[]
@app.post("/notes", response_model=Note_Response, status_code=201)
def create_note(note:Note_creation, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    note_data=note.model_dump()
    #note_id=len(db)+1
    #note_data["id"]=note_id

    selected_category=db.query(Category).filter(Category.name==note_data.pop("category")).first()

    if selected_category is None:
         raise HTTPException(
              status_code=400,
              detail="Category not found"
         )

    note_data["category_id"]=selected_category.id
    note_data["user_id"]=current_user.user_id
    notes=Notes(**note_data)

    try:
        db.add(notes)
        db.commit()
        db.refresh(notes)

    except IntegrityError as e:
         db.rollback()
         print("DATABASE ERROR:", repr(e.orig))

         raise HTTPException(
              status_code=400,
              detail="Database constraint violated. Please provide valid data."
         )
    except Exception:
         db.rollback()
         raise

    return notes


@app.get("/notes", response_model=list[Note_Response])
def fetch_note(skip:int=Query(default=0,ge=0),limit:int=Query(default=3,ge=1,le=100),db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    return db.query(Notes).filter(Notes.user_id==current_user.user_id).offset(skip).limit(limit).all()



@app.put("/notes/{note_id}", response_model=Note_Response )
def update_note(note_id:int,updated_note:Note_update,db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):

    note=db.query(Notes).filter(Notes.id==note_id, Notes.user_id==current_user.user_id).first()

    if note is None:
            raise HTTPException (

                    status_code=404,
                    detail="Note not found"

                )

    note.title=updated_note.title
    note.content=updated_note.content
    note.is_complete=updated_note.is_complete

    note.updated_at=datetime.now(timezone.utc)

    try:

        db.commit()
        db.refresh(note)
    except IntegrityError:
         db.rollback()
         raise HTTPException(

              status_code=400,
              detail="Database constraint violated. Please provide valid data."

         )
    except Exception:
         db.rollback()
         raise

    return note



@app.delete("/notes/{note_id}", response_model=Note_Delete_response)
def delete_note(note_id:int, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):

        note=db.query(Notes).filter(Notes.id==note_id, Notes.user_id==current_user.user_id).first()



        if note is None:

            raise HTTPException(
                        status_code=404,
                        detail="Note not found"
                    )
        try:

            db.delete(note)
            db.commit()


        except Exception:
             db.rollback()
             raise

            #for index,remaining_notes in enumerate(db,start=1):
              #  remaining_notes["id"]=index



        return{
            "message":"Note deleted successfully",

            "deleted_note_id":note.id}




@app.patch("/notes/{note_id}", response_model=Note_Response)
def update_note_partially(note_id:int,updated_note:Partial_update, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    #print("Received data:", updated_note)
    #print("Fields provided:", updated_note.model_fields_set)
    note=db.query(Notes).filter(Notes.id==note_id, Notes.user_id==current_user.user_id).first()


    if note is None:

        raise HTTPException(
                status_code=404,
                detail="Note not found"
                        )

    update_field=updated_note.model_dump(exclude_unset=True)


    if not update_field:
        raise HTTPException(
            status_code=400,
            detail="No field provided for update"
        )


    note.updated_at= datetime.now(timezone.utc)

    for key,value in update_field.items():
        setattr(note,key,value)
    try:
        db.commit()
        db.refresh(note)

    except IntegrityError:
         db.rollback()
         raise HTTPException(
              status_code=400,
              detail="Database constraints violated. Please provide valid data."
         )
    except Exception:
         db.rollback()
         raise


    return note


@app.get("/search/{note_title}", response_model=Note_Response)
def search_note(note_title:str,db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    note=db.query(Notes).filter(func.lower(Notes.title)==note_title.lower(), Notes.user_id==current_user.user_id).first()
    if note is None:
        raise HTTPException(
            status_code=404,
            detail="No notes found with this title"
        )
    return note


@app.post("/categories", status_code=201)
def Create_category(
    category: Category_name,
    db: Session = Depends(get_db)
):

    existing_category = db.query(Category).filter(
        Category.name == category.name
    ).first()

    if existing_category:
        return existing_category

    new_category = Category(name=category.name)

    try:
        db.add(new_category)
        db.commit()
        db.refresh(new_category)

    except IntegrityError:
        db.rollback()

        existing_category = db.query(Category).filter(
            Category.name == category.name
        ).first()

        if existing_category:
            return existing_category

        raise HTTPException(
            status_code=409,
            detail="Unable to create category."
        )

    return new_category



# REGISTRATION API

@app.post("/auth/register", response_model=TokenResponse, status_code=201)
def user_register(register:UserRegister, db:Session=Depends(get_db)):
     existing_user=db.query(User).filter(User.email==register.email).first()

     if existing_user:
          raise HTTPException(
               status_code=409,
               detail="Email already registered"
          )

     existing_username=db.query(User).filter(User.username==register.username).first()

     if existing_username:
          raise HTTPException(
               status_code=409,
               detail="Username already taken"
          )

     password_hash=hashed_password(register.password)

     new_user=User(email=str(register.email),
                   username=register.username,
                   password_hash=password_hash)

     try:
          db.add(new_user)
          db.commit()
          db.refresh(new_user)

     except IntegrityError:
          db.rollback()
          raise HTTPException(status_code=409,
                              detail="Email or username already registered")

     access_token=create_access_token(data={"sub":str(new_user.user_id)})
     return{
          "access_token":access_token,
          "token_type":"bearer"
     }


@app.post("/auth/login")
def user_login(credentials:UserLogin,db:Session=Depends(get_db)):
     existing_email=db.query(User).filter((User.email==credentials.email)).first()

     if existing_email is None:
          raise HTTPException(
               status_code=401,
               detail="Invalid email or password"
          )

     password=verify_password(credentials.password,existing_email.password_hash)

     if not password:
          raise HTTPException(
               status_code=401,
               detail="Invalid email or password"
          )

     else:
          access_token=create_access_token(data={"sub":str(existing_email.user_id)})

          return {
               "access_token":access_token,
               "token_type":"bearer"
          }
