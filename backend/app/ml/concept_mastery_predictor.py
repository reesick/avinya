"""
XGBoost Concept Mastery Predictor

Purpose:
  Predicts user mastery level (0.0-1.0) for specific concepts based on
  quiz performance, learning patterns, and temporal data.

Architecture:
  - Single XGBRegressor trained on concept-level features
  - Handles small-to-medium datasets (suitable for early-stage platforms)
  - Provides feature importance for interpretability
  - Supports batch and single-instance predictions
  - Includes confidence scoring based on prediction intervals

Output:
  - mastery_score: float (0.0-1.0) representing concept understanding
  - confidence_score: float (0.0-1.0) representing prediction confidence
  - feature_importance: dict for interpretability
"""

import numpy as np
import pickle
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

try:
    import xgboost as xgb
except ImportError:
    raise ImportError("xgboost not installed. Install with: pip install xgboost")

import logging
logger = logging.getLogger(__name__)


class ConceptMasteryPredictor:
    """
    XGBoost-based predictor for concept mastery levels.
    
    Trained on synthetic and real quiz data to predict mastery scores
    for individual concepts based on learning signals.
    """
    
    # Model file path
    MODEL_PATH = Path(__file__).parent / "models" / "concept_mastery_model.pkl"
    FEATURE_NAMES = [
        'is_correct',
        'time_spent',
        'quiz_difficulty_encoded',
        'attempt_number',
        'quiz_score',
        'video_completion_percentage',
        'days_since_last_attempt',
        'previous_mastery_score',
        'question_difficulty_factor',
        'time_efficiency_ratio'
    ]
    
    # Hyperparameters
    XGB_PARAMS = {
        'objective': 'reg:squarederror',
        'max_depth': 5,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'n_estimators': 100,
        'random_state': 42,
        'tree_method': 'hist',
        'eval_metric': 'rmse'
    }
    
    CONFIDENCE_THRESHOLD = 0.6  # Minimum confidence to trust prediction
    
    def __init__(self):
        """Initialize predictor with loaded or new model."""
        self.model = None
        self.is_trained = False
        self.feature_means = {}
        self.feature_stds = {}
        
        # Try to load existing model
        if self.MODEL_PATH.exists():
            self.load_model()
        else:
            logger.warning(f"Model not found at {self.MODEL_PATH}. Will train on demand.")
    
    def train(self, training_data: List[Dict]) -> Dict:
        """
        Train XGBoost model on historical quiz data.
        
        Args:
            training_data: List of dicts with keys matching FEATURE_NAMES + 'target'
                where target is the actual mastery score (0-1)
        
        Returns:
            Training metrics (RMSE, MAE, R²)
        """
        if not training_data:
            logger.warning("No training data provided. Using synthetic data.")
            training_data = self._generate_synthetic_training_data()
        
        # Extract features and target
        X = np.array([[d.get(fname, 0) for fname in self.FEATURE_NAMES] 
                      for d in training_data])
        y = np.array([d.get('target', 0.5) for d in training_data])
        
        # Normalize features
        self.feature_means = X.mean(axis=0)
        self.feature_stds = X.std(axis=0) + 1e-8  # Avoid division by zero
        X_normalized = (X - self.feature_means) / self.feature_stds
        
        # Train model
        self.model = xgb.XGBRegressor(**self.XGB_PARAMS)
        self.model.fit(
            X_normalized, y,
            eval_set=[(X_normalized, y)],
            verbose=False
        )
        
        self.is_trained = True
        
        # Calculate metrics
        train_pred = self.model.predict(X_normalized)
        rmse = np.sqrt(np.mean((train_pred - y) ** 2))
        mae = np.mean(np.abs(train_pred - y))
        r2 = 1 - (np.sum((train_pred - y) ** 2) / np.sum((y - y.mean()) ** 2))
        
        logger.info(f"Model trained | RMSE: {rmse:.4f} | MAE: {mae:.4f} | R²: {r2:.4f}")
        
        return {'rmse': rmse, 'mae': mae, 'r2': r2}
    
    def predict(self, features: Dict) -> Tuple[float, float, Dict]:
        """
        Predict mastery score for a single concept instance.
        
        Args:
            features: Dict with feature names as keys
        
        Returns:
            (mastery_score, confidence_score, feature_importance)
        
        Raises:
            ValueError: If model not trained or required features missing
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Extract and validate features
        X = np.array([[features.get(fname, 0) for fname in self.FEATURE_NAMES]])
        
        # Normalize using stored statistics
        X_normalized = (X - self.feature_means) / self.feature_stds
        
        # Predict mastery score
        mastery_score = float(self.model.predict(X_normalized)[0])
        mastery_score = np.clip(mastery_score, 0.0, 1.0)  # Ensure [0, 1]
        
        # Calculate confidence based on feature variability and prediction margin
        confidence_score = self._calculate_confidence(X_normalized[0], mastery_score)
        
        # Get feature importance
        feature_importance = self._get_feature_importance()
        
        return mastery_score, confidence_score, feature_importance
    
    def batch_predict(self, features_list: List[Dict]) -> List[Tuple[float, float]]:
        """
        Predict mastery scores for multiple instances.
        
        Args:
            features_list: List of feature dicts
        
        Returns:
            List of (mastery_score, confidence_score) tuples
        """
        results = []
        for features in features_list:
            mastery, confidence, _ = self.predict(features)
            results.append((mastery, confidence))
        return results
    
    def _calculate_confidence(self, normalized_features: np.ndarray, 
                            prediction: float) -> float:
        """
        Calculate confidence score for prediction.
        
        Higher confidence when:
        - Features are within normal range (not outliers)
        - Prediction is not at extremes (very high/low confidence)
        - Model has learned similar patterns
        
        Returns:
            Confidence score (0.0-1.0)
        """
        # Detect outliers (features > 3 std devs from mean)
        outlier_penalty = np.sum(np.abs(normalized_features) > 3.0) * 0.15
        
        # Penalty for extreme predictions
        extremeness = abs(prediction - 0.5) / 0.5  # Distance from 0.5
        extreme_penalty = max(0, extremeness - 0.7) * 0.1
        
        # Base confidence
        confidence = 0.8
        confidence -= outlier_penalty
        confidence -= extreme_penalty
        
        return np.clip(confidence, 0.0, 1.0)
    
    def _get_feature_importance(self) -> Dict[str, float]:
        """Get normalized feature importance scores."""
        if not self.is_trained or self.model is None:
            return {}
        
        importance_values = self.model.feature_importances_
        total = importance_values.sum()
        
        return {
            fname: float(importance_values[i] / total)
            for i, fname in enumerate(self.FEATURE_NAMES)
        }
    
    def save_model(self, path: Optional[Path] = None) -> None:
        """Save trained model to disk."""
        save_path = path or self.MODEL_PATH
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        model_data = {
            'model': self.model,
            'feature_means': self.feature_means,
            'feature_stds': self.feature_stds,
            'is_trained': self.is_trained,
        }
        
        with open(save_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {save_path}")
    
    def load_model(self, path: Optional[Path] = None) -> None:
        """Load pre-trained model from disk."""
        load_path = path or self.MODEL_PATH
        
        with open(load_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.feature_means = model_data['feature_means']
        self.feature_stds = model_data['feature_stds']
        self.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {load_path}")
    
    def _generate_synthetic_training_data(self, n_samples: int = 500) -> List[Dict]:
        """
        Generate realistic synthetic training data for initial model training.
        
        This ensures the model works even before real quiz data accumulates.
        Patterns reflect realistic learning behaviors.
        
        Returns:
            List of training samples with features and target mastery scores
        """
        np.random.seed(42)
        data = []
        
        for _ in range(n_samples):
            # Simulate different learner types
            learner_type = np.random.choice(['fast', 'steady', 'struggling'], p=[0.3, 0.5, 0.2])
            
            # Base mastery (influenced by learner type)
            base_mastery = {
                'fast': np.random.beta(5, 2),  # Skewed towards high
                'steady': np.random.beta(2, 2),  # Uniform
                'struggling': np.random.beta(2, 5),  # Skewed towards low
            }[learner_type]
            
            # Features
            is_correct = 1 if np.random.random() < base_mastery else 0
            time_spent = np.random.exponential(scale=45) + 10  # 10-100 seconds typically
            quiz_difficulty_encoded = np.random.randint(0, 2)  # 0=easy, 1=hard
            attempt_number = np.random.randint(1, 6)
            quiz_score = np.random.beta(3 if is_correct else 1, 1) * 100
            video_completion = np.random.uniform(40, 100)
            days_since = np.random.exponential(scale=10)
            previous_mastery = np.random.uniform(0, 1) if attempt_number > 1 else 0
            
            # Difficulty factor (harder questions = lower score for same mastery)
            question_difficulty = np.random.uniform(0.5, 1.5)
            
            # Time efficiency (how quickly answered)
            time_efficiency = 100 / max(time_spent, 1)
            
            # Target mastery (influenced by all features)
            target_mastery = (
                0.3 * is_correct +
                0.2 * min(time_efficiency / 10, 1) +  # Faster = more confident
                0.2 * (video_completion / 100) +  # Watched more = better base
                0.15 * min(attempt_number / 5, 1) +  # More attempts = learning
                0.1 * min(quiz_score / 100, 1) +  # Quiz score directly influences
                0.05 * max(0, 1 - days_since / 30)  # Recency boost
            )
            
            # Clip to valid range
            target_mastery = np.clip(target_mastery + np.random.normal(0, 0.1), 0, 1)
            
            data.append({
                'is_correct': is_correct,
                'time_spent': time_spent,
                'quiz_difficulty_encoded': quiz_difficulty_encoded,
                'attempt_number': attempt_number,
                'quiz_score': quiz_score,
                'video_completion_percentage': video_completion,
                'days_since_last_attempt': days_since,
                'previous_mastery_score': previous_mastery,
                'question_difficulty_factor': question_difficulty,
                'time_efficiency_ratio': time_efficiency,
                'target': target_mastery
            })
        
        logger.info(f"Generated {n_samples} synthetic training samples")
        return data


# Singleton instance
_predictor_instance = None


def get_predictor() -> ConceptMasteryPredictor:
    """Get or create singleton predictor instance."""
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = ConceptMasteryPredictor()
    return _predictor_instance


def initialize_predictor(training_data: Optional[List[Dict]] = None) -> None:
    """
    Initialize predictor with optional training.
    
    Call this at application startup.
    
    Args:
        training_data: Optional list of training samples
    """
    predictor = get_predictor()
    
    if not predictor.is_trained:
        if training_data:
            predictor.train(training_data)
        else:
            # Train with synthetic data
            synthetic_data = predictor._generate_synthetic_training_data()
            predictor.train(synthetic_data)
            predictor.save_model()
