from pydantic import BaseModel, Field
from typing import Literal

class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5)

    category: Literal[
        "Hardware",
        "Software",
        "Network",
        "Account Access",
        "Other"
    ]

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ]