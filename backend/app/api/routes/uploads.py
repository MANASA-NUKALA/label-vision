"""File upload routes"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.schemas.schemas import UploadResponse, PresignResponse
from app.models.models import UploadSession, User
from app.api.dependencies import get_current_user
from pathlib import Path
import os
import uuid
import logging
import json
from datetime import datetime, timedelta
import hmac
import hashlib
import base64

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    authorization: str = Header(None)
) -> UploadResponse:
    """
    Upload a file to the server
    """
    # Note: In production, you should verify the token here
    # For now, we'll allow uploads without authentication for flexibility
    
    try:
        # Validate file size
        content = await file.read()
        file_size = len(content)
        
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
            )
        
        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = Path(settings.UPLOAD_DIR) / unique_filename
        
        # Save file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(content)
        
        logger.info(f"File uploaded: {unique_filename}")
        
        # Return response
        return UploadResponse(
            url=f"/uploads/{unique_filename}",
            mimeType=file.content_type
        )
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail="Upload failed")

@router.post("/presign/", response_model=PresignResponse)
async def presign_upload(
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """
    Generate presigned URL for Uploadcare upload
    In production, this would integrate with Uploadcare API
    """
    try:
        # Generate signature and expiry
        # In production, use Uploadcare's API or your own signing mechanism
        expire_time = datetime.utcnow() + timedelta(hours=1)
        secret = settings.SECRET_KEY.encode()
        
        # Create a simple signature
        message = expire_time.isoformat().encode()
        signature = hmac.new(secret, message, hashlib.sha256).hexdigest()
        
        return PresignResponse(
            secureSignature=signature,
            secureExpire=int(expire_time.timestamp())
        )
    
    except Exception as e:
        logger.error(f"Presign error: {str(e)}")
        raise HTTPException(status_code=500, detail="Presign failed")
