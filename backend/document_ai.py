"""
Document Intelligence Module - OCR, fraud detection, consistency validation
"""

import io
import re
import pdfplumber
from PIL import Image
import pytesseract
from typing import Dict, List, Optional

class DocumentIntelligence:
    """AI-powered document analysis"""
    
    def __init__(self):
        self.fraud_patterns = [
            r'photoshop', r'edited', r'modified',
            r'inconsistent', r'contradiction'
        ]
        
    def extract_text_from_pdf(self, file_bytes: bytes) -> str:
        """Extract text from PDF file"""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                return text
        except Exception as e:
            return f"Error extracting PDF text: {str(e)}"
    
    def extract_text_from_image(self, file_bytes: bytes) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(io.BytesIO(file_bytes))
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            return f"Error processing image: {str(e)}"
    
    def detect_inconsistencies(self, extracted_text: str, user_data: Dict) -> Dict:
        """
        Compare extracted document data with user-provided information
        Returns dictionary of inconsistencies found
        """
        inconsistencies = {
            'found': [],
            'missing_fields': [],
            'warning_flags': []
        }
        
        text_lower = extracted_text.lower()
        
        # Check for name inconsistencies
        if 'full_name' in user_data:
            name_parts = user_data['full_name'].lower().split()
            name_found = any(part in text_lower for part in name_parts if len(part) > 2)
            if not name_found and user_data['full_name']:
                inconsistencies['found'].append({
                    'field': 'name',
                    'message': 'Name not clearly found in document',
                    'severity': 'medium'
                })
        
        # Check date of birth
        if 'date_of_birth' in user_data:
            dob = user_data['date_of_birth']
            if dob and dob not in text_lower:
                inconsistencies['found'].append({
                    'field': 'date_of_birth',
                    'message': 'Date of birth mismatch or not found',
                    'severity': 'high'
                })
        
        # Check financial figures
        amount_pattern = r'\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:USD|US DOLLARS)?'
        amounts = re.findall(amount_pattern, text_lower)
        if amounts and 'monthly_income' in user_data:
            # Basic consistency check
            max_amount = max([float(a.replace(',', '')) for a in amounts if a.replace(',', '').replace('.', '').isdigit()], default=0)
            if max_amount > 0 and user_data.get('monthly_income', 0) > 0:
                ratio = max_amount / user_data['monthly_income']
                if ratio > 5 or ratio < 0.2:
                    inconsistencies['warning_flags'].append({
                        'field': 'financial',
                        'message': 'Document amounts significantly differ from declared income',
                        'severity': 'high'
                    })
        
        # Check for missing standard fields
        standard_fields = ['name', 'date', 'amount', 'signature']
        for field in standard_fields:
            if field not in text_lower:
                inconsistencies['missing_fields'].append(field)
        
        # Fraud detection heuristics
        fraud_indicators = []
        for pattern in self.fraud_patterns:
            if re.search(pattern, text_lower):
                fraud_indicators.append(pattern)
        
        if fraud_indicators:
            inconsistencies['warning_flags'].append({
                'field': 'fraud_detection',
                'message': f'Suspicious patterns detected: {", ".join(fraud_indicators)}',
                'severity': 'critical'
            })
        
        return inconsistencies
    
    def validate_document_quality(self, extracted_text: str) -> Dict:
        """
        Assess document quality (readability, completeness, etc.)
        """
        quality = {
            'score': 0,
            'readable': False,
            'text_length': len(extracted_text),
            'issues': []
        }
        
        if len(extracted_text) < 50:
            quality['issues'].append('Very little text extracted - document may be unreadable or scanned poorly')
            quality['score'] = 20
        elif len(extracted_text) < 200:
            quality['issues'].append('Limited text content - possible missing information')
            quality['score'] = 50
        else:
            quality['score'] = 80
        
        # Check for common quality indicators
        if any(word in extracted_text.lower() for word in ['error', 'cannot read', 'illegible']):
            quality['issues'].append('Document contains OCR errors or poor quality')
            quality['score'] -= 20
        
        quality['readable'] = quality['score'] >= 50
        
        return quality
    
    def generate_document_report(self, file_bytes: bytes, filename: str, user_data: Dict) -> Dict:
        """
        Complete document analysis report
        """
        # Determine file type and extract text
        if filename.lower().endswith('.pdf'):
            extracted_text = self.extract_text_from_pdf(file_bytes)
        elif filename.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff')):
            extracted_text = self.extract_text_from_image(file_bytes)
        else:
            extracted_text = "Unsupported file type"
        
        # Analyze
        inconsistencies = self.detect_inconsistencies(extracted_text, user_data)
        quality = self.validate_document_quality(extracted_text)
        
        # Calculate overall document score (0-100)
        doc_score = quality['score']
        inconsistency_penalty = len(inconsistencies['found']) * 5 + len(inconsistencies['warning_flags']) * 10
        doc_score = max(0, doc_score - inconsistency_penalty)
        
        return {
            'filename': filename,
            'document_score': doc_score,
            'quality': quality,
            'inconsistencies': inconsistencies,
            'extracted_text_preview': extracted_text[:500] + ("..." if len(extracted_text) > 500 else ""),
            'recommendations': self._get_recommendations_from_report(inconsistencies, quality)
        }
    
    def _get_recommendations_from_report(self, inconsistencies: Dict, quality: Dict) -> List[str]:
        recommendations = []
        if quality['score'] < 60:
            recommendations.append("Re-scan document with higher resolution (300 DPI recommended)")
        if inconsistencies.get('missing_fields'):
            recommendations.append(f"Ensure document contains all required fields: {', '.join(inconsistencies['missing_fields'])}")
        if inconsistencies.get('warning_flags'):
            for flag in inconsistencies['warning_flags']:
                recommendations.append(flag['message'])
        return recommendations

document_ai = DocumentIntelligence()