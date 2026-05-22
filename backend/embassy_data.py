"""
Embassy intelligence database - mock data for demonstration
Stores country-specific requirements, rejection trends, and policy updates
"""

EMBASSY_REQUIREMENTS = {
    "UK": {
        "Student": {
            "min_bank_balance_usd": 15000,
            "required_docs": ["passport", "CAS", "bank_statements", "IELTS", "SOP"],
            "min_english_score": 6.0,
            "sponsorship_allowed": True,
            "min_age": 18,
            "max_age": None,
            "home_ties_required": "medium",
            "rejection_trend": "stable",
            "approval_rate": 0.82
        },
        "Tourist": {
            "min_bank_balance_usd": 3000,
            "required_docs": ["passport", "bank_statements", "itinerary", "employment_letter"],
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "high",
            "rejection_trend": "increasing",
            "approval_rate": 0.75
        },
        "Work": {
            "min_bank_balance_usd": 2000,
            "required_docs": ["passport", "job_offer", "certificate_of_sponsorship", "bank_statements"],
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "low",
            "rejection_trend": "stable",
            "approval_rate": 0.88
        }
    },
    "Canada": {
        "Student": {
            "min_bank_balance_usd": 20000,
            "required_docs": ["passport", "LOA", "GIC_certificate", "medical_exam", "SOP"],
            "min_english_score": 6.5,
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "medium",
            "rejection_trend": "decreasing",
            "approval_rate": 0.70
        },
        "Tourist": {
            "min_bank_balance_usd": 5000,
            "required_docs": ["passport", "bank_statements", "travel_history", "invitation_letter"],
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "high",
            "rejection_trend": "stable",
            "approval_rate": 0.78
        }
    },
    "USA": {
        "Student (F1)": {
            "min_bank_balance_usd": 25000,
            "required_docs": ["passport", "I-20", "SEVIS_receipt", "bank_statements", "SOP"],
            "min_english_score": 6.5,
            "sponsorship_allowed": True,
            "min_age": 14,
            "home_ties_required": "high",
            "rejection_trend": "increasing",
            "approval_rate": 0.68
        },
        "Tourist (B1/B2)": {
            "min_bank_balance_usd": 8000,
            "required_docs": ["passport", "DS-160", "bank_statements", "travel_itinerary"],
            "sponsorship_allowed": True,
            "min_age": 14,
            "home_ties_required": "very_high",
            "rejection_trend": "increasing",
            "approval_rate": 0.72
        }
    },
    "Australia": {
        "Student": {
            "min_bank_balance_usd": 18000,
            "required_docs": ["passport", "CoE", "OSHC", "bank_statements", "SOP"],
            "min_english_score": 6.0,
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "medium",
            "rejection_trend": "stable",
            "approval_rate": 0.85
        },
        "Tourist": {
            "min_bank_balance_usd": 4000,
            "required_docs": ["passport", "bank_statements", "travel_history", "employment_letter"],
            "sponsorship_allowed": True,
            "min_age": 18,
            "home_ties_required": "high",
            "rejection_trend": "stable",
            "approval_rate": 0.80
        }
    }
}

def get_embassy_requirements(country, visa_type):
    """Fetch embassy requirements for given country and visa category"""
    country_data = EMBASSY_REQUIREMENTS.get(country, {})
    return country_data.get(visa_type, None)

def get_all_embassy_info():
    """Return entire embassy intelligence database"""
    return EMBASSY_REQUIREMENTS