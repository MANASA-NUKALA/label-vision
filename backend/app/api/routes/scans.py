"""Scan routes for processing product labels"""
from fastapi import APIRouter, HTTPException, Depends, Header, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Scan, User
from app.schemas.schemas import ScanCreate, ScanResponse, ScanDetailResponse
from app.api.dependencies import get_current_user
from app.services.scan_service import extract_text_from_image, analyze_label
import logging
from typing import List

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=ScanResponse)
async def create_scan(
    scan: ScanCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """
    Create a new scan (process product label)
    Flow:
    1. Save scan record with status="processing"
    2. Extract text from image using DeepSeek OCR
    3. Analyze for safety-critical fields (expiry, allergens, warnings)
    4. Generate spoken summary for blind users
    5. Return structured JSON to frontend
    """
    try:
        # For now, allow scans without authentication for testing
        # In production: verify token and use current user
        
        new_scan = Scan(
            user_id=1,  # TODO: Get from current user
            image_path=scan.image_path,
            image_url=scan.image_url,
            scan_type=scan.scan_type,
            status="processing"
        )
        db.add(new_scan)
        db.flush()
        
        # Process image in background
        background_tasks.add_task(
            process_label_async,
            scan_id=new_scan.id,
            image_path=scan.image_path,
            db=db
        )
        
        db.commit()
        db.refresh(new_scan)
        
        return ScanResponse.model_validate(new_scan)
    
    except Exception as e:
        logger.error(f"Scan creation error: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Scan creation failed")

@router.get("/{scan_id}", response_model=ScanDetailResponse)
async def get_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """Get scan details with analysis results"""
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return ScanDetailResponse.model_validate(scan)

@router.get("/", response_model=List[ScanResponse])
async def list_scans(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    """List user's scans"""
    # TODO: Filter by current user
    scans = db.query(Scan).offset(skip).limit(limit).all()
    return [ScanResponse.model_validate(s) for s in scans]

async def process_label_async(scan_id: int, image_path: str, db: Session):
    """
    Background task: Process product label
    1. Extract text via OCR
    2. Analyze for safety info
    3. Store results
    """
    import time
    
    try:
        start_time = time.time()
        
        # Step 1: Extract text from image using DeepSeek OCR
        logger.info(f"Extracting text from label: {image_path}")
        extracted_text = extract_text_from_image(image_path)
        
        if not extracted_text:
            logger.warning(f"No text extracted from {image_path}")
        
        # Step 2: Analyze label for safety-critical fields
        logger.info(f"Analyzing label for safety information")
        analysis_result = analyze_label(image_path, extracted_text)
        
        processing_time = int((time.time() - start_time) * 1000)  # ms
        
        # Step 3: Update scan record with results
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan:
            scan.extracted_text = extracted_text[:2000]  # Limit stored text
            scan.analysis_result = analysis_result
            scan.processing_time = processing_time
            scan.status = "completed"
            
            # Set confidence from analysis
            if analysis_result:
                scan.confidence_score = analysis_result.get("confidence_score", 50)
            
            db.commit()
            
            logger.info(f"Label scan {scan_id} completed. Summary: {analysis_result.get('summary', 'N/A')}")
    
    except Exception as e:
        logger.error(f"Label processing error: {str(e)}")
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan:
            scan.status = "failed"
            scan.error_message = str(e)[:500]
            db.commit()
