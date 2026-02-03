import xgboost as xgb
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class XGBoostPerformanceAnalyzer:
    def __init__(self):
        self.model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.1,
            objective='reg:squarederror',
            random_state=42
        )
        self.is_trained = False
        
    def create_training_data(self):
        """Create realistic demo training data"""
        np.random.seed(42)
        n_samples = 200
        
        # Features: [quiz_score, time_per_question, attempts, days_since_last_quiz, topic_difficulty]
        X = np.column_stack([
            np.random.uniform(40, 100, n_samples),  # Quiz scores (40-100%)
            np.random.uniform(10, 120, n_samples),  # Time per question (10-120 seconds)
            np.random.randint(1, 4, n_samples),     # Number of attempts (1-3)
            np.random.randint(0, 14, n_samples),    # Days since last quiz (0-14)
            np.random.choice([1, 2, 3], n_samples)  # Topic difficulty (1=easy, 3=hard)
        ])
        
        # Target: Next quiz score prediction
        y = (X[:, 0] * 0.6 +                           # Current score weight
             np.random.normal(0, 10, n_samples) +       # Random noise
             (5 - X[:, 1]/30) +                         # Time factor
             (100 - X[:, 2]*5))                         # Attempts factor
        
        # Clip between 0-100
        y = np.clip(y, 0, 100)
        
        return X, y
    
    def train_model(self):
        """Train the model on demo data"""
        try:
            X, y = self.create_training_data()
            self.model.fit(X, y)
            self.is_trained = True
            logger.info("✅ XGBoost model trained on demo data")
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise
        
    def predict_next_score(self, user_features: List[float]) -> Dict:
        """
        Predict user's next quiz score
        
        Args:
            user_features: [quiz_score, time_per_question, attempts, days_since_last, difficulty]
        
        Returns:
            Dict with prediction, confidence interval, and category
        """
        if not self.is_trained:
            self.train_model()
            
        # Ensure features are in correct order
        features = np.array(user_features).reshape(1, -1)
        prediction = self.model.predict(features)[0]
        
        return {
            'predicted_score': float(prediction),
            'confidence_interval': [float(prediction-8), float(prediction+8)],
            'performance_category': self._categorize_performance(prediction),
            'recommendation': self._get_recommendation(prediction)
        }
    
    def _categorize_performance(self, score: float) -> str:
        """Categorize performance based on score"""
        if score >= 85:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 55:
            return "Average"
        else:
            return "Needs Improvement"
    
    def _get_recommendation(self, score: float) -> str:
        """Get study recommendation based on predicted score"""
        if score >= 85:
            return "Great job! Consider advancing to more challenging topics."
        elif score >= 70:
            return "Good progress! Keep practicing to maintain consistency."
        elif score >= 55:
            return "Review the material and take practice quizzes."
        else:
            return "Consider revisiting the video and key concepts."
    
    def generate_histogram(self, user_scores: List[float], predicted_score: float) -> str:
        """
        Generate performance histogram visualization
        
        Args:
            user_scores: List of user's historical quiz scores
            predicted_score: Predicted next quiz score
            
        Returns:
            Base64 encoded PNG image
        """
        try:
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 7))
            
            # Generate sample performance data for comparison (all users)
            np.random.seed(42)
            all_users_scores = np.random.normal(70, 15, 1000)
            
            # Plot histogram of all users
            ax.hist(all_users_scores, bins=30, alpha=0.6, color='skyblue', 
                   edgecolor='black', label='All Users Performance', density=True)
            
            # Plot user's historical scores
            if user_scores and len(user_scores) > 0:
                current_score = user_scores[-1]
                ax.axvline(x=current_score, color='red', linestyle='--', 
                          linewidth=2.5, label=f'Your Current: {current_score:.1f}%')
                
                # Show improvement trend
                if len(user_scores) > 1:
                    avg_score = np.mean(user_scores)
                    ax.axvline(x=avg_score, color='orange', linestyle=':', 
                              linewidth=2, label=f'Your Average: {avg_score:.1f}%')
            
            # Add predicted score
            ax.axvline(x=predicted_score, color='green', linestyle='--', 
                      linewidth=2.5, label=f'Predicted Next: {predicted_score:.1f}%')
            
            # Add confidence interval shading
            ax.axvspan(predicted_score-8, predicted_score+8, alpha=0.2, 
                      color='green', label='Confidence Range')
            
            # Styling
            ax.set_xlabel('Quiz Score (%)', fontsize=12, fontweight='bold')
            ax.set_ylabel('Frequency Density', fontsize=12, fontweight='bold')
            ax.set_title('Performance Distribution & Prediction', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.legend(loc='upper left', fontsize=10)
            ax.grid(True, alpha=0.3, linestyle='--')
            ax.set_xlim(0, 100)
            
            # Add performance zones
            ax.axvspan(0, 55, alpha=0.1, color='red')
            ax.axvspan(55, 70, alpha=0.1, color='yellow')
            ax.axvspan(70, 85, alpha=0.1, color='lightgreen')
            ax.axvspan(85, 100, alpha=0.1, color='green')
            
            # Convert to base64
            buffer = BytesIO()
            plt.tight_layout()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
            plt.close(fig)
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Error generating histogram: {e}")
            raise
    
    def generate_progress_chart(self, quiz_history: List[Dict]) -> str:
        """
        Generate line chart showing quiz progress over time
        
        Args:
            quiz_history: List of quiz records with scores and dates
            
        Returns:
            Base64 encoded PNG image
        """
        try:
            if not quiz_history or len(quiz_history) < 2:
                return None
            
            # Extract data
            scores = [q['score'] for q in quiz_history]
            dates = list(range(1, len(scores) + 1))  # Quiz number
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Plot line chart
            ax.plot(dates, scores, marker='o', linewidth=2.5, 
                   markersize=8, color='#4CAF50', label='Your Scores')
            
            # Add trend line
            z = np.polyfit(dates, scores, 1)
            p = np.poly1d(z)
            ax.plot(dates, p(dates), linestyle='--', color='red', 
                   linewidth=2, alpha=0.7, label='Trend Line')
            
            # Add average line
            avg_score = np.mean(scores)
            ax.axhline(y=avg_score, color='orange', linestyle=':', 
                      linewidth=2, label=f'Average: {avg_score:.1f}%')
            
            # Add performance zones
            ax.axhspan(85, 100, alpha=0.1, color='green', label='Excellent')
            ax.axhspan(70, 85, alpha=0.1, color='lightgreen')
            ax.axhspan(55, 70, alpha=0.1, color='yellow')
            ax.axhspan(0, 55, alpha=0.1, color='red')
            
            # Styling
            ax.set_xlabel('Quiz Number', fontsize=12, fontweight='bold')
            ax.set_ylabel('Score (%)', fontsize=12, fontweight='bold')
            ax.set_title('Your Learning Progress Over Time', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.legend(loc='best', fontsize=10)
            ax.grid(True, alpha=0.3, linestyle='--')
            ax.set_ylim(0, 100)
            
            # Convert to base64
            buffer = BytesIO()
            plt.tight_layout()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
            plt.close(fig)
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Error generating progress chart: {e}")
            raise

# Global instance
analyzer = XGBoostPerformanceAnalyzer()
