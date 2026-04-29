"""
URL configuration for security app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload-dataset/', views.upload_dataset, name='upload_dataset'),
    path('train-models/', views.train_models, name='train_models'),
    path('results/<int:training_id>/', views.results, name='results'),
    path('predict/', views.predict_attack, name='predict'),
    path('delete-dataset/<int:dataset_id>/', views.delete_dataset, name='delete_dataset'),
    path('delete-training/<int:training_id>/', views.delete_training_result, name='delete_training'),
]
