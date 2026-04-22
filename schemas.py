from pydantic import BaseModel, Field
from typing import List


class FinalAgentOutput(BaseModel):
    inferred_context: str = Field(description="The user's current inferred context.")
    key_signals: List[str] = Field(description="Important signals from the device log.")
    likely_user_need: str = Field(description="What the user most likely needs right now.")
    final_recommendation: str = Field(description="The single most helpful next step.")
    explanation: str = Field(description="Why this recommendation is appropriate.")