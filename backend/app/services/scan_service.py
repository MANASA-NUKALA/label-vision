"""
Image processing and scanning services using DeepSeek OCR and NLP
Core intelligence for Label Vision Assistant
"""
import cv2
from pathlib import Path
import logging
from typing import Dict, Any
from app.services.nlp_extractor import SafetyFieldExtractor

logger = logging.getLogger(__name__)


def extract_text_from_image(image_path: str) -> str:
    """Extract text from image using DeepSeek OCR or fallback"""
    try:
        if not Path(image_path).exists():
            logger.warning(f"Image not found: {image_path}")
            return ""
        
        preprocessed_path = preprocess_image_for_ocr(image_path)
        text = deepseek_ocr(preprocessed_path)
        logger.info(f"Text extracted: {len(text)} characters")
        return text.strip()
    
    except Exception as e:
        logger.error(f"OCR error: {str(e)}")
        return ""


def deepseek_ocr(image_path: str) -> str:
    """Perform OCR using EasyOCR (DeepSeek alternative)"""
    try:
        try:
            import easyocr
            reader = easyocr.Reader(['en'], gpu=False)
            result = reader.readtext(image_path)
            extracted_text = "\n".join([text[1] for text in result])
            return extracted_text
        except ImportError:
            logger.warning("EasyOCR not installed. Using fallback.")
            return extract_text_fallback(image_path)
    
    except Exception as e:
        logger.error(f"OCR error: {str(e)}")
        return ""


def extract_text_fallback(image_path: str) -> str:
    """Fallback OCR for demo purposes"""
    logger.info("Using fallback OCR (limited). See README to install EasyOCR/DeepSeek")
    return "[Requires OCR setup - see README.md]"


def preprocess_image_for_ocr(image_path: str) -> str:
    """Preprocess image: denoise, enhance contrast, upscale"""
    try:
        image = cv2.imread(image_path)
        if image is None:
            return image_path
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray, h=10)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        opened = cv2.morphologyEx(enhanced, cv2.MORPH_OPEN, kernel)
        upscaled = cv2.resize(opened, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        
        temp_path = str(Path(image_path).parent / f"{Path(image_path).stem}_prep.jpg")
        cv2.imwrite(temp_path, upscaled)
        return temp_path
    
    except Exception as e:
        logger.error(f"Preprocessing error: {str(e)}")
        return image_path


def analyze_label(image_path: str, ocr_text: str) -> Dict[str, Any]:
    """
    Analyze label for safety-critical information
    Returns structured data for blind users
    """
    try:
        if not ocr_text:
            return {
                "product_name": None,
                "error": "No text extracted",
                "confidence_score": 0,
                "summary": "Could not extract text from label"
            }
        
        safety_data = SafetyFieldExtractor.extract_all(ocr_text)
        
        try:
            image = cv2.imread(image_path)
            if image is not None:
                height, width = image.shape[:2]
                safety_data["image_metadata"] = {"width": width, "height": height}
        except:
            pass
        
        logger.info(f"Label analysis complete. Confidence: {safety_data.get('confidence_score', 0)}")
        return safety_data
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return {"error": str(e), "confidence_score": 0}
