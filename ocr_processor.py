import cv2
import pytesseract
import numpy as np
import re
import logging
from PIL import Image

class OCRProcessor:
    """Handles OCR processing of circuit images"""
    
    def __init__(self):
        # Configure Tesseract (adjust path if needed)
        self.tesseract_config = '--oem 3 --psm 6'
        
    def process_image(self, image_path):
        """
        Process an image to extract text and component information
        """
        try:
            # Load and preprocess the image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply image preprocessing for better OCR
            processed_image = self.preprocess_for_ocr(gray)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(processed_image, config=self.tesseract_config)
            
            # Extract component values from text
            component_values = self.extract_component_values(text)
            
            # Detect components using computer vision
            detected_shapes = self.detect_circuit_components(processed_image)
            
            result = {
                'text': text.strip(),
                'component_values': component_values,
                'detected_shapes': detected_shapes,
                'image_dimensions': image.shape[:2]
            }
            
            logging.info(f"OCR processing completed. Found {len(component_values)} component values")
            return result
            
        except Exception as e:
            logging.error(f"Error in OCR processing: {str(e)}")
            raise
    
    def preprocess_for_ocr(self, gray_image):
        """
        Preprocess image to improve OCR accuracy
        """
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray_image, (3, 3), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Apply morphological operations to clean up the image
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Apply dilation to make text thicker
        dilated = cv2.dilate(cleaned, kernel, iterations=1)
        
        return dilated
    
    def extract_component_values(self, text):
        """
        Extract component values (resistance, capacitance, inductance) from OCR text
        """
        component_values = {
            'resistors': [],
            'capacitors': [],
            'inductors': []
        }
        
        # Patterns for different component values
        patterns = {
            'resistance': [
                r'(\d+(?:\.\d+)?)\s*[kKmM]?[Ωω]',  # Resistance in ohms
                r'(\d+(?:\.\d+)?)\s*[kKmM]?\s*ohm',
                r'R\d*\s*=?\s*(\d+(?:\.\d+)?)\s*[kKmM]?'
            ],
            'capacitance': [
                r'(\d+(?:\.\d+)?)\s*[µμnpfF]+',  # Capacitance
                r'(\d+(?:\.\d+)?)\s*[µμ]?F',
                r'C\d*\s*=?\s*(\d+(?:\.\d+)?)\s*[µμnpfF]+'
            ],
            'inductance': [
                r'(\d+(?:\.\d+)?)\s*[µμnmH]+',  # Inductance
                r'(\d+(?:\.\d+)?)\s*[µμ]?H',
                r'L\d*\s*=?\s*(\d+(?:\.\d+)?)\s*[µμnmH]+'
            ]
        }
        
        # Extract resistance values
        for pattern in patterns['resistance']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match)
                    component_values['resistors'].append(value)
                except ValueError:
                    continue
        
        # Extract capacitance values
        for pattern in patterns['capacitance']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match)
                    component_values['capacitors'].append(value)
                except ValueError:
                    continue
        
        # Extract inductance values
        for pattern in patterns['inductance']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match)
                    component_values['inductors'].append(value)
                except ValueError:
                    continue
        
        return component_values
    
    def detect_circuit_components(self, processed_image):
        """
        Use computer vision to detect circuit component shapes
        """
        shapes = {
            'rectangles': [],
            'circles': [],
            'lines': []
        }
        
        try:
            # Find contours
            contours, _ = cv2.findContours(
                processed_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            for contour in contours:
                # Filter out very small contours
                if cv2.contourArea(contour) < 100:
                    continue
                
                # Approximate the contour
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # Classify shapes based on number of vertices
                if len(approx) == 4:
                    # Rectangle (potential resistor)
                    x, y, w, h = cv2.boundingRect(approx)
                    shapes['rectangles'].append({
                        'x': x, 'y': y, 'width': w, 'height': h,
                        'area': cv2.contourArea(contour)
                    })
                elif len(approx) > 8:
                    # Circle-like shape (potential capacitor or inductor)
                    center, radius = cv2.minEnclosingCircle(contour)
                    shapes['circles'].append({
                        'center': (int(center[0]), int(center[1])),
                        'radius': int(radius),
                        'area': cv2.contourArea(contour)
                    })
            
            # Detect lines using HoughLines (for connections)
            lines = cv2.HoughLinesP(
                processed_image, 1, np.pi/180, threshold=100,
                minLineLength=50, maxLineGap=10
            )
            
            if lines is not None:
                for line in lines:
                    x1, y1, x2, y2 = line[0]
                    shapes['lines'].append({
                        'start': (x1, y1),
                        'end': (x2, y2),
                        'length': np.sqrt((x2-x1)**2 + (y2-y1)**2)
                    })
            
        except Exception as e:
            logging.error(f"Error in shape detection: {str(e)}")
        
        return shapes
