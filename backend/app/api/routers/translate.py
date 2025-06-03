from fastapi import APIRouter, HTTPException
from ..schemas import TranslationRequest
from ...core.translation import translate as _translate

router = APIRouter()

@router.post("/translate")
def translate(req: TranslationRequest):
    try:
        out = _translate(req.text, req.direction)
        return {"translated_text": out}
    except ValueError as ve:
        raise HTTPException(400, str(ve))
    except Exception as e:          # pragma: no cover
        raise HTTPException(500, "Translation service error") from e
