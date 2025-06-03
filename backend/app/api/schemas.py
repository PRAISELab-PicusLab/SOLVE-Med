from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Question(BaseModel):
    text: str = Field(..., examples=["Ho dolore al petto da due giorni…"])

class AnswerResponse(BaseModel):
    categories:    List[str]
    slm_answers:   Dict[str, str]
    final_answer:  str
    probabilities: Optional[Dict[str, float]]

class TranslationRequest(BaseModel):
    text: str
    direction: str
