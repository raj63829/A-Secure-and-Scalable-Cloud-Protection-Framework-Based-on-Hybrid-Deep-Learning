"""
ML Models for attack detection using hybrid deep learning.
"""
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
import joblib
import os


class ModelTrainer:
    """Trains and manages multiple ML models."""

    def __init__(self):
        self.models = {}
        self.trained_models = {}

    def create_models(self):
        """Initialize all models."""
        self.models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            'SVM': SVC(kernel='rbf', probability=True, random_state=42),
            'KNN': KNeighborsClassifier(n_neighbors=5, n_jobs=-1),
        }
        return self.models

    def train_models(self, X_train, y_train):
        """
        Train all models on the provided training data.
        
        Args:
            X_train: Training features (numpy array)
            y_train: Training labels (numpy array)
        
        Returns:
            Dictionary with trained models
        """
        print("[v0] Starting model training...")
        
        if not self.models:
            self.create_models()
        
        for model_name, model in self.models.items():
            print(f"[v0] Training {model_name}...")
            model.fit(X_train, y_train)
            self.trained_models[model_name] = model
            print(f"[v0] {model_name} trained successfully")
        
        return self.trained_models

    def predict(self, model_name, X):
        """
        Make predictions using a specific model.
        
        Args:
            model_name: Name of the model to use
            X: Features to predict on
        
        Returns:
            Predictions
        """
        if model_name not in self.trained_models:
            raise ValueError(f"Model '{model_name}' not trained yet")
        
        return self.trained_models[model_name].predict(X)

    def predict_proba(self, model_name, X):
        """
        Get prediction probabilities from a model.
        
        Args:
            model_name: Name of the model
            X: Features
        
        Returns:
            Prediction probabilities
        """
        if model_name not in self.trained_models:
            raise ValueError(f"Model '{model_name}' not trained yet")
        
        model = self.trained_models[model_name]
        if hasattr(model, 'predict_proba'):
            return model.predict_proba(X)
        else:
            # For SVM or other models without predict_proba
            return model.decision_function(X)

    def save_models(self, directory):
        """Save trained models to disk."""
        if not os.path.exists(directory):
            os.makedirs(directory)
        
        for model_name, model in self.trained_models.items():
            filepath = os.path.join(directory, f"{model_name.replace(' ', '_')}.pkl")
            joblib.dump(model, filepath)
            print(f"[v0] Saved {model_name} to {filepath}")

    def load_models(self, directory):
        """Load trained models from disk."""
        self.trained_models = {}
        
        for filename in os.listdir(directory):
            if filename.endswith('.pkl'):
                filepath = os.path.join(directory, filename)
                model_name = filename.replace('.pkl', '').replace('_', ' ')
                model = joblib.load(filepath)
                self.trained_models[model_name] = model
                print(f"[v0] Loaded {model_name} from {filepath}")
        
        return self.trained_models

    def ensemble_predict(self, X, weights=None):
        """
        Make ensemble predictions combining all trained models.
        
        Args:
            X: Features
            weights: Dictionary of model weights (default: equal weights)
        
        Returns:
            Ensemble predictions
        """
        if not self.trained_models:
            raise ValueError("No trained models available")
        
        predictions = {}
        for model_name, model in self.trained_models.items():
            predictions[model_name] = model.predict(X)
        
        # Convert to array for voting
        prediction_array = list(predictions.values())
        
        # Simple majority voting
        ensemble_pred = []
        for i in range(len(X)):
            votes = [pred[i] for pred in prediction_array]
            # Get the most common prediction
            from collections import Counter
            most_common = Counter(votes).most_common(1)[0][0]
            ensemble_pred.append(most_common)
        
        return ensemble_pred
