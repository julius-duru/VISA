import streamlit as st
import requests
import json
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time

# API Configuration
API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="VisaIntel AI - Intelligent Visa Screening",
    page_icon="🛂",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .risk-card {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .risk-critical { background-color: #FEE2E2; border-left: 4px solid #DC2626; }
    .risk-high { background-color: #FFEDD5; border-left: 4px solid #F97316; }
    .risk-medium { background-color: #FEF3C7; border-left: 4px solid #F59E0B; }
    .risk-low { background-color: #D1FAE5; border-left: 4px solid #10B981; }
    .recommendation-card {
        background-color: #F3F4F6;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 3px solid #3B82F6;
    }
    .success-badge {
        background-color: #10B981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: bold;
        display: inline-block;
    }
    .warning-badge {
        background-color: #F59E0B;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: bold;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/visa.png", width=80)
    st.title("VisaIntel AI")
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        ["🏠 Visa Eligibility Check", "📄 Document Intelligence", "🎤 Interview Prep", "📊 Embassy Intelligence", "ℹ️ About"]
    )
    
    st.markdown("---")
    st.caption("AI-Powered Visa Readiness Platform")
    st.caption("v1.0 | Predictive Analytics | Risk Assessment")

# Helper Functions
def call_prediction_api(application_data):
    """Call FastAPI prediction endpoint"""
    try:
        response = requests.post(f"{API_BASE_URL}/predict", json=application_data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Please ensure FastAPI server is running on port 8000")
        st.info("Run: `cd backend && uvicorn main:app --reload --port 8000`")
        return None

def call_document_analysis(file, full_name, dob, income):
    """Call document analysis endpoint"""
    try:
        files = {"file": file}
        data = {"full_name": full_name, "date_of_birth": dob, "monthly_income": income}
        response = requests.post(f"{API_BASE_URL}/analyze-document", files=files, data=data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Document analysis failed: {response.status_code}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend")
        return None

def display_risk_card(risk_name, risk_data):
    """Display risk assessment card"""
    level = risk_data.get('level', 'medium')
    score = risk_data.get('score', 50)
    
    level_class = f"risk-{level}"
    level_icon = {
        'critical': '🔴',
        'high': '🟠',
        'medium': '🟡',
        'low': '🟢'
    }.get(level, '⚪')
    
    st.markdown(f"""
    <div class="risk-card {level_class}">
        <strong>{level_icon} {risk_name.replace('_', ' ').title()}</strong><br>
        Risk Level: {level.upper()} | Score: {score}/100
    </div>
    """, unsafe_allow_html=True)

def display_gauge_chart(value, title, min_val=0, max_val=100):
    """Create gauge chart for score visualization"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [min_val, max_val]},
            'bar': {'color': "#3B82F6"},
            'steps': [
                {'range': [0, 40], 'color': "#FEE2E2"},
                {'range': [40, 70], 'color': "#FEF3C7"},
                {'range': [70, 100], 'color': "#D1FAE5"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    fig.update_layout(height=250)
    return fig

# Page: Visa Eligibility Check
if page == "🏠 Visa Eligibility Check":
    st.markdown('<div class="main-header">Visa Eligibility Assessment</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📋 Application Details")
        
        with st.expander("Personal Information", expanded=True):
            full_name = st.text_input("Full Name", value="John Doe")
            nationality = st.selectbox("Nationality", ["USA", "Canada", "UK", "India", "Nigeria", "Pakistan", "Philippines", "Other"])
            age = st.number_input("Age", min_value=18, max_value=80, value=28)
            dob = st.text_input("Date of Birth (YYYY-MM-DD)", value="1995-06-15")
        
        with st.expander("Financial Information", expanded=True):
            annual_income = st.number_input("Annual Income (USD)", min_value=0, value=45000)
            monthly_income = st.number_input("Monthly Income (USD)", min_value=0, value=3750)
            bank_balance = st.number_input("Bank Balance (USD)", min_value=0, value=25000)
            has_sponsor = st.checkbox("Has Financial Sponsor")
            sponsor_strength = st.slider("Sponsor Strength (0-100)", 0, 100, 70) if has_sponsor else 50
        
        with st.expander("Employment Details"):
            employment_status = st.selectbox("Employment Status", ["employed", "self_employed", "student", "unemployed", "retired"])
            employment_years = st.number_input("Years of Employment", min_value=0.0, value=3.5)
            occupation = st.text_input("Occupation", value="Software Engineer")
        
        with st.expander("Visa Application Details"):
            destination_country = st.selectbox("Destination Country", ["UK", "Canada", "USA", "Australia"])
            visa_category = st.selectbox("Visa Category", ["Student", "Tourist", "Work", "Business", "Family"])
            purpose = st.text_area("Purpose of Travel", value="To pursue higher education")
            intended_stay = st.number_input("Intended Stay (months)", min_value=1, value=12)
    
    with col2:
        st.subheader("📊 Additional Assessment Factors")
        
        with st.expander("Travel & Immigration History"):
            travel_score = st.slider("Travel History Score (0-100)", 0, 100, 65, 
                                     help="Higher score indicates better travel history (multiple countries, no violations)")
            prev_rejections = st.number_input("Previous Visa Rejections", min_value=0, max_value=5, value=0)
            prev_approvals = st.number_input("Previous Visa Approvals", min_value=0, value=1)
            overstayed = st.checkbox("Ever overstayed a visa")
        
        with st.expander("Documentation & Language"):
            doc_completeness = st.slider("Documentation Completeness (0-100)", 0, 100, 80)
            has_sop = st.checkbox("Have Statement of Purpose (SOP)")
            sop_quality = st.slider("SOP Quality (0-100)", 0, 100, 70) if has_sop else 50
            english_score = st.slider("English Proficiency (0-100)", 0, 100, 75)
        
        with st.expander("Home Country Ties"):
            home_ties_score = st.slider("Home Ties Score (0-100)", 0, 100, 60)
            has_property = st.checkbox("Own property in home country")
            has_dependents = st.checkbox("Have family dependents (spouse/children/parents)")
        
        # Submit button
        if st.button("🚀 Analyze Visa Readiness", type="primary", use_container_width=True):
            with st.spinner("AI analyzing your profile..."):
                # Prepare request payload
                application_data = {
                    "full_name": full_name,
                    "nationality": nationality,
                    "age": age,
                    "date_of_birth": dob,
                    "annual_income_usd": annual_income,
                    "monthly_income_usd": monthly_income,
                    "bank_balance_usd": bank_balance,
                    "has_sponsor": has_sponsor,
                    "sponsor_strength": sponsor_strength,
                    "employment_status": employment_status,
                    "employment_years": employment_years,
                    "occupation": occupation,
                    "travel_history_score": travel_score,
                    "previous_visa_rejections": prev_rejections,
                    "previous_visa_approvals": prev_approvals,
                    "has_overstayed": overstayed,
                    "destination_country": destination_country,
                    "visa_category": visa_category,
                    "purpose_of_travel": purpose,
                    "intended_stay_months": intended_stay,
                    "has_sop": has_sop,
                    "sop_quality_score": sop_quality,
                    "documents_completeness": doc_completeness,
                    "english_proficiency_score": english_score,
                    "has_property": has_property,
                    "has_family_dependents": has_dependents,
                    "home_ties_self_score": home_ties_score
                }
                
                result = call_prediction_api(application_data)
                
                if result:
                    # Store in session state
                    st.session_state['prediction_result'] = result
                    st.session_state['show_results'] = True
    
    # Display results if available
    if st.session_state.get('show_results', False):
        result = st.session_state['prediction_result']
        
        st.markdown("---")
        st.subheader("📈 Visa Readiness Results")
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Success Probability", f"{result['success_probability']}%", 
                      delta=f"{result['success_probability'] - 50:.0f}%" if result['success_probability'] != 50 else None)
        with col2:
            st.metric("Risk Score", f"{result['risk_score']}/100", 
                      delta=f"{result['risk_score'] - 50:.0f}%" if result['risk_score'] != 50 else None)
        with col3:
            st.metric("Readiness Score", f"{result['readiness_score']}/100")
        with col4:
            overall_class = "success-badge" if result['readiness_score'] >= 70 else "warning-badge"
            st.markdown(f'<div class="{overall_class}" style="text-align: center; margin-top: 0.5rem;">{result["overall_grade"]}</div>', 
                       unsafe_allow_html=True)
        
        # Gauges
        col1, col2 = st.columns(2)
        with col1:
            fig_prob = display_gauge_chart(result['success_probability'], "Success Probability")
            st.plotly_chart(fig_prob, use_container_width=True)
        with col2:
            fig_risk = display_gauge_chart(result['risk_score'], "Risk Score", 0, 100)
            st.plotly_chart(fig_risk, use_container_width=True)
        
        # Risk Assessment and Recommendations
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("⚠️ Risk Assessment")
            risks = result['risk_assessment']
            for risk_name, risk_data in risks.items():
                display_risk_card(risk_name, risk_data)
        
        with col2:
            st.subheader("💡 AI Recommendations")
            recommendations = result['recommendations']
            for rec in recommendations:
                with st.container():
                    st.markdown(f"""
                    <div class="recommendation-card">
                        <strong>📌 {rec['area'].replace('_', ' ').title()}</strong><br>
                        <span style="font-size: 0.9rem;">{rec['text']}</span><br>
                        <span style="font-size: 0.8rem; color: #6B7280;">Priority: {rec['priority'].upper()}</span>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Embassy Requirements
        if result.get('embassy_requirements'):
            st.subheader("🏛️ Embassy-Specific Requirements")
            reqs = result['embassy_requirements']
            req_df = pd.DataFrame([reqs]).T.reset_index()
            req_df.columns = ['Requirement', 'Value']
            st.dataframe(req_df, use_container_width=True, hide_index=True)

# Page: Document Intelligence
elif page == "📄 Document Intelligence":
    st.markdown('<div class="main-header">Document Intelligence</div>', unsafe_allow_html=True)
    
    st.info("Upload your visa documents for AI-powered analysis. The system will check for inconsistencies, missing fields, and document quality.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_file = st.file_uploader("Upload Document", type=['pdf', 'png', 'jpg', 'jpeg'])
        full_name = st.text_input("Applicant Full Name (for verification)")
        dob = st.text_input("Date of Birth (YYYY-MM-DD)")
        income = st.number_input("Monthly Income (USD)", min_value=0, value=3000)
        
        if uploaded_file and st.button("Analyze Document", type="primary"):
            with st.spinner("AI analyzing document..."):
                result = call_document_analysis(uploaded_file, full_name, dob, income)
                if result:
                    st.session_state['doc_result'] = result
    
    with col2:
        if st.session_state.get('doc_result'):
            doc_res = st.session_state['doc_result']
            
            st.subheader("📊 Document Analysis Report")
            st.metric("Document Quality Score", f"{doc_res['document_score']}/100")
            
            with st.expander("Quality Assessment", expanded=True):
                quality = doc_res['quality']
                st.write(f"**Text Length:** {quality['text_length']} characters")
                st.write(f"**Readable:** {'✅ Yes' if quality['readable'] else '❌ No'}")
                if quality['issues']:
                    for issue in quality['issues']:
                        st.warning(issue)
            
            with st.expander("Inconsistencies Detected", expanded=True):
                inconsistencies = doc_res['inconsistencies']
                if inconsistencies['found']:
                    for inc in inconsistencies['found']:
                        st.error(f"**{inc['field']}**: {inc['message']} (Severity: {inc['severity']})")
                else:
                    st.success("No inconsistencies found!")
                
                if inconsistencies['missing_fields']:
                    st.warning(f"Missing fields detected: {', '.join(inconsistencies['missing_fields'])}")
                
                if inconsistencies['warning_flags']:
                    for flag in inconsistencies['warning_flags']:
                        st.error(f"⚠️ {flag['message']}")
            
            with st.expander("Recommendations"):
                for rec in doc_res['recommendations']:
                    st.write(f"• {rec}")
            
            with st.expander("Extracted Text Preview"):
                st.text(doc_res['extracted_preview'])

# Page: Interview Preparation
elif page == "🎤 Interview Prep":
    st.markdown('<div class="main-header">AI Interview Preparation</div>', unsafe_allow_html=True)
    
    st.info("Practice embassy interviews with AI-powered simulation. Get feedback on your responses.")
    
    visa_type = st.selectbox("Select Visa Type for Interview", ["Student (F1/J1)", "Tourist (B1/B2)", "Work (H1B)", "UK Student", "Canada Student", "Schengen Tourist"])
    
    sample_questions = {
        "Student (F1/J1)": [
            "Why did you choose this university/program?",
            "How will you fund your studies and living expenses?",
            "What are your plans after graduation?",
            "Do you have strong ties to your home country?",
            "Why did you choose the USA over other countries?"
        ],
        "Tourist (B1/B2)": [
            "What is the purpose of your trip to the US?",
            "How long do you plan to stay?",
            "Who will sponsor your trip?",
            "What do you do for a living?",
            "Do you have family or friends in the US?"
        ],
        "Work (H1B)": [
            "What is your job title and responsibilities?",
            "Why did this company sponsor you?",
            "What is your educational background?",
            "How does this job relate to your degree?"
        ]
    }
    
    questions = sample_questions.get(visa_type, sample_questions["Student (F1/J1)"])
    
    st.subheader("🎙️ Mock Interview")
    
    responses = []
    for i, q in enumerate(questions):
        with st.expander(f"Question {i+1}: {q}"):
            answer = st.text_area(f"Your answer", key=f"q_{i}", height=100)
            if st.button(f"Analyze Answer {i+1}", key=f"analyze_{i}"):
                # Simple response analysis
                if len(answer) < 20:
                    st.warning("⚠️ Answer too short. Provide more details.")
                elif len(answer) > 200:
                    st.success("✅ Good length! Concise and detailed.")
                
                # Keyword suggestions
                keywords = ["study", "work", "family", "return", "plan", "fund", "support", "home"]
                found_keywords = [kw for kw in keywords if kw.lower() in answer.lower()]
                st.write(f"**Keywords detected:** {', '.join(found_keywords) if found_keywords else 'None - try to include key terms'}")
                
                # Confidence score simulation
                confidence = min(100, len(answer) * 0.3 + (len(found_keywords) * 10))
                st.progress(confidence / 100)
                st.write(f"**Response Quality Score:** {confidence:.0f}/100")
            responses.append(answer)
    
    if st.button("Complete Interview & Get Overall Score"):
        total_score = 0
        for ans in responses:
            if len(ans) > 50:
                total_score += 80
            elif len(ans) > 20:
                total_score += 50
            else:
                total_score += 20
        
        overall = total_score / len(questions) if questions else 0
        st.success(f"### Interview Readiness Score: {overall:.0f}/100")
        
        if overall >= 80:
            st.balloons()
            st.success("Excellent! You're well-prepared for the actual interview.")
        elif overall >= 60:
            st.info("Good foundation. Practice more and add specific details.")
        else:
            st.warning("Need significant improvement. Review common visa interview questions and practice with a friend.")

# Page: Embassy Intelligence
elif page == "📊 Embassy Intelligence":
    st.markdown('<div class="main-header">Embassy Intelligence Dashboard</div>', unsafe_allow_html=True)
    
    # Fetch embassy data from API
    try:
        response = requests.get(f"{API_BASE_URL}/embassy-all")
        if response.status_code == 200:
            embassy_data = response.json()
            
            st.subheader("📈 Global Visa Approval Trends")
            
            # Create approval rate visualization
            countries = []
            approval_rates = []
            for country, visas in embassy_data.items():
                for visa_type, details in visas.items():
                    countries.append(f"{country} - {visa_type}")
                    approval_rates.append(details.get('approval_rate', 0) * 100)
            
            fig = go.Figure(data=[
                go.Bar(x=countries, y=approval_rates, marker_color='#3B82F6')
            ])
            fig.update_layout(title="Approval Rates by Country & Visa Type", xaxis_tickangle=-45, height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            st.subheader("🏛️ Embassy Requirements Database")
            selected_country = st.selectbox("Select Country", list(embassy_data.keys()))
            if selected_country:
                st.write(f"### {selected_country}")
                visa_types = embassy_data[selected_country]
                for visa, reqs in visa_types.items():
                    with st.expander(f"{visa} Visa Requirements"):
                        st.json(reqs)
                        
                        # Rejection trend indicator
                        trend = reqs.get('rejection_trend', 'stable')
                        if trend == 'increasing':
                            st.warning("⚠️ Rejection trend: INCREASING - Apply with extra caution")
                        elif trend == 'decreasing':
                            st.success("✅ Rejection trend: DECREASING - Good time to apply")
                        else:
                            st.info("📊 Rejection trend: STABLE")
        else:
            st.error("Could not fetch embassy intelligence data")
    except:
        st.warning("Embassy intelligence API not available. Please ensure backend is running.")

# Page: About
elif page == "ℹ️ About":
    st.markdown('<div class="main-header">About VisaIntel AI</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### 🤖 AI-Powered Visa Screening Platform
    
    **VisaIntel AI** leverages machine learning, predictive analytics, and embassy intelligence to help applicants maximize their visa approval chances.
    
    ### Key Features Implemented
    
    - ✅ **ML-Based Success Prediction** - Random Forest model trained on synthetic visa data
    - ✅ **Risk Assessment Engine** - Identifies 7+ risk categories
    - ✅ **Personalized Recommendations** - Actionable suggestions for profile improvement
    - ✅ **Document Intelligence** - OCR, inconsistency detection, fraud flags
    - ✅ **Embassy Database** - Dynamic requirements for UK, Canada, USA, Australia
    - ✅ **Interview Preparation** - Simulated Q&A with scoring
    - ✅ **Readiness Dashboard** - Visual gauges and heatmaps
    
    ### Technology Stack
    
    - **Frontend**: Streamlit
    - **Backend**: FastAPI
    - **ML**: Scikit-learn (Random Forest)
    - **Document Processing**: PDFPlumber, Tesseract OCR
    - **Visualization**: Plotly, Streamlit
    
    ### Disclaimer
    
    This tool provides AI-based predictions and recommendations for informational purposes only. Visa approval depends on multiple factors including embassy discretion. Always consult official sources and immigration professionals.
    
    ### Getting Started
    
    1. Run backend: `cd backend && uvicorn main:app --reload --port 8000`
    2. Run frontend: `streamlit run streamlit_app.py`
    3. Access the web interface at `http://localhost:8501`
    
    """)
    
    st.info("📧 For support or partnership inquiries, contact: support@visaintel.ai")

# Footer
st.markdown("---")
st.caption("© 2024 VisaIntel AI | Intelligent Visa Screening Platform | AI-Powered Risk Assessment")