import pandas as pd
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

def generate_training_data(n_samples=5000):
    """Generates synthetic historical training data."""
    np.random.seed(42)
    
    # Generate base normal readings
    vibration = np.random.normal(1.0, 0.3, n_samples)
    temperature = np.random.normal(65, 5, n_samples)
    current = np.random.normal(12, 1, n_samples)
    pressure = np.random.normal(2.0, 0.2, n_samples)
    operating_hours = np.random.uniform(0, 5000, n_samples)
    
    # Add anomalies
    anomaly_indices = np.random.choice(n_samples, int(n_samples * 0.15), replace=False)
    vibration[anomaly_indices] += np.random.normal(1.5, 0.5, len(anomaly_indices))
    temperature[anomaly_indices] += np.random.normal(15, 5, len(anomaly_indices))
    
    df = pd.DataFrame({
        'vibration': vibration,
        'temperature': temperature,
        'current': current,
        'pressure': pressure,
        'operating_hours': operating_hours
    })
    
    # Define Failure Risk Labels based on physics rules
    def determine_risk(row):
        score = 0
        if row['vibration'] > 1.8: score += 2
        if row['vibration'] > 2.5: score += 3
        if row['temperature'] > 75: score += 2
        if row['temperature'] > 85: score += 3
        if row['current'] > 14: score += 1
        if row['pressure'] > 2.6: score += 1
        
        if score >= 5: return "High"
        elif score >= 2: return "Medium"
        else: return "Low"
        
    df['failure_risk'] = df.apply(determine_risk, axis=1)
    return df

def train_and_save_model():
    print("Generating training data...")
    df = generate_training_data()
    
    X = df[['vibration', 'temperature', 'current', 'pressure', 'operating_hours']]
    y = df['failure_risk']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training RandomForest Classifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    print("Model Accuracy:", accuracy_score(y_test, y_pred))
    print("\nClassification Report:\n", classification_report(y_test, y_pred))
    
    # Ensure models directory exists
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    model_path = os.path.join(os.path.dirname(__file__), 'maintenance_model.pkl')
    
    joblib.dump(model, model_path)
    print(f"Model successfully saved to: {model_path}")

if __name__ == "__main__":
    train_and_save_model()
