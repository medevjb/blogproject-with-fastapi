from pydantic import  BaseModel

#Input Schema
class BlogCreate(BaseModel):
    title: str
    body: str

class BlogResponse(BaseModel):
    id: int
    title: str
    body: str

    model_config = {
        "from_attributes": True
    }

class BlogCreateResponse(BaseModel):
    message: str
    data: BlogResponse

    class Config:
        form_attributes = True