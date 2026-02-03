from fastapi import APIRouter

router = APIRouter()

@router.get("/test")
async def test_endpoint():
    return {"message": "Backend is working!"}

@router.post("/echo")
async def echo(data: dict):
    return {"received": data}