from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from routers import note, user

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://localhost:5174",
    "http://localhost:5173",
    "https://note-v2.vercel.app",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user.router)
app.include_router(note.router)


@app.get("/")
def read_root():
    return FileResponse("file/index.html")
