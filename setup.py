"""
Setup script for Cloud Protection Framework
Automates initial setup including migrations and creating a demo user
"""

import os
import sys
import django
from pathlib import Path

# Add the project directory to the path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cloud_protection.settings')
django.setup()

from django.contrib.auth.models import User
from django.core.management import call_command


def run_migrations():
    """Run all database migrations."""
    print("=" * 60)
    print("Running migrations...")
    print("=" * 60)
    try:
        call_command('migrate', verbosity=1)
        print("✓ Migrations completed successfully")
    except Exception as e:
        print(f"✗ Error running migrations: {e}")
        return False
    return True


def create_demo_user():
    """Create a demo user for testing."""
    print("\n" + "=" * 60)
    print("Creating demo user...")
    print("=" * 60)
    
    username = 'demo'
    email = 'demo@example.com'
    password = 'demo12345'
    
    if User.objects.filter(username=username).exists():
        print(f"✓ Demo user '{username}' already exists")
        return True
    
    try:
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name='Demo',
            last_name='User'
        )
        print(f"✓ Demo user created successfully")
        print(f"  Username: {username}")
        print(f"  Password: {password}")
        print(f"  Email: {email}")
        return True
    except Exception as e:
        print(f"✗ Error creating demo user: {e}")
        return False


def create_sample_dataset():
    """Create a sample CSV dataset for testing."""
    print("\n" + "=" * 60)
    print("Creating sample dataset...")
    print("=" * 60)
    
    media_path = BASE_DIR / 'media' / 'datasets'
    media_path.mkdir(parents=True, exist_ok=True)
    
    sample_csv = media_path / 'sample_network_data.csv'
    
    # Check if sample already exists
    if sample_csv.exists():
        print(f"✓ Sample dataset already exists at {sample_csv}")
        return True
    
    try:
        import csv
        import random
        from datetime import datetime, timedelta
        
        # Generate sample data
        rows = []
        protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS']
        attack_types = ['Normal', 'DDoS', 'BruteForce', 'Phishing']
        
        base_time = datetime(2024, 1, 15, 10, 0, 0)
        
        for i in range(100):
            timestamp = base_time + timedelta(seconds=i*30)
            attack_type = random.choices(
                attack_types,
                weights=[60, 20, 10, 10]
            )[0]
            
            # Generate features based on attack type
            if attack_type == 'DDoS':
                packet_size = random.randint(256, 512)
                flow_duration = random.uniform(0.1, 1.0)
                connection_count = random.randint(100, 1000)
                bytes_transferred = random.randint(100000, 10000000)
                failed_logins = 0
            elif attack_type == 'BruteForce':
                packet_size = random.randint(512, 1024)
                flow_duration = random.uniform(5, 60)
                connection_count = random.randint(10, 100)
                bytes_transferred = random.randint(1000, 100000)
                failed_logins = random.randint(10, 100)
            elif attack_type == 'Phishing':
                packet_size = random.randint(1024, 2048)
                flow_duration = random.uniform(10, 120)
                connection_count = random.randint(1, 5)
                bytes_transferred = random.randint(10000, 500000)
                failed_logins = random.randint(0, 10)
            else:  # Normal
                packet_size = random.randint(128, 1024)
                flow_duration = random.uniform(1, 30)
                connection_count = random.randint(1, 10)
                bytes_transferred = random.randint(1000, 50000)
                failed_logins = 0
            
            row = {
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'source_ip': f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
                'destination_ip': f"10.0.0.{random.randint(1, 255)}",
                'protocol': random.choice(protocols),
                'packet_size': packet_size,
                'flow_duration': round(flow_duration, 2),
                'failed_logins': failed_logins,
                'connection_count': connection_count,
                'bytes_transferred': bytes_transferred,
                'is_encrypted': str(random.choice([True, False])),
                'attack_type': attack_type,
            }
            rows.append(row)
        
        # Write to CSV
        fieldnames = [
            'timestamp', 'source_ip', 'destination_ip', 'protocol',
            'packet_size', 'flow_duration', 'failed_logins', 'connection_count',
            'bytes_transferred', 'is_encrypted', 'attack_type'
        ]
        
        with open(sample_csv, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"✓ Sample dataset created at {sample_csv}")
        print(f"  Records: 100")
        print(f"  Attack types: Normal, DDoS, BruteForce, Phishing")
        return True
        
    except Exception as e:
        print(f"✗ Error creating sample dataset: {e}")
        return False


def main():
    """Run all setup tasks."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  Cloud Protection Framework - Setup Script".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # Run setup tasks
    success = True
    success = run_migrations() and success
    success = create_demo_user() and success
    success = create_sample_dataset() and success
    
    # Final summary
    print("\n" + "=" * 60)
    print("Setup Summary")
    print("=" * 60)
    
    if success:
        print("✓ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the development server:")
        print("   python manage.py runserver")
        print("\n2. Visit http://127.0.0.1:8000/ in your browser")
        print("\n3. Login with demo credentials:")
        print("   Username: demo")
        print("   Password: demo12345")
        print("\n4. Upload the sample dataset:")
        print(f"   {media_path / 'sample_network_data.csv'}")
        print("\n5. Train the models and view results")
    else:
        print("✗ Setup encountered errors. Please check the output above.")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
