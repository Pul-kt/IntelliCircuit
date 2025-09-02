from app import db
from datetime import datetime
from sqlalchemy import JSON

class CircuitAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    upload_path = db.Column(db.String(255), nullable=False)
    ocr_text = db.Column(db.Text)
    detected_components = db.Column(JSON)
    calculated_parameters = db.Column(JSON)
    performance_metrics = db.Column(JSON)
    ml_prediction = db.Column(JSON)
    user_correction = db.Column(JSON)
    is_corrected = db.Column(db.Boolean, default=False)
    confidence_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'ocr_text': self.ocr_text,
            'detected_components': self.detected_components,
            'calculated_parameters': self.calculated_parameters,
            'performance_metrics': self.performance_metrics,
            'ml_prediction': self.ml_prediction,
            'user_correction': self.user_correction,
            'is_corrected': self.is_corrected,
            'confidence_score': self.confidence_score,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

class TrainingData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    circuit_analysis_id = db.Column(db.Integer, db.ForeignKey('circuit_analysis.id'), nullable=False)
    features = db.Column(JSON)  # Extracted features from the circuit
    labels = db.Column(JSON)    # Ground truth or corrected values
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    circuit_analysis = db.relationship('CircuitAnalysis', backref='training_data')
