from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import uvicorn
import io

from ml_model import predictor
from risk_engine import risk_engine
from document_ai import document_ai
from embassy_data import get_embassy_requirements, get_all_embassy_info

app = FastAPI(title="VisaIntel AI", description="Intelligent Visa Screening Platform", version="1.0")

# CORS for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class VisaApplication(BaseModel):
    # Personal Information
    full_name: str
    nationality: str
    age: int = Field(ge=0, le=120)
    date_of_birth: str
    
    # Financial Information
    annual_income_usd: float = Field(ge=0)
    monthly_income_usd: float = Field(ge=0)
    bank_balance_usd: float = Field(ge=0)
    has_sponsor: bool = False
    sponsor_strength: int = Field(ge=0, le=100, default=50)
    
    # Employment
    employment_status: str  # employed, self_employed, student, unemployed, retired
    employment_years: float = Field(ge=0)
    occupation: str
    
    # Travel & Immigration
    travel_history_score: int = Field(ge=0, le=100, description="Self-assessment or derived")
    previous_visa_rejections: int = Field(ge=0, default=0)
    previous_visa_approvals: int = Field(ge=0, default=0)
    has_overstayed: bool = False
    
    # Application Details
    destination_country: str
    visa_category: str
    purpose_of_travel: str
    intended_stay_months: int = Field(ge=0)
    
    # Supporting Documents
    has_sop: bool = False
    sop_quality_score: int = Field(ge=0, le=100, default=50)
    documents_completeness: int = Field(ge=0, le=100, default=50)
    
    # Language
    english_proficiency_score: int = Field(ge=0, le=100, default=50)
    
    # Home Country Ties
    has_property: bool = False
    has_family_dependents: bool = False
    home_ties_self_score: int = Field(ge=0, le=100, default=50)
    
    def to_features_dict(self, embassy_req=None):
        """Convert application to feature vector for ML model"""
        
        # Calculate derived scores
        # Financial score based on bank balance, income, and embassy requirements
        min_balance_req = embassy_req.get('min_bank_balance_usd', 10000) if embassy_req else 10000
        if self.bank_balance_usd >= min_balance_req * 1.5:
            financial_score = 85
        elif self.bank_balance_usd >= min_balance_req:
            financial_score = 65
        elif self.bank_balance_usd >= min_balance_req * 0.5:
            financial_score = 45
        else:
            financial_score = 25
        
        # Adjust for income and sponsor
        if self.has_sponsor:
            financial_score += self.sponsor_strength * 0.15
        
        # Employment score
        if self.employment_status == 'employed':
            emp_score = min(100, self.employment_years * 10 + 50)
        elif self.employment_status == 'self_employed':
            emp_score = min(90, self.employment_years * 8 + 40)
        elif self.employment_status == 'student':
            emp_score = 60
        else:
            emp_score = 30
        
        # Home ties score
        ties_score = self.home_ties_self_score
        if self.has_property:
            ties_score += 15
        if self.has_family_dependents:
            ties_score += 10
        ties_score = min(100, ties_score)
        
        # Documentation score
        doc_score = self.documents_completeness
        if self.has_sop:
            doc_score = (doc_score + self.sop_quality_score) / 2
        
        # Age score (optimal ages 22-35)
        if 22 <= self.age <= 35:
            age_score = 90
        elif 18 <= self.age < 22:
            age_score = 70
        elif 36 <= self.age <= 50:
            age_score = 75
        else:
            age_score = 50
        
        # Previous rejections impact
        rej_score = max(0, 100 - self.previous_visa_rejections * 30)
        
        # Country risk score (simplified based on nationality)
        high_risk_countries = ['Nigeria', 'Pakistan', 'Afghanistan', 'Syria', 'Yemen']
        medium_risk = ['India', 'Bangladesh', 'Philippines', 'Vietnam']
        if self.nationality in high_risk_countries:
            country_risk_score = 40
        elif self.nationality in medium_risk:
            country_risk_score = 60
        else:
            country_risk_score = 85
        
        # Income to requirement ratio
        income_req_ratio = min(3, self.annual_income_usd / max(1, min_balance_req)) if min_balance_req else 1
        
        return {
            'financial_score': min(100, financial_score),
            'travel_history_score': self.travel_history_score,
            'employment_score': emp_score,
            'home_ties_score': ties_score,
            'documentation_score': doc_score,
            'age_score': age_score,
            'previous_rejections': min(3, self.previous_visa_rejections),
            'country_risk_score': country_risk_score,
            'english_proficiency': self.english_proficiency_score,
            'income_to_requirement_ratio': income_req_ratio,
            'sponsorship_strength': self.sponsor_strength if self.has_sponsor else 0
        }

