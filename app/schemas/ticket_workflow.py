
from pydantic import BaseModel
from typing import Literal


class TicketStatusUpdate(BaseModel):
    status: Literal[
        "In Progress",
        "Resolved",
        "Closed",
        "Reopened"
    ]
