from pydantic import BaseModel,Field,field_validator,ConfigDict, EmailStr
from datetime import datetime,timezone
from typing import List,Literal, Annotated,Optional


CategoryType=Literal[
   "Personal",
   "Study",
   "Coding",
   "DSA",
   "Project"
]

class Note_creation(BaseModel):
    
    title:Annotated[str,Field(min_length=3,max_length=50, description="The title can not be empty")]
    content:str
    is_complete:bool=False
    category:CategoryType
    

    #updated_at:datetime

    @field_validator("title")
    @classmethod
    def validate_title(cls,value):

        if value is None:
           raise ValueError("The title can not be Null")
        if not value.strip():
            raise ValueError("The title can not contain only white space")
        return value.strip()

    @field_validator("content")
    @classmethod
    def validate_content(cls, value):

     if value is None:
        raise ValueError("The Content can not be Null")
     if not value.strip():
        raise ValueError("Content cannot contain only whitespace")
     return value.strip()


class Note_update(BaseModel):
    title:Annotated[str,Field(min_length=3,max_length=50, description="The write the updated title")]
    content:str
    is_complete:bool


    @field_validator("title")
    @classmethod
    def validate_title(cls,value):

        if value is None:
           raise ValueError("Title can not be Null")
        if not value.strip():
         raise ValueError("The Title can not contain only white space")
        return value.strip()

    @field_validator("content")
    @classmethod
    def validate_content(cls, value):
     if value is None:
        raise ValueError("The Content can not be Null")
     if not value.strip():
        raise ValueError("Content cannot contain only whitespace")
     return value.strip()
    


class Partial_update(BaseModel):
    title: Optional[Annotated[str, Field(min_length=3, max_length=50)]] = None
    content:Optional[str]=None
    is_complete:Optional[bool]=None



    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls,value):
    
        if value is None:
            raise ValueError("Title can not be Null")
        if not value.strip():
            raise ValueError("The Title can not contain only white space")
        return value.strip()
    
    @field_validator("content", mode="before")
    @classmethod
    def validate_content(cls, value):
         if value is None:
            raise ValueError("The Content can not be Null")
         if not value.strip():
            raise ValueError("Content cannot contain only whitespace")
         return value.strip()
        


   

    


class Note_Response(BaseModel):
    id:int
    title:str
    content:str 
    is_complete:bool
    category:Optional[str]=None
    created_at:datetime
    updated_at:datetime

    model_config=ConfigDict(from_attributes=True)



    @field_validator("category", mode="before")
    @classmethod
    def get_category_name(cls,value):

       if value is None:
          return None
       return value.name

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def convert_timestamp(cls, value):

        if isinstance(value, datetime):
            return value

        if isinstance(value, (int, float)) or (
            isinstance(value, str) and value.isdigit()
        ):
            timestamp = float(value)

            # Convert microseconds to seconds
            if timestamp > 1_000_000_000_000:
                timestamp = timestamp / 1_000_000

            return datetime.fromtimestamp(timestamp, tz=timezone.utc)

        return value

class Note_Delete_response(BaseModel):
    message:str
    deleted_note_id:int


    model_config=ConfigDict(from_attributes=True)




# categroy Schema 

class Category_name(BaseModel):
   name:Literal["Personal","Study","Coding", "DSA", "Project" ]


   



class UserRegister(BaseModel):

   username:Annotated[
      str,
      Field(min_length=3,max_length=50)
   ]

   email:EmailStr

   password:Annotated[
      str,
      Field(min_length=8,max_length=128)
   ]

   @field_validator("username")
   @classmethod
   def validate_username(cls,value):
      if not value.strip():
         raise ValueError("Username cannot be empty")
      return value.strip()


class UserLogin(BaseModel):
   email:EmailStr
   password:str 

class UserResponse(BaseModel):
   user_id:int
   username:str 
   email:EmailStr
   created_at:datetime

   model_config=ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
   access_token:str 
   token_type:str="bearer"