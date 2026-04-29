from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Dataset(models.Model):
    """Model to store uploaded CSV datasets."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets')
    file = models.FileField(upload_to='datasets/')
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    rows_count = models.IntegerField(default=0)
    is_processed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.filename} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"


class TrainingResult(models.Model):
    """Model to store ML model training results."""
    ATTACK_TYPES = [
        ('DDoS', 'DDoS'),
        ('BruteForce', 'Brute Force'),
        ('Phishing', 'Phishing'),
        ('Normal', 'Normal'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='training_results')
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='training_results')
    trained_at = models.DateTimeField(auto_now_add=True)
    
    # Model performance metrics
    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    
    # Model accuracy comparison (JSON field for storing all models' accuracies)
    models_accuracy = models.JSONField(default=dict)
    
    # Confusion matrix and metrics (JSON field)
    confusion_matrices = models.JSONField(default=dict)
    metrics_data = models.JSONField(default=dict)
    models_directory = models.CharField(max_length=500, null=True, blank=True)
    
    # Visualizations (store as image files)
    accuracy_chart = models.ImageField(upload_to='results/', null=True, blank=True)
    confusion_matrix_chart = models.ImageField(upload_to='results/', null=True, blank=True)
    attack_distribution_chart = models.ImageField(upload_to='results/', null=True, blank=True)
    
    class Meta:
        ordering = ['-trained_at']

    def __str__(self):
        return f"Training {self.trained_at.strftime('%Y-%m-%d %H:%M')} - Accuracy: {self.accuracy:.2%}"


class Prediction(models.Model):
    """Model to store attack predictions."""
    ATTACK_CHOICES = [
        ('DDoS', 'DDoS Attack'),
        ('BruteForce', 'Brute Force Attack'),
        ('Phishing', 'Phishing Attack'),
        ('Normal', 'Normal Traffic'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='predictions')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Input features
    protocol = models.CharField(max_length=20)
    packet_size = models.IntegerField()
    flow_duration = models.FloatField()
    failed_logins = models.IntegerField()
    connection_count = models.IntegerField()
    bytes_transferred = models.FloatField()
    is_encrypted = models.BooleanField()
    
    # Prediction result
    predicted_attack = models.CharField(max_length=20, choices=ATTACK_CHOICES)
    confidence = models.FloatField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.predicted_attack} - {self.created_at.strftime('%Y-%m-%d %H:%M')} ({self.confidence:.2%})"
