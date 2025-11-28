from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import time
import json
import requests
import threading
import logging
from urllib.parse import quote

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Global storage for jobs
jobs = {}
outputs = {}

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create necessary directories
os.makedirs('outputs', exist_ok=True)
os.makedirs('temp', exist_ok=True)

# FREE AI API ENDPOINTS - NO API KEY REQUIRED!
POLLINATIONS_IMAGE_API = "https://image.pollinations.ai/prompt/{prompt}"

@app.route('/')
def index():
    """API information endpoint"""
    return jsonify({
        'name': 'GetKing AI Studio Backend - Production Ready',
        'status': 'running',
        'version': '2.0.0',
        'ai_provider': 'Pollinations AI (100% FREE)',
        'endpoints': {
            'health': '/health',
            'text_to_image': '/api/text-to-image',
            'text_to_video': '/api/text-to-video',
            'jobs': '/api/jobs',
            'status': '/api/status'
        }
    })

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'message': 'Python backend server is running with REAL AI',
        'status': 'ok',
        'ai_provider': 'Pollinations AI',
        'timestamp': time.time(),
        'version': '2.0.0'
    })

@app.route('/api/text-to-image', methods=['POST'])
def text_to_image():
    """Text to image generation endpoint using Pollinations AI"""
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({
                'success': False,
                'error': 'Prompt is required'
            }), 400
        
        # Create job
        job_id = f"job_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        
        # Create job entry
        jobs[job_id] = {
            'id': job_id,
            'type': 'text-to-image',
            'prompt': data.get('prompt'),
            'settings': data.get('settings', {}),
            'status': 'queued',
            'progress': 0,
            'created_at': time.time(),
            'updated_at': time.time(),
            'result': None,
            'error': None
        }
        
        # Start processing in background
        threading.Thread(target=process_text_to_image_real, args=(job_id,)).start()
        
        return jsonify({
            'success': True,
            'job_id': job_id,
            'message': 'Text-to-image job queued successfully (Using Pollinations AI)'
        })
        
    except Exception as e:
        logger.error(f"Error in text_to_image: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def process_text_to_image_real(job_id):
    """Process text to image job using REAL Pollinations AI API"""
    try:
        # Update status to processing
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['progress'] = 10
        
        prompt = jobs[job_id]['prompt']
        
        # Build Pollinations AI URL with proper encoding
        width = jobs[job_id]['settings'].get('width', 1024)
        height = jobs[job_id]['settings'].get('height', 1024)
        seed = jobs[job_id]['settings'].get('seed', -1)
        
        # Proper URL encoding
        encoded_prompt = quote(prompt, safe='')
        api_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"
        
        logger.info(f"Calling Pollinations AI: {api_url}")
        
        jobs[job_id]['progress'] = 30
        
        # Call Pollinations AI API
        response = requests.get(api_url, timeout=60)
        
        if response.status_code == 200:
            jobs[job_id]['progress'] = 60
            
            # Save the generated image
            output_filename = f"generated_image_{job_id}.png"
            output_path = os.path.join('outputs', output_filename)
            
            # Save image from response
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            jobs[job_id]['progress'] = 90
            
            # Update job with result
            jobs[job_id]['status'] = 'completed'
            jobs[job_id]['progress'] = 100
            jobs[job_id]['result'] = {
                'filename': output_filename,
                'path': output_path,
                'url': f'/api/outputs/{output_filename}',
                'size': len(response.content),
                'ai_provider': 'Pollinations AI'
            }
            jobs[job_id]['updated_at'] = time.time()
            
            logger.info(f"Text-to-image job {job_id} completed successfully")
        else:
            raise Exception(f"Pollinations AI API returned status code: {response.status_code}")
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)
        jobs[job_id]['updated_at'] = time.time()

@app.route('/api/text-to-video', methods=['POST'])
def text_to_video():
    """Text to video generation endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({
                'success': False,
                'error': 'Prompt is required'
            }), 400
        
        # Create job
        job_id = f"job_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        
        jobs[job_id] = {
            'id': job_id,
            'type': 'text-to-video',
            'prompt': data.get('prompt'),
            'settings': data.get('settings', {}),
            'status': 'queued',
            'progress': 0,
            'created_at': time.time(),
            'updated_at': time.time(),
            'result': None,
            'error': None
        }
        
        # Start processing
        threading.Thread(target=process_text_to_video_placeholder, args=(job_id,)).start()
        
        return jsonify({
            'success': True,
            'job_id': job_id,
            'message': 'Text-to-video job queued successfully'
        })
        
    except Exception as e:
        logger.error(f"Error in text_to_video: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def process_text_to_video_placeholder(job_id):
    """Placeholder for text-to-video processing"""
    try:
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['progress'] = 50
        time.sleep(2)
        
        jobs[job_id]['status'] = 'completed'
        jobs[job_id]['progress'] = 100
        jobs[job_id]['result'] = {
            'message': 'Video generation feature coming soon!',
            'note': 'Currently generating preview images with Pollinations AI'
        }
        jobs[job_id]['updated_at'] = time.time()
        
    except Exception as e:
        logger.error(f"Error processing video job {job_id}: {str(e)}")
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs"""
    return jsonify({
        'success': True,
        'count': len(jobs),
        'jobs': list(jobs.values())
    })

@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get specific job"""
    if job_id not in jobs:
        return jsonify({
            'success': False,
            'error': 'Job not found'
        }), 404
    
    return jsonify({
        'success': True,
        'job': jobs[job_id]
    })

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get backend status"""
    return jsonify({
        'success': True,
        'status': 'running',
        'ai_provider': 'Pollinations AI (FREE)',
        'active_jobs': len([j for j in jobs.values() if j['status'] in ['queued', 'processing']]),
        'completed_jobs': len([j for j in jobs.values() if j['status'] == 'completed']),
        'failed_jobs': len([j for j in jobs.values() if j['status'] == 'failed']),
        'total_jobs': len(jobs),
        'timestamp': time.time()
    })

@app.route('/api/outputs/<filename>', methods=['GET'])
def get_output_file(filename):
    """Download output file"""
    file_path = os.path.join('outputs', filename)
    
    if not os.path.exists(file_path):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    return send_file(file_path, as_attachment=True)

# Production startup
if __name__ == '__main__':
    print("🚀 Starting GetKing AI Studio Backend for Render.com...")
    
    # Get port from Render.com environment
    port = int(os.environ.get('PORT', 5000))
    
    print(f"📍 Running on port: {port}")
    print("🎨 AI Provider: Pollinations AI (100% FREE)")
    print("✅ Production mode enabled")
    
    # Run in production mode
    app.run(host='0.0.0.0', port=port, debug=False)