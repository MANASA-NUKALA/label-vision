"""
NLP-based extraction logic for safety-critical fields from OCR text
This is the intelligence layer that identifies what matters for user safety
"""
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

class SafetyFieldExtractor:
    """
    Extracts safety-critical fields from OCR text:
    - Expiry date
    - Manufacture date
    - Product name
    - Allergens
    - Warnings
    - Ingredients summary
    """
    
    # Common allergen keywords
    ALLERGEN_KEYWORDS = {
        'milk': ['milk', 'dairy', 'lactose', 'whey', 'casein', 'buttermilk'],
        'nuts': ['nuts', 'peanut', 'almond', 'cashew', 'walnut', 'hazelnut', 'tree nuts'],
        'shellfish': ['shellfish', 'shrimp', 'crab', 'lobster', 'oyster', 'clam'],
        'fish': ['fish', 'salmon', 'tuna', 'cod', 'anchovies'],
        'gluten': ['gluten', 'wheat', 'barley', 'rye', 'oats'],
        'soy': ['soy', 'soybean'],
        'sesame': ['sesame'],
    }
    
    # Warning keywords (medical, safety)
    WARNING_KEYWORDS = [
        'warning', 'caution', 'danger', 'do not', 'not for', 'avoid',
        'keep away', 'toxic', 'poison', 'flammable', 'choking hazard',
        'consult doctor', 'medical', 'side effect', 'contraindication'
    ]
    
    # Date patterns
    DATE_PATTERNS = [
        r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})',  # DD/MM/YYYY or MM/DD/YYYY
        r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',    # YYYY/MM/DD
        r'(\w+)\s+(\d{1,2}),?\s+(\d{4})',        # Month DD, YYYY
        r'(\d{1,2})\s+(\w+)\s+(\d{4})',          # DD Month YYYY
    ]
    
    # Product type keywords
    PRODUCT_TYPES = {
        'food': ['food', 'snack', 'biscuit', 'cookie', 'chips', 'cereal', 'chocolate'],
        'medicine': ['medicine', 'tablet', 'capsule', 'syrup', 'oral', 'mg', 'ml'],
        'cosmetic': ['cosmetic', 'cream', 'lotion', 'shampoo', 'soap', 'lipstick'],
        'household': ['cleaning', 'detergent', 'disinfectant', 'bleach'],
    }
    
    @staticmethod
    def extract_all(ocr_text: str) -> Dict[str, Any]:
        """
        Extract all safety-critical fields from OCR text
        """
        if not ocr_text:
            return {
                "product_name": None,
                "expiry_date": None,
                "manufacture_date": None,
                "allergens": [],
                "warnings": [],
                "product_type": None,
                "confidence_score": 0,
                "is_safe": None,
                "summary": "Could not extract information from label"
            }
        
        extractor = SafetyFieldExtractor()
        
        # Extract all fields
        product_name = extractor._extract_product_name(ocr_text)
        product_type = extractor._detect_product_type(ocr_text)
        expiry_date = extractor._extract_expiry_date(ocr_text)
        manufacture_date = extractor._extract_manufacture_date(ocr_text)
        allergens = extractor._extract_allergens(ocr_text)
        warnings = extractor._extract_warnings(ocr_text)
        
        # Calculate safety status
        is_safe = extractor._check_expiry_status(expiry_date)
        confidence_score = extractor._calculate_confidence(
            product_name, expiry_date, allergens, warnings
        )
        
        # Create summary
        summary = extractor._create_summary(
            product_name, expiry_date, allergens, warnings, is_safe
        )
        
        return {
            "product_name": product_name,
            "product_type": product_type,
            "expiry_date": expiry_date,
            "manufacture_date": manufacture_date,
            "allergens": allergens,
            "warnings": warnings,
            "confidence_score": confidence_score,
            "is_safe": is_safe,
            "summary": summary,
            "raw_text": ocr_text[:500]  # First 500 chars for debugging
        }
    
    @staticmethod
    def _extract_product_name(text: str) -> Optional[str]:
        """
        Extract product name (usually first few words or marked sections)
        """
        lines = text.split('\n')
        # Usually product name is in first 3 lines, often all caps or prominent
        for line in lines[:3]:
            line = line.strip()
            if line and len(line) < 100 and len(line) > 3:
                # Filter out common labels
                if not any(keyword in line.lower() for keyword in ['ingredients', 'directions', 'warning']):
                    return line
        
        return None
    
    @staticmethod
    def _detect_product_type(text: str) -> Optional[str]:
        """Detect type of product (food, medicine, cosmetic, household)"""
        text_lower = text.lower()
        
        for ptype, keywords in SafetyFieldExtractor.PRODUCT_TYPES.items():
            if any(keyword in text_lower for keyword in keywords):
                return ptype
        
        return None
    
    @staticmethod
    def _extract_expiry_date(text: str) -> Optional[str]:
        """
        Extract expiry/best before date
        Looks for keywords like "expiry", "expires", "best before", "use by"
        """
        text_lower = text.lower()
        
        # Find expiry keyword locations
        expiry_keywords = ['expiry', 'expires', 'best before', 'use by', 'exp', 'best by']
        
        for keyword in expiry_keywords:
            pattern = rf'{keyword}[:\s]+(\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}|\d{{4}}[/-]\d{{1,2}}[/-]\d{{1,2}})'
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def _extract_manufacture_date(text: str) -> Optional[str]:
        """
        Extract manufacture/production date
        Looks for keywords like "mfg", "manufactured", "made on", "produced"
        """
        text_lower = text.lower()
        
        mfg_keywords = ['mfg', 'manufactured', 'made on', 'produced', 'production date', 'packing date']
        
        for keyword in mfg_keywords:
            pattern = rf'{keyword}[:\s]+(\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}|\d{{4}}[/-]\d{{1,2}}[/-]\d{{1,2}})'
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def _extract_allergens(text: str) -> List[str]:
        """
        Extract allergen information
        Looks for allergen keywords and patterns like "Contains:" or "May contain:"
        """
        allergens = []
        text_lower = text.lower()
        
        # Look for allergen sections
        allergen_section_pattern = r'(?:contains|allergen|allergens|may contain)[:\s]([^.\n]+)'
        matches = re.finditer(allergen_section_pattern, text_lower)
        
        for match in matches:
            allergen_text = match.group(1)
            # Check against allergen keywords
            for allergen_name, keywords in SafetyFieldExtractor.ALLERGEN_KEYWORDS.items():
                if any(keyword in allergen_text for keyword in keywords):
                    if allergen_name not in allergens:
                        allergens.append(allergen_name)
        
        # Also search entire text for allergen keywords
        for allergen_name, keywords in SafetyFieldExtractor.ALLERGEN_KEYWORDS.items():
            if any(keyword in text_lower for keyword in keywords):
                if allergen_name not in allergens:
                    allergens.append(allergen_name)
        
        return allergens
    
    @staticmethod
    def _extract_warnings(text: str) -> List[str]:
        """
        Extract warning information
        """
        warnings = []
        text_lower = text.lower()
        
        # Look for warning sections
        warning_patterns = [
            r'(?:warning|caution|attention)[:\s]+([^.\n]+)',
            r'(?:do not|avoid)[:\s]+([^.\n]+)',
        ]
        
        for pattern in warning_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                warning_text = match.group(1).strip()
                if warning_text:
                    warnings.append(warning_text)
        
        return warnings
    
    @staticmethod
    def _check_expiry_status(expiry_date: Optional[str]) -> Optional[bool]:
        """
        Check if product is expired
        Returns: True (safe/not expired), False (expired), None (could not determine)
        """
        if not expiry_date:
            return None
        
        try:
            # Parse date (flexible parsing)
            date_obj = SafetyFieldExtractor._parse_date(expiry_date)
            if date_obj:
                today = datetime.now().date()
                return date_obj > today
        except Exception as e:
            logger.warning(f"Could not parse expiry date: {expiry_date}")
        
        return None
    
    @staticmethod
    def _parse_date(date_str: str) -> Optional[object]:
        """
        Try to parse date string in multiple formats
        """
        from dateutil import parser
        
        try:
            return parser.parse(date_str).date()
        except:
            pass
        
        return None
    
    @staticmethod
    def _calculate_confidence(
        product_name: Optional[str],
        expiry_date: Optional[str],
        allergens: List[str],
        warnings: List[str]
    ) -> int:
        """
        Calculate confidence score (0-100)
        Higher score = more reliable extraction
        """
        score = 50  # Base score
        
        if product_name:
            score += 15
        if expiry_date:
            score += 20
        if allergens:
            score += 10
        if warnings:
            score += 5
        
        return min(score, 100)
    
    @staticmethod
    def _create_summary(
        product_name: Optional[str],
        expiry_date: Optional[str],
        allergens: List[str],
        warnings: List[str],
        is_safe: Optional[bool]
    ) -> str:
        """
        Create short spoken summary optimized for blind users
        """
        parts = []
        
        if product_name:
            parts.append(f"Product: {product_name}")
        
        if expiry_date:
            if is_safe is False:
                parts.append(f"⚠️ EXPIRED on {expiry_date}")
            elif is_safe is True:
                parts.append(f"Expires: {expiry_date}")
            else:
                parts.append(f"Best before: {expiry_date}")
        
        if allergens:
            allergen_str = ", ".join(allergens)
            parts.append(f"⚠️ Contains allergens: {allergen_str}")
        
        if warnings:
            warning_summary = " ".join(warnings[:2])  # Limit to first 2
            parts.append(f"⚠️ Warning: {warning_summary}")
        
        summary = ". ".join(parts)
        return summary if summary else "Label information extracted. Check details above."
