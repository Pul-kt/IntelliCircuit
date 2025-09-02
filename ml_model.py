import os
import pickle
import numpy as np
import pandas as pd
import logging
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from app import app
from models import TrainingData, CircuitAnalysis

class MLModel:
    """Machine Learning model for circuit parameter prediction"""
    
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=2,
            min_samples_leaf=1
        )
        self.scaler = StandardScaler()
        self.feature_names = []
        self.target_names = [
            'resistance', 'capacitance', 'inductance',
            'gain', 'bandwidth', 'frequency_response'
        ]
        
        self.model_path = os.path.join(app.config['MODELS_FOLDER'], 'circuit_model.pkl')
        self.scaler_path = os.path.join(app.config['MODELS_FOLDER'], 'scaler.pkl')
        
        # Load existing model if available
        self.load_model()
    
    def predict_parameters(self, features: dict) -> dict:
        """
        Predict circuit parameters from extracted features
        """
        try:
            # Convert features to numpy array
            feature_vector = self.prepare_features(features)
            
            if feature_vector is None:
                return self.get_default_prediction()
            
            # Make prediction
            if hasattr(self.model, 'predict'):
                # Scale features
                if hasattr(self.scaler, 'transform'):
                    scaled_features = self.scaler.transform(feature_vector.reshape(1, -1))
                else:
                    scaled_features = feature_vector.reshape(1, -1)
                
                prediction = self.model.predict(scaled_features)[0]
                
                # Calculate confidence score
                confidence = self.calculate_confidence(scaled_features)
                
                result = {
                    'resistance': max(0, prediction[0]) if len(prediction) > 0 else 1000,
                    'capacitance': max(0, prediction[1]) if len(prediction) > 1 else 1e-6,
                    'inductance': max(0, prediction[2]) if len(prediction) > 2 else 1e-6,
                    'gain': prediction[3] if len(prediction) > 3 else 1.0,
                    'bandwidth': max(0, prediction[4]) if len(prediction) > 4 else 1000,
                    'frequency_response': prediction[5] if len(prediction) > 5 else 1000,
                    'confidence': confidence,
                    'features': features
                }
                
                logging.info(f"ML prediction completed with confidence: {confidence:.2f}")
                return result
            else:
                return self.get_default_prediction()
                
        except Exception as e:
            logging.error(f"Error in ML prediction: {str(e)}")
            return self.get_default_prediction()
    
    def prepare_features(self, features: dict) -> np.ndarray:
        """
        Convert feature dictionary to numpy array
        """
        if not self.feature_names:
            # Define default feature names
            self.feature_names = [
                'num_resistors', 'num_capacitors', 'num_inductors',
                'total_components', 'has_text', 'num_shapes',
                'text_length', 'num_numbers'
            ]
        
        # Extract feature values in consistent order
        feature_vector = []
        for feature_name in self.feature_names:
            value = features.get(feature_name, 0)
            # Convert boolean to int
            if isinstance(value, bool):
                value = int(value)
            feature_vector.append(float(value))
        
        return np.array(feature_vector)
    
    def calculate_confidence(self, features: np.ndarray) -> float:
        """
        Calculate prediction confidence based on model uncertainty
        """
        try:
            if hasattr(self.model, 'estimators_'):
                # For Random Forest, use prediction variance
                predictions = np.array([tree.predict(features)[0] for tree in self.model.estimators_])
                variance = np.var(predictions, axis=0)
                avg_variance = np.mean(variance)
                # Convert variance to confidence (inverse relationship)
                confidence = 1.0 / (1.0 + avg_variance)
                return min(1.0, max(0.0, confidence))
            else:
                return 0.5  # Default medium confidence
        except:
            return 0.5
    
    def get_default_prediction(self) -> dict:
        """
        Return default prediction when model is not available
        """
        return {
            'resistance': 1000,
            'capacitance': 1e-6,
            'inductance': 1e-6,
            'gain': 1.0,
            'bandwidth': 1000,
            'frequency_response': 1000,
            'confidence': 0.3,
            'features': {}
        }
    
    def retrain_model(self):
        """
        Retrain the model with all available training data
        """
        try:
            with app.app_context():
                # Fetch all training data
                training_data = TrainingData.query.all()
                
                if len(training_data) < 2:
                    logging.info("Insufficient training data for model retraining")
                    return
                
                # Prepare training data
                features_list = []
                labels_list = []
                
                for data in training_data:
                    if data.features and data.labels:
                        feature_vector = self.prepare_features(data.features)
                        if feature_vector is not None:
                            features_list.append(feature_vector)
                            
                            # Prepare labels
                            labels = data.labels
                            label_vector = [
                                labels.get('resistance', 1000),
                                labels.get('capacitance', 1e-6),
                                labels.get('inductance', 1e-6),
                                labels.get('gain', 1.0),
                                labels.get('bandwidth', 1000),
                                labels.get('frequency_response', 1000)
                            ]
                            labels_list.append(label_vector)
                
                if len(features_list) < 2:
                    logging.info("Insufficient valid training data for model retraining")
                    return
                
                X = np.array(features_list)
                y = np.array(labels_list)
                
                # Split data for training and validation
                if len(X) > 4:
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=0.2, random_state=42
                    )
                else:
                    X_train, X_test, y_train, y_test = X, X, y, y
                
                # Scale features
                self.scaler.fit(X_train)
                X_train_scaled = self.scaler.transform(X_train)
                X_test_scaled = self.scaler.transform(X_test)
                
                # Train the model
                self.model.fit(X_train_scaled, y_train)
                
                # Evaluate model
                y_pred = self.model.predict(X_test_scaled)
                mse = mean_squared_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)
                
                logging.info(f"Model retrained - MSE: {mse:.4f}, R2: {r2:.4f}")
                
                # Save the updated model
                self.save_model()
                
        except Exception as e:
            logging.error(f"Error in model retraining: {str(e)}")
    
    def save_model(self):
        """
        Save the trained model and scaler to disk
        """
        try:
            with open(self.model_path, 'wb') as f:
                pickle.dump(self.model, f)
            
            with open(self.scaler_path, 'wb') as f:
                pickle.dump(self.scaler, f)
            
            logging.info("Model saved successfully")
            
        except Exception as e:
            logging.error(f"Error saving model: {str(e)}")
    
    def load_model(self):
        """
        Load the trained model and scaler from disk
        """
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                
                with open(self.scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                
                logging.info("Model loaded successfully")
                return True
            else:
                logging.info("No existing model found, using default model")
                return False
                
        except Exception as e:
            logging.error(f"Error loading model: {str(e)}")
            return False
