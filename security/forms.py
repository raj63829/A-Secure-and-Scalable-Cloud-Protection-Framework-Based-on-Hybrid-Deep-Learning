"""
Forms for user authentication and data input.
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Dataset, Prediction


class UserRegistrationForm(UserCreationForm):
    """Form for user registration."""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


class DatasetUploadForm(forms.ModelForm):
    """Form for uploading CSV datasets."""
    
    class Meta:
        model = Dataset
        fields = ['file', 'filename']
        widgets = {
            'file': forms.FileInput(attrs={
                'accept': '.csv',
                'class': 'form-control',
            }),
            'filename': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter dataset name',
            }),
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if not file.name.endswith('.csv'):
                raise forms.ValidationError('Only CSV files are allowed.')
            if file.size > 10 * 1024 * 1024:  # 10MB limit
                raise forms.ValidationError('File size cannot exceed 10MB.')
        return file


class PredictionForm(forms.ModelForm):
    """Form for attack prediction input."""
    
    PROTOCOL_CHOICES = [
        ('TCP', 'TCP'),
        ('UDP', 'UDP'),
        ('ICMP', 'ICMP'),
        ('HTTP', 'HTTP'),
        ('HTTPS', 'HTTPS'),
    ]
    
    protocol = forms.ChoiceField(choices=PROTOCOL_CHOICES, widget=forms.Select(attrs={
        'class': 'form-control',
    }))
    
    packet_size = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Packet size (bytes)',
        'min': '0',
    }))
    
    flow_duration = forms.FloatField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Flow duration (seconds)',
        'min': '0',
    }))
    
    failed_logins = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Number of failed login attempts',
        'min': '0',
    }))
    
    connection_count = forms.IntegerField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Connection count',
        'min': '0',
    }))
    
    bytes_transferred = forms.FloatField(widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Bytes transferred',
        'min': '0',
    }))
    
    is_encrypted = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={
        'class': 'form-check-input',
    }))

    class Meta:
        model = Prediction
        fields = ['protocol', 'packet_size', 'flow_duration', 'failed_logins', 
                  'connection_count', 'bytes_transferred', 'is_encrypted']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the user field if it's auto-populated
        if 'user' in self.fields:
            del self.fields['user']
