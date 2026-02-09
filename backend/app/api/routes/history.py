"""Scan history routes"""
from fastapi import APIRouter, HTTPException, Depends, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import ScanHistory
from app.schemas.schemas import ScanHistoryResponse, ScanHistoryBase
from typing import List
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=List[ScanHistoryResponse])
async def get_history(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """Get scan history"""
    # TODO: Filter by current user
    history = db.query(ScanHistory).offset(skip).limit(limit).all()
    return [ScanHistoryResponse.model_validate(h) for h in history]

@router.post("/{scan_id}", response_model=ScanHistoryResponse)
async def save_to_history(
    scan_id: int,
    history_data: ScanHistoryBase,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """Save scan to history"""
    try:
        scan_history = ScanHistory(
            user_id=1,  # TODO: Get from current user
            scan_id=scan_id,
            title=history_data.title,
            tags=history_data.tags or [],
            is_starred=history_data.is_starred
        )
        db.add(scan_history)
        db.commit()
        db.refresh(scan_history)
        
        return ScanHistoryResponse.model_validate(scan_history)
    
    except Exception as e:
        logger.error(f"History save error: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="History save failed")

@router.delete("/{history_id}")
async def delete_history(
    history_id: int,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """Delete history entry"""
    try:
        history = db.query(ScanHistory).filter(ScanHistory.id == history_id).first()
        
        if not history:
            raise HTTPException(status_code=404, detail="History not found")
        
        db.delete(history)
        db.commit()
        
        return {"message": "History deleted successfully"}
    
    except Exception as e:
        logger.error(f"History delete error: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="History delete failed")