class PredictionResponse(BaseModel):
    success_probability: float
    risk_score: float
    risk_assessment: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    embassy_requirements: Optional[Dict]
    readiness_score: int
    overall_grade: str

class DocumentAnalysisResponse(BaseModel):
    filename: str
    document_score: int
    quality: Dict
    inconsistencies: Dict
    recommendations: List[str]
    extracted_preview: str

@app.get("/")
def root():
    return {"message": "VisaIntel AI API - Intelligent Visa Screening Platform"}

@app.get("/embassy-info")
def embassy_info(country: str, visa_type: str):
    """Get embassy-specific requirements"""
    reqs = get_embassy_requirements(country, visa_type)
    if not reqs:
        raise HTTPException(status_code=404, detail="Embassy requirements not found")
    return reqs

@app.get("/embassy-all")
def all_embassy_info():
    """Get all embassy intelligence data"""
    return get_all_embassy_info()

@app.post("/predict", response_model=PredictionResponse)
def predict_visa(application: VisaApplication):
    """Main prediction endpoint - returns success probability and recommendations"""
    
    # Get embassy requirements
    embassy_req = get_embassy_requirements(application.destination_country, application.visa_category)
    
    # Extract features
    features = application.to_features_dict(embassy_req)
    
    # Get ML prediction
    success_prob = predictor.predict_probability(features)
    
    # Assess risks
    risks = risk_engine.assess_risks(features, embassy_req)
    
    # Generate recommendations
    recommendations = risk_engine.generate_recommendations(risks, features, embassy_req)
    
    # Calculate overall risk score
    risk_score = risk_engine.calculate_overall_risk_score(risks)
    
    # Readiness score (average of success probability and risk score)
    readiness_score = round((success_prob + risk_score) / 2)
    
    # Overall grade
    if readiness_score >= 85:
        grade = "Excellent - Strong Application"
    elif readiness_score >= 70:
        grade = "Good - Likely Approval"
    elif readiness_score >= 55:
        grade = "Moderate Risk - Needs Improvement"
    elif readiness_score >= 40:
        grade = "High Risk - Major Improvements Needed"
    else:
        grade = "Critical Risk - Consider Delaying Application"
    
    return PredictionResponse(
        success_probability=success_prob,
        risk_score=risk_score,
        risk_assessment=risks,
        recommendations=recommendations[:5],  # Top 5 recommendations
        embassy_requirements=embassy_req,
        readiness_score=readiness_score,
        overall_grade=grade
    )

@app.post("/analyze-document", response_model=DocumentAnalysisResponse)
async def analyze_document(
    file: UploadFile = File(...),
    full_name: str = "",
    date_of_birth: str = "",
    monthly_income: float = 0
):
    """Upload and analyze visa document for inconsistencies and quality"""
    
    contents = await file.read()
    
    user_data = {
        'full_name': full_name,
        'date_of_birth': date_of_birth,
        'monthly_income': monthly_income
    }
    
    result = document_ai.generate_document_report(contents, file.filename, user_data)
    
    return DocumentAnalysisResponse(
        filename=result['filename'],
        document_score=result['document_score'],
        quality=result['quality'],
        inconsistencies=result['inconsistencies'],
        recommendations=result['recommendations'],
        extracted_preview=result['extracted_text_preview']
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)