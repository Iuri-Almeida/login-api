from fastapi import FastAPI

from app.infra.routes import auth


app = FastAPI(title="Authenticator")

app.include_router(auth.router)
