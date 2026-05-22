"""
Risk assessment and recommendation engine
"""

class RiskAssessmentEngine:
    """Evaluate risk factors and generate actionable recommendations"""
    
    def __init__(self):
        self.risk_thresholds = {
            'critical': 20,
            'high': 40,
            'medium': 60,
            'low': 80
        }
    
    def assess_risks(self, features_dict, embassy_req=None):
        """
        Identify risk categories based on feature scores
        
        Returns:
            dict with risk areas and levels
        """
        risks = {}
        
        # Financial risk
        financial_score = features_dict.get('financial_score', 50)
        if financial_score < 30:
            risks['financial'] = {'level': 'critical', 'score': financial_score}
        elif financial_score < 50:
            risks['financial'] = {'level': 'high', 'score': financial_score}
        elif financial_score < 70:
            risks['financial'] = {'level': 'medium', 'score': financial_score}
        else:
            risks['financial'] = {'level': 'low', 'score': financial_score}
        
        # Travel history risk
        travel_score = features_dict.get('travel_history_score', 50)
        if travel_score < 30:
            risks['travel_history'] = {'level': 'high', 'score': travel_score}
        elif travel_score < 60:
            risks['travel_history'] = {'level': 'medium', 'score': travel_score}
        else:
            risks['travel_history'] = {'level': 'low', 'score': travel_score}
        
        # Employment risk
        employment_score = features_dict.get('employment_score', 50)
        if employment_score < 40:
            risks['employment'] = {'level': 'high', 'score': employment_score}
        elif employment_score < 70:
            risks['employment'] = {'level': 'medium', 'score': employment_score}
        else:
            risks['employment'] = {'level': 'low', 'score': employment_score}
        
        # Home ties risk
        home_ties_score = features_dict.get('home_ties_score', 50)
        if home_ties_score < 35:
            risks['home_ties'] = {'level': 'high', 'score': home_ties_score}
        elif home_ties_score < 65:
            risks['home_ties'] = {'level': 'medium', 'score': home_ties_score}
        else:
            risks['home_ties'] = {'level': 'low', 'score': home_ties_score}
        
        # Documentation risk
        doc_score = features_dict.get('documentation_score', 50)
        if doc_score < 40:
            risks['documentation'] = {'level': 'high', 'score': doc_score}
        elif doc_score < 70:
            risks['documentation'] = {'level': 'medium', 'score': doc_score}
        else:
            risks['documentation'] = {'level': 'low', 'score': doc_score}
        
        # Previous rejections risk
        prev_rej = features_dict.get('previous_rejections', 0)
        if prev_rej >= 2:
            risks['immigration_history'] = {'level': 'critical', 'score': max(0, 100 - prev_rej * 30)}
        elif prev_rej == 1:
            risks['immigration_history'] = {'level': 'high', 'score': 60}
        else:
            risks['immigration_history'] = {'level': 'low', 'score': 100}
        
        # Country risk
        country_risk = features_dict.get('country_risk_score', 50)
        if country_risk < 40:
            risks['country_origin'] = {'level': 'high', 'score': country_risk}
        elif country_risk < 70:
            risks['country_origin'] = {'level': 'medium', 'score': country_risk}
        else:
            risks['country_origin'] = {'level': 'low', 'score': country_risk}
        
        return risks
    
    def generate_recommendations(self, risks, features_dict, embassy_req=None):
        """
        Generate personalized recommendations based on risk assessment
        """
        recommendations = []
        
        # Financial recommendations
        if risks.get('financial', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'financial',
                'priority': 'high',
                'text': 'Increase bank balance stability. Maintain consistent funds for at least 3-6 months.',
                'action_items': [
                    'Avoid large irregular deposits',
                    'Show steady income flow',
                    'Consider obtaining a sponsorship letter if possible'
                ]
            })
        elif risks.get('financial', {}).get('level') == 'medium':
            recommendations.append({
                'area': 'financial',
                'priority': 'medium',
                'text': 'Strengthen financial evidence. Add supplementary documents like fixed deposits or property papers.',
                'action_items': [
                    'Include tax returns',
                    'Add sponsor\'s income proof',
                    'Explain large transactions in a cover letter'
                ]
            })
        
        # Travel history recommendations
        if risks.get('travel_history', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'travel_history',
                'priority': 'high',
                'text': 'Limited or weak travel history detected. Consider building travel profile with easier destinations first.',
                'action_items': [
                    'Travel to countries with lower visa requirements (e.g., Southeast Asia, Turkey)',
                    'Maintain good immigration record',
                    'Provide strong ties to home country'
                ]
            })
        
        # Employment recommendations
        if risks.get('employment', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'employment',
                'priority': 'high',
                'text': 'Weak employment stability detected. Strengthen employment evidence.',
                'action_items': [
                    'Provide detailed employment verification letter',
                    'Include pay stubs for last 6 months',
                    'Add promotion letters or performance reviews'
                ]
            })
        
        # Home ties recommendations
        if risks.get('home_ties', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'home_ties',
                'priority': 'high',
                'text': 'Weak ties to home country. Embassy may suspect immigration intent.',
                'action_items': [
                    'Provide property ownership documents',
                    'Show family responsibilities (spouse, children, parents)',
                    'Include business registration if applicable',
                    'Draft a strong statement of purpose explaining return plans'
                ]
            })
        
        # Documentation recommendations
        if risks.get('documentation', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'documentation',
                'priority': 'critical',
                'text': 'Missing or poor quality documents detected. This is a major rejection cause.',
                'action_items': [
                    'Ensure all required documents are present',
                    'Get documents notarized where required',
                    'Provide certified English translations',
                    'Organize documents in embassy-specified order'
                ]
            })
        
        # Previous rejections
        if risks.get('immigration_history', {}).get('level') in ['critical', 'high']:
            recommendations.append({
                'area': 'immigration_history',
                'priority': 'high',
                'text': f'Previous visa rejection(s) detected. Need to address reasons for past refusals.',
                'action_items': [
                    'Obtain refusal letter and address each reason',
                    'Show significant improvement in profile since last application',
                    'Write a detailed cover letter explaining changes',
                    'Consider consulting an immigration lawyer'
                ]
            })
        
        # Country risk
        if risks.get('country_origin', {}).get('level') == 'high':
            recommendations.append({
                'area': 'country_origin',
                'priority': 'medium',
                'text': 'Your country of origin has higher scrutiny. Compensate with stronger documentation.',
                'action_items': [
                    'Provide extensive financial proofs',
                    'Show strong family and economic ties',
                    'Include a detailed travel itinerary',
                    'Consider applying through a recognized agency'
                ]
            })
        
        # SOP/Statement of Purpose recommendation (always provide if applicable)
        recommendations.append({
            'area': 'statement_of_purpose',
            'priority': 'medium',
            'text': 'Optimize your Statement of Purpose (SOP) to address visa officer concerns.',
            'action_items': [
                'Clearly state purpose of travel',
                'Explain post-visit plans and return commitment',
                'Connect your background to intended activities',
                'Avoid generic statements'
            ]
        })
        
        return recommendations
    
    def calculate_overall_risk_score(self, risks):
        """Calculate overall risk score (0-100, higher is better)"""
        scores = []
        weights = {
            'financial': 0.15,
            'travel_history': 0.12,
            'employment': 0.10,
            'home_ties': 0.13,
            'documentation': 0.18,
            'immigration_history': 0.10,
            'country_origin': 0.07
        }
        
        for risk_type, weight in weights.items():
            if risk_type in risks:
                scores.append(risks[risk_type]['score'] * weight)
        
        if not scores:
            return 70
        
        return round(sum(scores), 2)

risk_engine = RiskAssessmentEngine()