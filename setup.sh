# setup.sh - Setup script for the project
#!/bin/bash

echo "Setting up FastAPI Server..."

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate  # Linux/Mac
# For Windows: venv\Scripts\activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directory structure..."
mkdir -p static/{html,css,js,img,audio,workspace,uploads}
mkdir -p app/{routes,utils}

# Create empty __init__.py files
touch app/__init__.py
touch app/routes/__init__.py
touch app/utils/__init__.py

# Create sample HTML file
cat > static/html/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FastAPI Server</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <div class="container">
        <h1>FastAPI Server</h1>
        <p>Your FastAPI server is running successfully!</p>
        
        <div class="upload-section">
            <h2>Upload Image</h2>
            <input type="file" id="fileInput" accept="image/*" multiple>
            <button onclick="uploadFiles()">Upload</button>
            <div id="uploadResult"></div>
        </div>
        
        <div class="files-section">
            <h2>Uploaded Files</h2>
            <button onclick="listFiles()">Refresh File List</button>
            <div id="filesList"></div>
        </div>
    </div>
    
    <script src="/static/js/main.js"></script>
</body>
</html>
EOF

# Create sample CSS file
cat > static/css/style.css << 'EOF'
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f4f4f4;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

h1 {
    text-align: center;
    color: #2c3e50;
    margin-bottom: 30px;
}

.upload-section, .files-section {
    background: white;
    padding: 20px;
    margin: 20px 0;
    border-radius: 8px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}

h2 {
    color: #34495e;
    margin-bottom: 15px;
}

input[type="file"] {
    margin: 10px 0;
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    width: 100%;
}

button {
    background: #3498db;
    color: white;
    padding: 10px 20px;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    margin: 5px;
}

button:hover {
    background: #2980b9;
}

#uploadResult, #filesList {
    margin-top: 20px;
    padding: 15px;
    background: #ecf0f1;
    border-radius: 4px;
}

.file-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px;
    border: 1px solid #ddd;
    margin: 5px 0;
    border-radius: 4px;
    background: white;
}

.file-info {
    flex: 1;
}

.file-actions {
    display: flex;
    gap: 10px;
}

.delete-btn {
    background: #e74c3c;
    font-size: 12px;
    padding: 5px 10px;
}

.delete-btn:hover {
    background: #c0392b;
}

.success {
    color: #27ae60;
    background: #d5f4e6;
    padding: 10px;
    border-radius: 4px;
    margin: 10px 0;
}

.error {
    color: #e74c3c;
    background: #fadbd8;
    padding: 10px;
    border-radius: 4px;
    margin: 10px 0;
}
EOF

# Create sample JavaScript file
cat > static/js/main.js << 'EOF'
const API_BASE = '/api/v1';

