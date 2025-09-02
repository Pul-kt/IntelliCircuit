import os
import logging
from flask import render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from app import app, db
from models import CircuitAnalysis, TrainingData
from ocr_processor import OCRProcessor
from circuit_analyzer import CircuitAnalyzer
from ml_model import MLModel

# Initialize processors
ocr_processor = OCRProcessor()
circuit_analyzer = CircuitAnalyzer()
ml_model = MLModel()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with upload form"""
    recent_analyses = CircuitAnalysis.query.order_by(CircuitAnalysis.created_at.desc()).limit(5).all()
    return render_template('index.html', recent_analyses=recent_analyses)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and circuit analysis"""
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(request.url)
    
    if file and file.filename and allowed_file(file.filename):
        try:
            # Save the uploaded file
            filename = secure_filename(file.filename)
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(upload_path)
            
            # Process the image with OCR
            logging.info(f"Processing uploaded file: {filename}")
            ocr_result = ocr_processor.process_image(upload_path)
            
            # Analyze the circuit
            analysis_result = circuit_analyzer.analyze_circuit(upload_path, ocr_result)
            
            # Get ML prediction
            ml_prediction = ml_model.predict_parameters(analysis_result['features'])
            
            # Create database record
            circuit_analysis = CircuitAnalysis(
                filename=filename,
                upload_path=upload_path,
                ocr_text=ocr_result.get('text', ''),
                detected_components=analysis_result.get('components', {}),
                calculated_parameters=analysis_result.get('parameters', {}),
                performance_metrics=analysis_result.get('performance_metrics', {}),
                ml_prediction=ml_prediction,
                confidence_score=ml_prediction.get('confidence', 0.0)
            )
            
            db.session.add(circuit_analysis)
            db.session.commit()
            
            flash('Circuit analysis completed successfully!', 'success')
            return redirect(url_for('results', analysis_id=circuit_analysis.id))
            
        except Exception as e:
            logging.error(f"Error processing file: {str(e)}")
            flash(f'Error processing file: {str(e)}', 'error')
            return redirect(url_for('index'))
    else:
        flash('Invalid file type. Please upload an image file.', 'error')
        return redirect(url_for('index'))

@app.route('/results/<int:analysis_id>')
def results(analysis_id):
    """Display analysis results"""
    analysis = CircuitAnalysis.query.get_or_404(analysis_id)
    return render_template('results.html', analysis=analysis)

@app.route('/correction/<int:analysis_id>')
def correction_form(analysis_id):
    """Show correction form for manual feedback"""
    analysis = CircuitAnalysis.query.get_or_404(analysis_id)
    return render_template('correction.html', analysis=analysis)

@app.route('/submit_correction/<int:analysis_id>', methods=['POST'])
def submit_correction(analysis_id):
    """Handle user corrections for training the model"""
    analysis = CircuitAnalysis.query.get_or_404(analysis_id)
    
    try:
        # Get correction data from form
        correction_data = {
            'resistance': request.form.get('resistance', type=float),
            'capacitance': request.form.get('capacitance', type=float),
            'inductance': request.form.get('inductance', type=float),
            'gain': request.form.get('gain', type=float),
            'bandwidth': request.form.get('bandwidth', type=float),
            'frequency_response': request.form.get('frequency_response', type=float)
        }
        
        # Filter out None values
        correction_data = {k: v for k, v in correction_data.items() if v is not None}
        
        # Update the analysis record
        analysis.user_correction = correction_data
        analysis.is_corrected = True
        
        # Create training data entry
        training_data = TrainingData(
            circuit_analysis_id=analysis.id,
            features=analysis.ml_prediction.get('features', {}),
            labels=correction_data
        )
        
        db.session.add(training_data)
        db.session.commit()
        
        # Retrain the model with new data
        ml_model.retrain_model()
        
        flash('Correction submitted successfully! The model will learn from this feedback.', 'success')
        return redirect(url_for('results', analysis_id=analysis_id))
        
    except Exception as e:
        logging.error(f"Error submitting correction: {str(e)}")
        flash(f'Error submitting correction: {str(e)}', 'error')
        return redirect(url_for('correction_form', analysis_id=analysis_id))

@app.route('/history')
def history():
    """Show analysis history"""
    analyses = CircuitAnalysis.query.order_by(CircuitAnalysis.created_at.desc()).all()
    return render_template('history.html', analyses=analyses)

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(413)
def too_large(error):
    flash('File too large. Please upload a file smaller than 16MB.', 'error')
    return redirect(url_for('index'))
