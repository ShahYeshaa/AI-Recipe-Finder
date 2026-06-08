from fastapi import APIRouter, Depends

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.post("/event")
def log_event(event_type: str, user_id: str = None, metadata: dict = None):

    # For now: just print or store later
    print({
        "event": event_type,
        "user_id": user_id,
        "metadata": metadata
    })

    return {"status": "logged"}