"""
Data preprocessing module for cloud security dataset.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split


class DataPreprocessor:
    """Handles data loading, preprocessing, and feature engineering."""

    def __init__(self, test_size=0.2, random_state=42):
        self.test_size = test_size
        self.random_state = random_state
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_names = None

    def load_data(self, filepath):
        """Load CSV file into DataFrame."""
        try:
            df = pd.read_csv(filepath)
            print(f"[v0] Loaded dataset with shape: {df.shape}")
            print(f"[v0] Columns: {df.columns.tolist()}")
            return df
        except Exception as e:
            print(f"[v0] Error loading data: {str(e)}")
            raise

    def preprocess(self, df):
        """
        Preprocess the dataset:
        1. Drop non-numeric columns (timestamp, IPs)
        2. Encode categorical features
        3. Separate features and target
        4. Split into train and test
        5. Normalize features
        """
        try:
            # Create a copy to avoid modifying original
            data = df.copy()
            
            # Drop non-numeric columns
            columns_to_drop = ['timestamp', 'source_ip', 'destination_ip']
            columns_to_drop = [col for col in columns_to_drop if col in data.columns]
            data = data.drop(columns=columns_to_drop, errors='ignore')
            
            # Identify categorical and numeric columns
            categorical_cols = data.select_dtypes(include=['object']).columns.tolist()
            numeric_cols = data.select_dtypes(include=['int64', 'float64', 'bool']).columns.tolist()
            
            # Remove target variable from numeric cols if present
            if 'attack_type' in categorical_cols:
                categorical_cols.remove('attack_type')
            
            # Encode categorical features
            for col in categorical_cols:
                if col in data.columns:
                    le = LabelEncoder()
                    data[col] = le.fit_transform(data[col].astype(str))
                    self.label_encoders[col] = le
            
            # Convert boolean columns to integers
            bool_cols = data.select_dtypes(include=['bool']).columns
            for col in bool_cols:
                data[col] = data[col].astype(int)
            
            # Separate features and target
            if 'attack_type' in data.columns:
                X = data.drop('attack_type', axis=1)
                y = data['attack_type']
                
                # Encode target variable
                le_target = LabelEncoder()
                y_encoded = le_target.fit_transform(y)
                self.label_encoders['attack_type'] = le_target
            else:
                raise ValueError("Target column 'attack_type' not found in dataset")
            
            # Store feature names
            self.feature_names = X.columns.tolist()
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y_encoded, test_size=self.test_size, random_state=self.random_state, stratify=y_encoded
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            print(f"[v0] Preprocessing complete:")
            print(f"[v0] Training set size: {X_train_scaled.shape}")
            print(f"[v0] Test set size: {X_test_scaled.shape}")
            print(f"[v0] Feature count: {X_train_scaled.shape[1]}")
            
            return {
                'X_train': X_train_scaled,
                'X_test': X_test_scaled,
                'y_train': y_train,
                'y_test': y_test,
                'feature_names': self.feature_names,
                'scaler': self.scaler,
                'label_encoders': self.label_encoders,
            }
            
        except Exception as e:
            print(f"[v0] Error during preprocessing: {str(e)}")
            raise

    def preprocess_single_sample(self, features_dict):
        """
        Preprocess a single sample for prediction.
        
        Args:
            features_dict: Dictionary with feature names as keys
        
        Returns:
            Scaled feature array
        """
        try:
            # Create a DataFrame with the same structure
            sample = pd.DataFrame([features_dict])
            
            # Encode categorical features using fitted encoders
            for col, encoder in self.label_encoders.items():
                if col != 'attack_type' and col in sample.columns:
                    sample[col] = encoder.transform(sample[col].astype(str))
            
            # Ensure all features are present and in correct order
            if self.feature_names:
                sample = sample[self.feature_names]
            
            # Scale the sample
            scaled_sample = self.scaler.transform(sample)
            
            return scaled_sample[0]
            
        except Exception as e:
            print(f"[v0] Error preprocessing single sample: {str(e)}")
            raise
