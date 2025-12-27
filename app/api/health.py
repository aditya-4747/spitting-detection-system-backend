from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    return { "statusCode": 200, "message": "OK"}