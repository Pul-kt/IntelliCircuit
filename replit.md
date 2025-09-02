# IntelliCircuit

## Overview

IntelliCircuit is an AI-powered electrical circuit analysis web application that processes uploaded circuit images to extract component information and predict circuit parameters. The system combines OCR (Optical Character Recognition), computer vision, and machine learning to analyze circuit diagrams and provide detailed performance metrics. Users can upload circuit images, view analysis results, correct predictions to improve the model, and maintain a history of their analyses.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
- **Flask-based web application** with SQLAlchemy ORM for database operations
- **MVC pattern** implemented through separate modules (routes, models, templates)
- **Template-based frontend** using Jinja2 templating with Bootstrap for responsive UI
- **File upload handling** with secure filename processing and size limitations (16MB max)

### Database Design
- **SQLAlchemy with SQLite** as the default database (configurable via DATABASE_URL)
- **Two main entities**: CircuitAnalysis (stores analysis results) and TrainingData (stores ML training data)
- **JSON columns** for flexible storage of component data, parameters, and predictions
- **Relationship mapping** between analyses and training data for model improvement

### Image Processing Pipeline
- **OCR Processing**: Uses pytesseract and OpenCV for text extraction from circuit images
- **Computer Vision**: Detects circuit components through image preprocessing and shape recognition
- **Component Analysis**: Validates and processes detected components with default parameter ranges

### Machine Learning Architecture
- **Random Forest Regressor** for predicting circuit parameters (resistance, capacitance, inductance, gain, bandwidth, frequency response)
- **Feature extraction** from OCR results and detected components
- **Model persistence** using pickle for saving trained models and scalers
- **Continuous learning** through user corrections stored as training data

### Data Flow Architecture
1. **Image Upload** → OCR Processing → Component Detection
2. **Component Analysis** → Parameter Calculation → Performance Metrics
3. **ML Prediction** → Results Display → Optional User Correction
4. **Correction Storage** → Training Data → Model Improvement

### Error Handling and Logging
- **Comprehensive logging** throughout all modules for debugging and monitoring
- **Exception handling** with graceful fallbacks and user feedback
- **Custom 404 page** with navigation options

## External Dependencies

### Core Python Libraries
- **Flask**: Web framework with SQLAlchemy integration
- **OpenCV (cv2)**: Computer vision and image processing
- **pytesseract**: OCR text extraction from images
- **scikit-learn**: Machine learning algorithms and preprocessing
- **NumPy/Pandas**: Numerical computing and data manipulation
- **PIL (Pillow)**: Image handling and processing

### Frontend Dependencies
- **Bootstrap with Replit dark theme**: UI framework and styling
- **Feather Icons**: Icon library for consistent UI elements
- **Custom CSS/JavaScript**: Enhanced user interactions and styling

### Database
- **SQLite**: Default database (production can use PostgreSQL via DATABASE_URL)
- **SQLAlchemy**: ORM with connection pooling and engine optimization

### File System Dependencies
- **Local file storage**: Upload, model, and training data directories
- **Werkzeug**: Secure filename handling and proxy support

### Configuration
- **Environment-based configuration**: Database URL, session secrets, and file paths
- **Development/production settings**: Debug mode and secure session management