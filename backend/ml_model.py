import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os

class VisaApprovalPredictor:
    """Machine Learning model to predict visa approval probability"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'financial_score', 'travel_history_score', 'employment_score',
            'home_ties_score', 'documentation_score', 'age_score',
            'previous_rejections', 'country_risk_score', 'english_proficiency',
            'income_to_requirement_ratio', 'sponsorship_strength'
        ]
        self._train_model()
    
    def _generate_synthetic_data(self, n_samples=2000):
        """Generate realistic synthetic visa application data"""
        np.random.seed(42)
        
        data = {
            'financial_score': np.random.uniform(0, 100, n_samples),
            'travel_history_score': np.random.uniform(0, 100, n_samples),
            'employment_score': np.random.uniform(0, 100, n_samples),
            'home_ties_score': np.random.uniform(0, 100, n_samples),
            'documentation_score': np.random.uniform(0, 100, n_samples),
            'age_score': np.random.uniform(0, 100, n_samples),
            'previous_rejections': np.random.choice([0, 1, 2, 3], n_samples, p=[0.7, 0.2, 0.07, 0.03]),
            'country_risk_score': np.random.uniform(0, 100, n_samples),
            'english_proficiency': np.random.uniform(0, 100, n_samples),
            'income_to_requirement_ratio': np.random.uniform(0, 3, n_samples),
            'sponsorship_strength': np.random.uniform(0, 100, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Define approval logic (simplified but realistic)
        # Higher scores increase approval probability
        weighted_score = (
            df['financial_score'] * 0.15 +
            df['travel_history_score'] * 0.12 +
            df['employment_score'] * 0.10 +
            df['home_ties_score'] * 0.13 +
            df['documentation_score'] * 0.18 +
            df['age_score'] * 0.05 +
            (100 - df['previous_rejections'] * 25) * 0.10 +
            df['country_risk_score'] * 0.07 +
            df['english_proficiency'] * 0.08 +
            df['income_to_requirement_ratio'] * 20 * 0.02 +
            df['sponsorship_strength'] * 0.05
        )
        
        # Add noise and convert to probability
        noise = np.random.normal(0, 8, n_samples)
        final_score = weighted_score + noise
        prob_approval = 1 / (1 + np.exp(-(final_score - 50) / 15))
        
        # Binary outcome
        approval = (prob_approval > 0.5).astype(int)
        
        return df, approval
    
    def _train_model(self):
        """Train Random Forest classifier on synthetic data"""
        X, y = self._generate_synthetic_data()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.model.fit(X_scaled, y)
        
        # Store feature importance for recommendations
        self.feature_importance = dict(zip(self.feature_names, self.model.feature_importances_))
        
    def predict_probability(self, features_dict):
        """
        Predict visa approval probability
        
        Args:
            features_dict: Dictionary with feature names as keys
        
        Returns:
            probability (float between 0 and 1)
        """
        if self.model is None:
            raise ValueError("Model not trained")
        
        # Create feature vector in correct order
        feature_vector = np.array([[features_dict[name] for name in self.feature_names]])
        
        # Scale features
        feature_scaled = self.scaler.transform(feature_vector)
        
        # Get probability of approval (class 1)
        prob = self.model.predict_proba(feature_scaled)[0][1]
        
        return round(prob * 100, 2)  # Return as percentage
    
    def get_feature_importance(self):
        """Return feature importance for explanation"""
        return self.feature_importance

# Global predictor instance
predictor = VisaApprovalPredictor()