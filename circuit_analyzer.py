import numpy as np
import logging
from typing import Dict, List, Any
import math

class CircuitAnalyzer:
    """Analyzes circuit components and calculates parameters"""
    
    def __init__(self):
        self.component_defaults = {
            'resistor': {'min': 1, 'max': 1e6, 'default': 1000},
            'capacitor': {'min': 1e-12, 'max': 1e-3, 'default': 1e-6},
            'inductor': {'min': 1e-9, 'max': 1e-3, 'default': 1e-6}
        }
        
    def analyze_circuit(self, image_path: str, ocr_result: Dict) -> Dict:
        """
        Analyze circuit components and calculate parameters
        """
        try:
            # Extract components from OCR result
            components = self.process_components(ocr_result)
            
            # Calculate circuit parameters
            parameters = self.calculate_parameters(components)
            
            # Calculate performance metrics
            performance_metrics = self.calculate_performance_metrics(components, parameters)
            
            # Extract features for ML model
            features = self.extract_features(components, ocr_result)
            
            result = {
                'components': components,
                'parameters': parameters,
                'performance_metrics': performance_metrics,
                'features': features
            }
            
            logging.info(f"Circuit analysis completed for {image_path}")
            return result
            
        except Exception as e:
            logging.error(f"Error in circuit analysis: {str(e)}")
            raise
    
    def process_components(self, ocr_result: Dict) -> Dict:
        """
        Process and validate detected components
        """
        components = {
            'resistors': [],
            'capacitors': [],
            'inductors': [],
            'total_components': 0
        }
        
        # Process resistors
        resistor_values = ocr_result.get('component_values', {}).get('resistors', [])
        for value in resistor_values:
            validated_value = self.validate_component_value(value, 'resistor')
            components['resistors'].append({
                'value': validated_value,
                'unit': 'Ω',
                'type': 'resistor'
            })
        
        # Process capacitors
        capacitor_values = ocr_result.get('component_values', {}).get('capacitors', [])
        for value in capacitor_values:
            validated_value = self.validate_component_value(value, 'capacitor')
            components['capacitors'].append({
                'value': validated_value,
                'unit': 'F',
                'type': 'capacitor'
            })
        
        # Process inductors
        inductor_values = ocr_result.get('component_values', {}).get('inductors', [])
        for value in inductor_values:
            validated_value = self.validate_component_value(value, 'inductor')
            components['inductors'].append({
                'value': validated_value,
                'unit': 'H',
                'type': 'inductor'
            })
        
        # Add default components if none detected
        if not any([components['resistors'], components['capacitors'], components['inductors']]):
            components['resistors'].append({
                'value': self.component_defaults['resistor']['default'],
                'unit': 'Ω',
                'type': 'resistor',
                'estimated': True
            })
        
        components['total_components'] = (
            len(components['resistors']) + 
            len(components['capacitors']) + 
            len(components['inductors'])
        )
        
        return components
    
    def validate_component_value(self, value: float, component_type: str) -> float:
        """
        Validate and normalize component values
        """
        defaults = self.component_defaults.get(component_type, {})
        min_val = defaults.get('min', 0)
        max_val = defaults.get('max', float('inf'))
        default_val = defaults.get('default', value)
        
        if value < min_val or value > max_val:
            logging.warning(f"Invalid {component_type} value {value}, using default {default_val}")
            return default_val
        
        return value
    
    def calculate_parameters(self, components: Dict) -> Dict:
        """
        Calculate basic circuit parameters
        """
        parameters = {
            'total_resistance': 0,
            'total_capacitance': 0,
            'total_inductance': 0,
            'impedance_magnitude': 0,
            'phase_angle': 0
        }
        
        # Calculate total resistance (assuming series connection for simplicity)
        resistors = components.get('resistors', [])
        if resistors:
            parameters['total_resistance'] = sum(r['value'] for r in resistors)
        
        # Calculate total capacitance (assuming series connection)
        capacitors = components.get('capacitors', [])
        if capacitors:
            # For series capacitors: 1/C_total = 1/C1 + 1/C2 + ...
            reciprocal_sum = sum(1/c['value'] for c in capacitors if c['value'] > 0)
            if reciprocal_sum > 0:
                parameters['total_capacitance'] = 1 / reciprocal_sum
        
        # Calculate total inductance (assuming series connection)
        inductors = components.get('inductors', [])
        if inductors:
            parameters['total_inductance'] = sum(l['value'] for l in inductors)
        
        # Calculate impedance at a reference frequency (1kHz)
        frequency = 1000  # 1 kHz
        omega = 2 * math.pi * frequency
        
        R = parameters['total_resistance']
        L = parameters['total_inductance']
        C = parameters['total_capacitance']
        
        # Calculate reactances
        X_L = omega * L if L > 0 else 0
        X_C = 1 / (omega * C) if C > 0 else 0
        
        # Total impedance
        Z_real = R
        Z_imag = X_L - X_C
        
        parameters['impedance_magnitude'] = math.sqrt(Z_real**2 + Z_imag**2)
        
        # Phase angle
        if Z_real != 0:
            parameters['phase_angle'] = math.atan(Z_imag / Z_real) * 180 / math.pi
        else:
            parameters['phase_angle'] = 90 if Z_imag > 0 else -90
        
        return parameters
    
    def calculate_performance_metrics(self, components: Dict, parameters: Dict) -> Dict:
        """
        Calculate circuit performance metrics
        """
        metrics = {
            'gain': 1.0,
            'bandwidth': 0,
            'frequency_response': {},
            'cutoff_frequency': 0,
            'quality_factor': 0
        }
        
        R = parameters.get('total_resistance', 1000)
        L = parameters.get('total_inductance', 0)
        C = parameters.get('total_capacitance', 0)
        
        # Calculate cutoff frequency for RC or RL circuits
        if R > 0 and C > 0:
            # RC circuit cutoff frequency
            metrics['cutoff_frequency'] = 1 / (2 * math.pi * R * C)
        elif R > 0 and L > 0:
            # RL circuit cutoff frequency
            metrics['cutoff_frequency'] = R / (2 * math.pi * L)
        
        # Calculate resonant frequency for RLC circuit
        if L > 0 and C > 0:
            resonant_freq = 1 / (2 * math.pi * math.sqrt(L * C))
            metrics['frequency_response']['resonant_frequency'] = resonant_freq
            
            # Quality factor
            if R > 0:
                metrics['quality_factor'] = (1 / R) * math.sqrt(L / C)
        
        # Estimate bandwidth (simplified)
        if metrics['cutoff_frequency'] > 0:
            metrics['bandwidth'] = metrics['cutoff_frequency']
        elif 'resonant_frequency' in metrics['frequency_response']:
            if metrics['quality_factor'] > 0:
                metrics['bandwidth'] = metrics['frequency_response']['resonant_frequency'] / metrics['quality_factor']
        
        # Simple gain calculation (for voltage divider or basic amplifier)
        if len(components.get('resistors', [])) >= 2:
            resistors = [r['value'] for r in components['resistors']]
            metrics['gain'] = resistors[-1] / sum(resistors)  # Simple voltage divider
        
        return metrics
    
    def extract_features(self, components: Dict, ocr_result: Dict) -> Dict:
        """
        Extract features for machine learning model
        """
        features = {
            'num_resistors': len(components.get('resistors', [])),
            'num_capacitors': len(components.get('capacitors', [])),
            'num_inductors': len(components.get('inductors', [])),
            'total_components': components.get('total_components', 0),
            'has_text': len(ocr_result.get('text', '').strip()) > 0,
            'num_shapes': 0,
            'image_complexity': 0
        }
        
        # Shape-based features
        shapes = ocr_result.get('detected_shapes', {})
        features['num_shapes'] = (
            len(shapes.get('rectangles', [])) + 
            len(shapes.get('circles', [])) + 
            len(shapes.get('lines', []))
        )
        
        # Component value statistics
        if components.get('resistors'):
            resistor_values = [r['value'] for r in components['resistors']]
            features['avg_resistance'] = np.mean(resistor_values)
            features['max_resistance'] = np.max(resistor_values)
            features['min_resistance'] = np.min(resistor_values)
        
        if components.get('capacitors'):
            capacitor_values = [c['value'] for c in components['capacitors']]
            features['avg_capacitance'] = np.mean(capacitor_values)
            features['max_capacitance'] = np.max(capacitor_values)
            features['min_capacitance'] = np.min(capacitor_values)
        
        if components.get('inductors'):
            inductor_values = [l['value'] for l in components['inductors']]
            features['avg_inductance'] = np.mean(inductor_values)
            features['max_inductance'] = np.max(inductor_values)
            features['min_inductance'] = np.min(inductor_values)
        
        # Text complexity
        text = ocr_result.get('text', '')
        features['text_length'] = len(text)
        features['num_numbers'] = len([c for c in text if c.isdigit()])
        
        return features
