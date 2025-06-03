from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import answer, slm, translate, chat

app = FastAPI(title="Medical QA API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(answer.router)
app.include_router(slm.router)
app.include_router(translate.router)
app.include_router(chat.router)