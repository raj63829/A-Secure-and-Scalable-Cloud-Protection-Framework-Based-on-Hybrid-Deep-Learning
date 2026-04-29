"""
Model evaluation and visualization module.
"""
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import numpy as np
import json


class ModelEvaluator:
    """Evaluates model performance and generates metrics."""

    @staticmethod
    def evaluate_model(y_true, y_pred):
        """
        Evaluate a model's performance.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
        
        Returns:
            Dictionary with metrics
        """
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
            'f1': f1_score(y_true, y_pred, average='weighted', zero_division=0),
        }
        return metrics

    @staticmethod
    def get_confusion_matrix(y_true, y_pred):
        """
        Get confusion matrix.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
        
        Returns:
            Confusion matrix as nested list
        """
        cm = confusion_matrix(y_true, y_pred)
        return cm.tolist()

    @staticmethod
    def evaluate_all_models(models_dict, X_test, y_test, label_encoder=None):
        """
        Evaluate all trained models.
        
        Args:
            models_dict: Dictionary of trained models
            X_test: Test features
            y_test: Test labels
            label_encoder: LabelEncoder for target variable
        
        Returns:
            Dictionary with evaluation results for all models
        """
        results = {}
        models_accuracy = {}
        confusion_matrices = {}
        
        for model_name, model in models_dict.items():
            print(f"[v0] Evaluating {model_name}...")
            
            # Predictions
            y_pred = model.predict(X_test)
            
            # Metrics
            metrics = ModelEvaluator.evaluate_model(y_test, y_pred)
            results[model_name] = metrics
            
            # Store accuracy for comparison
            models_accuracy[model_name] = metrics['accuracy']
            
            # Confusion matrix
            cm = ModelEvaluator.get_confusion_matrix(y_test, y_pred)
            confusion_matrices[model_name] = cm
            
            print(f"[v0] {model_name}: Accuracy={metrics['accuracy']:.4f}, F1={metrics['f1']:.4f}")
        
        return {
            'results': results,
            'models_accuracy': models_accuracy,
            'confusion_matrices': confusion_matrices,
        }

    @staticmethod
    def get_class_distribution(y_true, label_encoder=None):
        """
        Get distribution of classes in the data.
        
        Args:
            y_true: True labels (encoded)
            label_encoder: LabelEncoder for decoding labels
        
        Returns:
            Dictionary with class counts
        """
        unique, counts = np.unique(y_true, return_counts=True)
        
        distribution = {}
        for label, count in zip(unique, counts):
            if label_encoder:
                class_name = label_encoder.inverse_transform([label])[0]
            else:
                class_name = str(label)
            distribution[class_name] = int(count)
        
        return distribution

    @staticmethod
    def get_model_comparison_data(models_accuracy):
        """
        Prepare data for model accuracy comparison chart.
        
        Args:
            models_accuracy: Dictionary with model accuracies
        
        Returns:
            Formatted data for charting
        """
        return {
            'models': list(models_accuracy.keys()),
            'accuracies': [round(acc * 100, 2) for acc in models_accuracy.values()],
        }

    @staticmethod
    def get_metrics_comparison(results):
        """
        Prepare data for metrics comparison chart.
        
        Args:
            results: Dictionary with model results
        
        Returns:
            Formatted data for charting
        """
        metrics_data = {
            'accuracy': {},
            'precision': {},
            'recall': {},
            'f1': {},
        }
        
        for model_name, metrics in results.items():
            metrics_data['accuracy'][model_name] = round(metrics['accuracy'] * 100, 2)
            metrics_data['precision'][model_name] = round(metrics['precision'] * 100, 2)
            metrics_data['recall'][model_name] = round(metrics['recall'] * 100, 2)
            metrics_data['f1'][model_name] = round(metrics['f1'] * 100, 2)
        
        return metrics_data
