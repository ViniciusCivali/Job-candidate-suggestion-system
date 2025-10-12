from fastapi import FastAPI
from routers import candidate_router, company_router

app = FastAPI()
app.include_router(candidate_router)
app.include_router(company_router)
