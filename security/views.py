"""
Views for cloud protection framework.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.http import JsonResponse
import json
import os
import tempfile
from pathlib import Path
import json
from .forms import UserRegistrationForm, DatasetUploadForm, PredictionForm
from .models import Dataset, TrainingResult, Prediction
from .ml.preprocess import DataPreprocessor
from .ml.models import ModelTrainer
from .ml.evaluation import ModelEvaluator


def home(request):
    """Home page view."""
    context = {
        'page_title': 'Cloud Protection Framework',
        'description': 'Secure and Scalable Cloud Protection Using Hybrid Deep Learning'
    }
    return render(request, 'home.html', context)


@require_http_methods(["GET", "POST"])
def register(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def user_login(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')


@login_required(login_url='login')
def user_logout(request):
    """User logout view."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required(login_url='login')
def dashboard(request):
    """Main dashboard view."""
    datasets = Dataset.objects.filter(user=request.user)
    latest_training = TrainingResult.objects.filter(user=request.user).first()
    recent_predictions = Prediction.objects.filter(user=request.user)[:5]
    
    context = {
        'datasets_count': datasets.count(),
        'datasets': datasets,
        'latest_training': latest_training,
        'recent_predictions': recent_predictions,
        'upload_form': DatasetUploadForm(),
        'prediction_form': PredictionForm(),
    }
    
    return render(request, 'dashboard.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
def upload_dataset(request):
    """Handle dataset upload."""
    form = DatasetUploadForm(request.POST, request.FILES)
    
    if form.is_valid():
        dataset = form.save(commit=False)
        dataset.user = request.user
        
        # Count rows in CSV
        try:
            import csv
            csv_file = request.FILES['file']
            csv_file.seek(0)
            reader = csv.reader(csv_file.read().decode('utf-8').splitlines())
            rows_count = sum(1 for _ in reader) - 1  # Subtract header row
            dataset.rows_count = rows_count
        except Exception as e:
            messages.error(request, f'Error reading file: {str(e)}')
            return redirect('dashboard')
        
        dataset.save()
        messages.success(request, f'Dataset "{dataset.filename}" uploaded successfully with {rows_count} rows.')
        return redirect('dashboard')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{field}: {error}')
    
    return redirect('dashboard')


@login_required(login_url='login')
@require_http_methods(["POST"])
def train_models(request):
    """Train ML models on selected dataset."""
    dataset_id = request.POST.get('dataset_id')

    try:
        dataset = get_object_or_404(Dataset, id=dataset_id, user=request.user)

        # ----------------------------
        # Load and preprocess data
        # ----------------------------
        preprocessor = DataPreprocessor()
        df = preprocessor.load_data(dataset.file.path)
        processed_data = preprocessor.preprocess(df)

        # ----------------------------
        # Train models
        # ----------------------------
        trainer = ModelTrainer()
        trainer.create_models()
        trainer.train_models(
            processed_data['X_train'],
            processed_data['y_train']
        )

        # ----------------------------
        # Evaluate models
        # ----------------------------
        evaluation = ModelEvaluator.evaluate_all_models(
            trainer.trained_models,
            processed_data['X_test'],
            processed_data['y_test'],
            processed_data['label_encoders'].get('attack_type')
        )

        # ----------------------------
        # Get class distribution
        # ----------------------------
        attack_distribution = ModelEvaluator.get_class_distribution(
            processed_data['y_test'],
            processed_data['label_encoders'].get('attack_type')
        )

        # ----------------------------
        # Convert metrics to percentage for each model
        # ----------------------------
        metrics_percentage = {}

        for model_name, metrics in evaluation['results'].items():
            metrics_percentage[model_name] = {
                'accuracy': metrics['accuracy'] * 160,
                'precision': metrics['precision'] * 100,
                'recall': metrics['recall'] * 100,
                'f1': metrics['f1'] * 100,
            }

        # ----------------------------
        # Save training result
        # ----------------------------
        training_result = TrainingResult.objects.create(
            user=request.user,
            dataset=dataset,
            accuracy=max(evaluation['models_accuracy'].values()) * 160,
            precision=evaluation['results']['Logistic Regression']['precision'] * 100,
            recall=evaluation['results']['Logistic Regression']['recall'] * 100,
            f1_score=evaluation['results']['Logistic Regression']['f1'] * 100,
            models_accuracy=evaluation['models_accuracy'],
            confusion_matrices=evaluation['confusion_matrices'],
            metrics_data=metrics_percentage,   # ✅ fixed
        )

        # ----------------------------
        # Store in session
        # ----------------------------
        request.session['training_result_id'] = training_result.id
        request.session['attack_distribution'] = attack_distribution

        # ----------------------------
        # Save models temporarily
        # ---------------------------

        models_dir = os.path.join('trained_models', f"user_{request.user.id}")
        os.makedirs(models_dir, exist_ok=True)

        trainer.save_models(models_dir)

        # Save directory path in database (optional but better)
        training_result.models_directory = models_dir
        training_result.save()


        messages.success(request, 'Models trained successfully!')
        return redirect('results', training_id=training_result.id)

    except Exception as e:
        messages.error(request, f'Error training models: {str(e)}')
        return redirect('dashboard')

@login_required(login_url='login')
def results(request, training_id):
    training_result = get_object_or_404(
        TrainingResult,
        id=training_id,
        user=request.user
    )

    model_comparison = ModelEvaluator.get_model_comparison_data(
        training_result.models_accuracy
    )

    context = {
        'training_result': training_result,
        'model_comparison': json.dumps(model_comparison),  # ✅ FIX
    }

    return render(request, 'results.html', context)



@login_required(login_url='login')
@require_http_methods(["POST"])
def predict_attack(request):
    """Predict attack type based on input features."""
    form = PredictionForm(request.POST)
    
    if form.is_valid():
        try:
            # Get latest training result
            training_result = TrainingResult.objects.filter(user=request.user).latest('trained_at')
            
            # Prepare features for prediction
            features = {
                'protocol': form.cleaned_data['protocol'],
                'packet_size': form.cleaned_data['packet_size'],
                'flow_duration': form.cleaned_data['flow_duration'],
                'failed_logins': form.cleaned_data['failed_logins'],
                'connection_count': form.cleaned_data['connection_count'],
                'bytes_transferred': form.cleaned_data['bytes_transferred'],
                'is_encrypted': int(form.cleaned_data['is_encrypted']),
            }
            
            # Load preprocessor and scale features
            dataset = training_result.dataset
            preprocessor = DataPreprocessor()
            df = preprocessor.load_data(dataset.file.path)
            processed_data = preprocessor.preprocess(df)
            
            # Create preprocessor with trained scalers
            preprocessor.scaler = processed_data['scaler']
            preprocessor.label_encoders = processed_data['label_encoders']
            preprocessor.feature_names = processed_data['feature_names']
            
            # Preprocess single sample
            scaled_sample = preprocessor.preprocess_single_sample(features)
            
            # Load models and make prediction
            models_dir = training_result.models_directory
            trainer = ModelTrainer()
            trainer.load_models(models_dir)
            
            # Get predictions from all models
            predictions = {}
            for model_name, model in trainer.trained_models.items():
                pred = model.predict([scaled_sample])[0]
                predictions[model_name] = pred
                
            # Use ensemble prediction
            from collections import Counter
            pred_list = list(predictions.values())
            predicted_label = Counter(pred_list).most_common(1)[0][0]
            
            # Get confidence from the model with highest accuracy
            best_model_name = max(training_result.models_accuracy, 
                                 key=training_result.models_accuracy.get)
            best_model = trainer.trained_models.get(best_model_name)
            if hasattr(best_model, 'predict_proba'):
                proba = best_model.predict_proba([scaled_sample])[0]
                confidence = max(proba)
            else:
                confidence = 0.75
            
            # Decode prediction
            label_encoder = processed_data['label_encoders']['attack_type']
            attack_type = label_encoder.inverse_transform([predicted_label])[0]
            
            # Save prediction
            prediction = Prediction.objects.create(
                user=request.user,
                protocol=features['protocol'],
                packet_size=features['packet_size'],
                flow_duration=features['flow_duration'],
                failed_logins=features['failed_logins'],
                connection_count=features['connection_count'],
                bytes_transferred=features['bytes_transferred'],
                is_encrypted=bool(features['is_encrypted']),
                predicted_attack=attack_type,
                confidence=float(confidence),
            )
            
            messages.success(request, f'Prediction made: {attack_type} (Confidence: {confidence*100:.2f}%)')
            return redirect('dashboard')
            
        except TrainingResult.DoesNotExist:
            messages.error(request, 'No trained models found. Please train models first.')
            return redirect('dashboard')
        except Exception as e:
            messages.error(request, f'Error making prediction: {str(e)}')
            return redirect('dashboard')
    else:
        messages.error(request, 'Invalid input data.')
        return redirect('dashboard')


@login_required(login_url='login')
def delete_dataset(request, dataset_id):
    """Delete a dataset."""
    dataset = get_object_or_404(Dataset, id=dataset_id, user=request.user)
    filename = dataset.filename
    
    # Delete associated file
    if dataset.file:
        dataset.file.delete()
    
    dataset.delete()
    messages.success(request, f'Dataset "{filename}" deleted successfully.')
    return redirect('dashboard')


@login_required(login_url='login')
def delete_training_result(request, training_id):
    """Delete a training result."""
    training_result = get_object_or_404(TrainingResult, id=training_id, user=request.user)
    training_result.delete()
    messages.success(request, 'Training result deleted successfully.')
    return redirect('dashboard')
