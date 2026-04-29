# Generated migration for initial setup

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Dataset',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('file', models.FileField(upload_to='datasets/')),
                ('filename', models.CharField(max_length=255)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('rows_count', models.IntegerField(default=0)),
                ('is_processed', models.BooleanField(default=False)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='datasets', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-uploaded_at'],
            },
        ),
        migrations.CreateModel(
            name='TrainingResult',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('trained_at', models.DateTimeField(auto_now_add=True)),
                ('accuracy', models.FloatField(default=0.0)),
                ('precision', models.FloatField(default=0.0)),
                ('recall', models.FloatField(default=0.0)),
                ('f1_score', models.FloatField(default=0.0)),
                ('models_accuracy', models.JSONField(default=dict)),
                ('confusion_matrices', models.JSONField(default=dict)),
                ('metrics_data', models.JSONField(default=dict)),
                ('accuracy_chart', models.ImageField(blank=True, null=True, upload_to='results/')),
                ('confusion_matrix_chart', models.ImageField(blank=True, null=True, upload_to='results/')),
                ('attack_distribution_chart', models.ImageField(blank=True, null=True, upload_to='results/')),
                ('dataset', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='training_results', to='security.dataset')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='training_results', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-trained_at'],
            },
        ),
        migrations.CreateModel(
            name='Prediction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('protocol', models.CharField(max_length=20)),
                ('packet_size', models.IntegerField()),
                ('flow_duration', models.FloatField()),
                ('failed_logins', models.IntegerField()),
                ('connection_count', models.IntegerField()),
                ('bytes_transferred', models.FloatField()),
                ('is_encrypted', models.BooleanField()),
                ('predicted_attack', models.CharField(choices=[('DDoS', 'DDoS Attack'), ('BruteForce', 'Brute Force Attack'), ('Phishing', 'Phishing Attack'), ('Normal', 'Normal Traffic')], max_length=20)),
                ('confidence', models.FloatField()),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='predictions', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
