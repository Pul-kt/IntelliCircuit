/**
 * IntelliCircuit - Main JavaScript functionality
 */

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeUploadForm();
    initializeProgressBar();
    initializeDragAndDrop();
    initializeTooltips();
    initializeFormValidation();
});

/**
 * Initialize upload form functionality
 */
function initializeUploadForm() {
    const uploadForm = document.getElementById('uploadForm');
    const uploadBtn = document.getElementById('uploadBtn');
    const fileInput = document.getElementById('file');
    
    if (uploadForm && uploadBtn && fileInput) {
        // Handle file selection
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                validateFile(file);
                updateUploadButton(file.name);
            }
        });
        
        // Handle form submission
        uploadForm.addEventListener('submit', function(e) {
            const file = fileInput.files[0];
            if (!file) {
                e.preventDefault();
                showAlert('Please select a file to upload.', 'warning');
                return;
            }
            
            if (!validateFile(file)) {
                e.preventDefault();
                return;
            }
            
            // Show loading state
            showLoadingState(uploadBtn, 'Analyzing Circuit...');
            showProgressBar();
        });
    }
}

/**
 * Initialize progress bar functionality
 */
function initializeProgressBar() {
    const uploadForm = document.getElementById('uploadForm');
    
    if (uploadForm) {
        uploadForm.addEventListener('submit', function() {
            setTimeout(function() {
                updateProgress(25);
                setTimeout(function() {
                    updateProgress(50);
                    setTimeout(function() {
                        updateProgress(75);
                        setTimeout(function() {
                            updateProgress(90);
                        }, 1000);
                    }, 1500);
                }, 1000);
            }, 500);
        });
    }
}

/**
 * Initialize drag and drop functionality
 */
function initializeDragAndDrop() {
    const fileInput = document.getElementById('file');
    const uploadCard = document.querySelector('.card');
    
    if (fileInput && uploadCard) {
        // Prevent default drag behaviors
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadCard.addEventListener(eventName, preventDefaults, false);
            document.body.addEventListener(eventName, preventDefaults, false);
        });
        
        // Highlight drop area when item is dragged over it
        ['dragenter', 'dragover'].forEach(eventName => {
            uploadCard.addEventListener(eventName, highlight, false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            uploadCard.addEventListener(eventName, unhighlight, false);
        });
        
        // Handle dropped files
        uploadCard.addEventListener('drop', handleDrop, false);
    }
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    function highlight(e) {
        uploadCard.classList.add('dragover');
    }
    
    function unhighlight(e) {
        uploadCard.classList.remove('dragover');
    }
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        
        if (files.length > 0) {
            const file = files[0];
            if (validateFile(file)) {
                fileInput.files = files;
                updateUploadButton(file.name);
                
                // Trigger change event
                const event = new Event('change', { bubbles: true });
                fileInput.dispatchEvent(event);
            }
        }
    }
}

/**
 * Initialize tooltips for better user experience
 */
function initializeTooltips() {
    // Initialize Bootstrap tooltips if available
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    if (window.bootstrap && bootstrap.Tooltip) {
        tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
}

/**
 * Initialize form validation
 */
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * Validate uploaded file
 */
function validateFile(file) {
    const maxSize = 16 * 1024 * 1024; // 16MB
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/bmp', 'image/tiff'];
    
    if (!allowedTypes.includes(file.type)) {
        showAlert('Invalid file type. Please upload an image file (PNG, JPG, GIF, BMP, TIFF).', 'error');
        return false;
    }
    
    if (file.size > maxSize) {
        showAlert('File too large. Please upload a file smaller than 16MB.', 'error');
        return false;
    }
    
    return true;
}

/**
 * Update upload button text
 */
function updateUploadButton(filename) {
    const uploadBtn = document.getElementById('uploadBtn');
    if (uploadBtn) {
        const originalText = uploadBtn.innerHTML;
        uploadBtn.innerHTML = `<i data-feather="file-text" class="me-2"></i>Analyze: ${filename.substring(0, 20)}${filename.length > 20 ? '...' : ''}`;
        
        // Re-initialize feather icons
        if (window.feather) {
            feather.replace();
        }
        
        // Reset to original text after 3 seconds if no submission
        setTimeout(function() {
            if (!uploadBtn.disabled) {
                uploadBtn.innerHTML = originalText;
                if (window.feather) {
                    feather.replace();
                }
            }
        }, 3000);
    }
}

/**
 * Show loading state for button
 */
function showLoadingState(button, text) {
    if (button) {
        button.disabled = true;
        button.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status"></span>${text}`;
    }
}

/**
 * Show progress bar
 */
function showProgressBar() {
    const progressBar = document.getElementById('uploadProgress');
    if (progressBar) {
        progressBar.style.display = 'block';
        updateProgress(10);
    }
}

/**
 * Update progress bar
 */
function updateProgress(percent) {
    const progressBar = document.querySelector('#uploadProgress .progress-bar');
    if (progressBar) {
        progressBar.style.width = percent + '%';
        progressBar.setAttribute('aria-valuenow', percent);
        
        if (percent >= 100) {
            progressBar.classList.remove('progress-bar-striped', 'progress-bar-animated');
            progressBar.classList.add('bg-success');
        }
    }
}

/**
 * Show alert message
 */
function showAlert(message, type) {
    const alertContainer = document.querySelector('.container');
    if (alertContainer) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show mt-3`;
        alertDiv.innerHTML = `
            <i data-feather="${type === 'error' ? 'alert-circle' : 'check-circle'}" class="me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        alertContainer.insertBefore(alertDiv, alertContainer.firstChild);
        
        // Re-initialize feather icons
        if (window.feather) {
            feather.replace();
        }
        
        // Auto-dismiss after 5 seconds
        setTimeout(function() {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

/**
 * Format numbers for display
 */
function formatNumber(num, precision = 2) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(precision) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(precision) + 'k';
    } else if (num < 0.001) {
        return num.toExponential(precision);
    } else {
        return num.toFixed(precision);
    }
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function() {
            showAlert('Copied to clipboard!', 'success');
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {
            document.execCommand('copy');
            showAlert('Copied to clipboard!', 'success');
        } catch (err) {
            showAlert('Failed to copy to clipboard', 'error');
        }
        document.body.removeChild(textArea);
    }
}

/**
 * Initialize copy buttons if they exist
 */
document.addEventListener('DOMContentLoaded', function() {
    const copyButtons = document.querySelectorAll('.copy-btn');
    copyButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            const text = this.getAttribute('data-copy');
            if (text) {
                copyToClipboard(text);
            }
        });
    });
});

/**
 * Smooth scroll to element
 */
function scrollToElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

/**
 * Initialize smooth scrolling for anchor links
 */
document.addEventListener('DOMContentLoaded', function() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            scrollToElement(targetId);
        });
    });
});

/**
 * Auto-refresh for training status (if on results page)
 */
function checkTrainingStatus() {
    const resultsPage = document.querySelector('[data-page="results"]');
    if (resultsPage) {
        // Check if model is being retrained
        fetch('/api/training-status')
            .then(response => response.json())
            .then(data => {
                if (data.is_training) {
                    showAlert('Model is being retrained with your feedback...', 'info');
                    setTimeout(checkTrainingStatus, 5000); // Check again in 5 seconds
                }
            })
            .catch(error => {
                console.log('Training status check failed:', error);
            });
    }
}

// Initialize training status check
document.addEventListener('DOMContentLoaded', checkTrainingStatus);
