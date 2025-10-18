"""
Machine Learning model building tools.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, r2_score, mean_squared_error
import warnings
from langchain.tools import tool

warnings.filterwarnings('ignore')


@tool
def build_advanced_ml_model(file_path: str, target_column: str, model_type: str = "auto", test_size: float = 0.2) -> str:
    """
    Builds advanced machine learning models with cross-validation and feature importance.
    
    Args:
        file_path: Path to CSV file with training data
        target_column: Name of the target column
        model_type: 'classification', 'regression', or 'auto' (auto-detect based on target)
        test_size: Fraction of data to use for testing (default: 0.2)
        
    Returns:
        Model performance results and feature importance
    """
    try:
        df = pd.read_csv(file_path)
        
        if target_column not in df.columns:
            return f"Error: Target column '{target_column}' not found in dataset."
        
        # Prepare features and target
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Handle categorical variables
        categorical_cols = X.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
        
        # Auto-detect problem type
        if model_type == "auto":
            unique_values = len(y.unique())
            if unique_values <= 10 and y.dtype == 'object' or y.dtype == 'bool':
                model_type = "classification"
            elif unique_values <= 10 and y.dtype in ['int64', 'int32']:
                model_type = "classification"
            else:
                model_type = "regression"
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        results = f"Model Type: {model_type}\n"
        results += f"Dataset shape: {X.shape}\n"
        results += f"Target distribution:\n{y.value_counts()}\n\n"
        
        if model_type == "classification":
            # Multiple classification models
            models = {
                'Logistic Regression': LogisticRegression(random_state=42),
                'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42)
            }
            
            best_model = None
            best_score = 0
            
            for name, model in models.items():
                # Cross-validation
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
                
                # Fit and predict
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                
                accuracy = accuracy_score(y_test, y_pred)
                
                results += f"{name}:\n"
                results += f"  Cross-validation score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})\n"
                results += f"  Test accuracy: {accuracy:.4f}\n"
                results += f"  Classification report:\n{classification_report(y_test, y_pred)}\n\n"
                
                if accuracy > best_score:
                    best_score = accuracy
                    best_model = (name, model)
            
            # Feature importance for best model
            if hasattr(best_model[1], 'feature_importances_'):
                feature_importance = pd.DataFrame({
                    'feature': X.columns,
                    'importance': best_model[1].feature_importances_
                }).sort_values('importance', ascending=False)
                
                results += f"Feature Importance ({best_model[0]}):\n{feature_importance.head(10)}\n"
                
        else:  # regression
            models = {
                'Linear Regression': LinearRegression(),
                'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42)
            }
            
            best_model = None
            best_score = float('inf')
            
            for name, model in models.items():
                # Cross-validation (negative MSE)
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='neg_mean_squared_error')
                
                # Fit and predict
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                
                r2 = r2_score(y_test, y_pred)
                mse = mean_squared_error(y_test, y_pred)
                
                results += f"{name}:\n"
                results += f"  Cross-validation MSE: {-cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})\n"
                results += f"  Test R² score: {r2:.4f}\n"
                results += f"  Test MSE: {mse:.4f}\n\n"
                
                if mse < best_score:
                    best_score = mse
                    best_model = (name, model)
        
        results += f"Best model: {best_model[0]}\n"
        return results
        
    except Exception as e:
        return f"Error building ML model: {e}"


@tool
def train_purchase_prediction_model(file_path: str) -> str:
    """
    Trains a classification model to predict which customers are most likely to make a purchase in the near future.
    The input is a CSV file with customer and order data.
    
    Args:
        file_path: Path to CSV file with customer and order data
        
    Returns:
        Model performance results
    """
    try:
        df = pd.read_csv(file_path)

        # Feature Engineering
        df['will_purchase'] = df.groupby('custid')['custid'].transform('count') > 1
        df['will_purchase'] = df['will_purchase'].astype(int)

        # One-hot encode the 'shipcountry' feature
        df = pd.get_dummies(df, columns=['shipcountry'], drop_first=True)

        features = ['freight'] + [col for col in df.columns if 'shipcountry_' in col]
        target = 'will_purchase'

        X = df[features]
        y = df[target]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = LogisticRegression()
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        return f"Purchase prediction model trained with accuracy: {accuracy:.4f}"
    except Exception as e:
        return f"Error training purchase prediction model: {e}"