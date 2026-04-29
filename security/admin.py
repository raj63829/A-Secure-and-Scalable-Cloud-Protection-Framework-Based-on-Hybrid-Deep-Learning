"""
Django admin configuration for security app.
"""
from django.contrib import admin
from .models import Dataset, TrainingResult, Prediction


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('filename', 'user', 'uploaded_at', 'rows_count', 'is_processed')
    list_filter = ('uploaded_at', 'is_processed')
    search_fields = ('filename', 'user__username')
    readonly_fields = ('uploaded_at',)


@admin.register(TrainingResult)
class TrainingResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'dataset', 'trained_at', 'accuracy', 'f1_score')
    list_filter = ('trained_at', 'accuracy')
    search_fields = ('user__username', 'dataset__filename')
    readonly_fields = ('trained_at',)


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'predicted_attack', 'confidence')
    list_filter = ('created_at', 'predicted_attack')
    search_fields = ('user__username', 'predicted_attack')
    readonly_fields = ('created_at',)
