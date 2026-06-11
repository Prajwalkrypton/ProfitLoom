import random

def calculate_mock_oee(machine_id, sensor_data=None):
    """
    Component A Mock: Calculates realistic OEE based on machine state.
    Instead of using the ML models from ML_Prediction_OEE (which lacked data),
    we use this mock service to provide real-time Availability, Performance, and Quality.
    """
    
    # Base metrics
    availability = random.uniform(0.70, 0.95)
    performance = random.uniform(0.75, 0.98)
    quality = random.uniform(0.90, 0.99)
    
    # If sensor data indicates high risk, reduce availability/performance
    if sensor_data:
        vibration = sensor_data.get('vibration', 0)
        temp = sensor_data.get('temperature', 0)
        
        if vibration > 2.0 or temp > 80.0:
            availability *= 0.8
            performance *= 0.85
            
    oee = availability * performance * quality
    
    return {
        "machine_id": machine_id,
        "availability": round(availability * 100, 2),
        "performance": round(performance * 100, 2),
        "quality": round(quality * 100, 2),
        "oee": round(oee * 100, 2)
    }

def predict_production_efficiency(machine_id, hours_ahead=24):
    """
    Mock prediction of future OEE trend.
    """
    current_oee = calculate_mock_oee(machine_id)['oee']
    # Predict a slight degradation over time
    predicted_oee = current_oee - random.uniform(0.1, 2.0)
    
    return max(0, round(predicted_oee, 2))