async function uploadFiles() {
    const fileInput = document.getElementById('fileInput');
    const uploadResult = document.getElementById('uploadResult');
    
    if (!fileInput.files.length) {
        uploadResult.innerHTML = '<div class="error">Please select files to upload</div>';
        return;
    }
    
    const formData = new FormData();
    
    if (fileInput.files.length === 1) {
        formData.append('file', fileInput.files[0]);
        
        try {
            const response = await fetch(`${API_BASE}/upload`, {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (response.ok) {
                uploadResult.innerHTML = `
                    <div class="success">
                        <h3>Upload Successful!</h3>
                        <p><strong>File:</strong> ${result.original_filename}</p>
                        <p><strong>Size:</strong> ${formatFileSize(result.file_size)}</p>
                        <p><strong>Dimensions:</strong> ${result.image_info.width}x${result.image_info.height}</p>
                        <p><strong>Format:</strong> ${result.image_info.format}</p>
                        <img src="${result.file_path}" alt="Uploaded image" style="max-width: 200px; margin-top: 10px;">
                    </div>
                `;
                listFiles(); // Refresh file list
            } else {
                uploadResult.innerHTML = `<div class="error">Error: ${result.detail}</div>`;
            }
        } catch (error) {
            uploadResult.innerHTML = `<div class="error">Error uploading file: ${error.message}</div>`;
        }
    } else {
        // Multiple files
        Array.from(fileInput.files).forEach(file => {
            formData.append('files', file);
        });
        
        try {
            const response = await fetch(`${API_BASE}/upload/multiple`, {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (response.ok) {
                let html = '<div class="success"><h3>Upload Results:</h3>';
                result.results.forEach(file => {
                    if (file.status === 'success') {
                        html += `
                            <div style="margin: 10px 0; padding: 10px; border: 1px solid #27ae60; border-radius: 4px;">
                                <p><strong>✓ ${file.filename}</strong></p>
                                <p>Size: ${formatFileSize(file.file_size)}</p>
                                <img src="${file.file_path}" alt="Uploaded image" style="max-width: 150px; margin-top: 5px;">
                            </div>
                        `;
                    } else {
                        html += `
                            <div style="margin: 10px 0; padding: 10px; border: 1px solid #e74c3c; border-radius: 4px;">
                                <p><strong>✗ ${file.filename}</strong></p>
                                <p>Error: ${file.error}</p>
                            </div>
                        `;
                    }
                });
                html += '</div>';
                uploadResult.innerHTML = html;
                listFiles(); // Refresh file list
            } else {
                uploadResult.innerHTML = `<div class="error">Error: ${result.detail}</div>`;
            }
        } catch (error) {
            uploadResult.innerHTML = `<div class="error">Error uploading files: ${error.message}</div>`;
        }
    }
    
    fileInput.value = ''; // Clear file input
}

async function listFiles() {
    const filesList = document.getElementById('filesList');
    
    try {
        const response = await fetch(`${API_BASE}/uploads`);
        const result = await response.json();
        
        if (response.ok && result.files.length > 0) {
            let html = '<h3>Uploaded Files:</h3>';
            result.files.forEach(file => {
                html += `
                    <div class="file-item">
                        <div class="file-info">
                            <strong>${file.filename}</strong><br>
                            <small>Size: ${formatFileSize(file.file_size)} | Created: ${new Date(file.created_at * 1000).toLocaleString()}</small><br>
                            <img src="${file.file_path}" alt="${file.filename}" style="max-width: 100px; margin-top: 5px;">
                        </div>
                        <div class="file-actions">
                            <button onclick="window.open('${file.file_path}', '_blank')">View</button>
                            <button class="delete-btn" onclick="deleteFile('${file.filename}')">Delete</button>
                        </div>
                    </div>
                `;
            });
            filesList.innerHTML = html;
        } else {
            filesList.innerHTML = '<p>No files uploaded yet.</p>';
        }
    } catch (error) {
        filesList.innerHTML = `<div class="error">Error loading files: ${error.message}</div>`;
    }
}

async function deleteFile(filename) {
    if (!confirm(`Are you sure you want to delete ${filename}?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/upload/${filename}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('File deleted successfully');
            listFiles(); // Refresh file list
        } else {
            alert(`Error deleting file: ${result.detail}`);
        }
    } catch (error) {
        alert(`Error deleting file: ${error.message}`);
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Load file list on page load
document.addEventListener('DOMContentLoaded', listFiles);
EOF

echo "Setup complete!"
echo ""
echo "To run the server:"
echo "1. Activate virtual environment: source venv/bin/activate (Linux/Mac) or venv\\Scripts\\activate (Windows)"
echo "2. Run development server: python run.py"
echo "3. Or use uvicorn directly: uvicorn app.main:app --reload"
echo ""
echo "Access the server at: http://localhost:8000"
echo "API documentation at: http://localhost:8000/docs"
echo "Sample frontend at: http://localhost:8000/static/html/index.html"

# Development start script
cat > start_dev.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
export ENVIRONMENT=development
python run.py
EOF

# Production start script
cat > start_prod.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
export ENVIRONMENT=production
python run.py
EOF

# Windows batch files
cat > start_dev.bat << 'EOF'
@echo off
call venv\Scripts\activate
set ENVIRONMENT=development
python run.py
EOF

cat > start_prod.bat << 'EOF'
@echo off
call venv\Scripts\activate
set ENVIRONMENT=production
python run.py
EOF

chmod +x setup.sh start_dev.sh start_prod.sh
