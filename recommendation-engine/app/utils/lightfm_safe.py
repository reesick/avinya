"""
Safe wrapper for LightFM on Windows
"""
import warnings

class LightFMSafe:
    """Safe LightFM wrapper that handles Windows compatibility"""
    
    @staticmethod
    def get_model():
        """Get a LightFM model with safe settings for Windows"""
        try:
            from lightfm import LightFM
            
            # Suppress OpenMP warning
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                
                # Create model with safe settings
                model = LightFM(
                    no_components=10,
                    loss='warp',
                    learning_rate=0.05,
                    random_state=42
                )
                
            return model
            
        except ImportError:
            return None
    
    @staticmethod
    def train_safe(model, interactions, item_features=None, epochs=10):
        """
        Safe training with single thread for Windows
        Returns: (success, model)
        """
        try:
            model.fit(
                interactions,
                item_features=item_features,
                epochs=epochs,
                num_threads=1,  # CRITICAL: Single thread for Windows
                verbose=False
            )
            return True, model
        except Exception as e:
            print(f"LightFM training failed: {e}")
            return False, None
    
    @staticmethod
    def predict_safe(model, user_ids, item_ids, item_features=None):
        """Safe prediction with single thread"""
        try:
            predictions = model.predict(
                user_ids,
                item_ids,
                item_features=item_features,
                num_threads=1  # Single thread
            )
            return predictions
        except Exception as e:
            print(f"LightFM prediction failed: {e}")
            return None