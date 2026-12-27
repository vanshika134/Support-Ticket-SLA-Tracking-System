
from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    content: str
    created_at: object

    model_config = {"from_attributes": True}
