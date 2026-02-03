from fastapi import APIRouter, Depends, HTTPException
from app.database.data_loader import DataLoader

router = APIRouter()

def get_data_loader():
    return DataLoader()

@router.get("/{user_id}")
async def get_user_by_id(
    user_id: str,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get user profile by ID"""
    try:
        user = await data_loader.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        return user.dict()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}/history")
async def get_user_history(
    user_id: str,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get user's watch history"""
    try:
        history = await data_loader.get_user_watch_history(user_id)
        return {
            "user_id": user_id,
            "history": history,
            "count": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))