from fastapi import APIRouter

router = APIRouter(prefix="/test", tags=["Test API"])

@router.get("/hello")
def test_hello():
    return {"message": "Test Route Working!"}
