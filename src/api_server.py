"""
FastAPI backend for ShapeForge Roblox app
Provides REST API endpoints for text-to-3D generation
"""

import os
import asyncio
import uuid
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel
import uvicorn

from shapeforge_core import ShapeForgeApp, GenerationConfig

# API Models
class GenerationRequest(BaseModel):
    prompt: str
    guidance_scale: Optional[float] = 15.0
    max_triangles: Optional[int] = 10000
    target_format: Optional[str] = "obj"
    filename: Optional[str] = None

class GenerationResponse(BaseModel):
    job_id: str
    status: str
    message: str

class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: Optional[float] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

# Global storage for job tracking
jobs_storage = {}

# Initialize FastAPI app
app = FastAPI(
    title="ShapeForge for Roblox",
    description="Text-to-3D generation API for Roblox-compatible models",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/output", StaticFiles(directory="output"), name="output")

# Initialize ShapeForge app
shapeforge_app = None

def get_shapeforge_app():
    """Lazy initialization of ShapeForge app"""
    global shapeforge_app
    if shapeforge_app is None:
        shapeforge_app = ShapeForgeApp()
    return shapeforge_app

async def generate_3d_model_task(job_id: str, request_data: GenerationRequest):
    """Background task for 3D model generation"""
    try:
        # Update job status
        jobs_storage[job_id]["status"] = "processing"
        jobs_storage[job_id]["progress"] = 0.1
        
        # Create generation config
        config = GenerationConfig(
            guidance_scale=request_data.guidance_scale,
            max_triangles=request_data.max_triangles,
            target_format=request_data.target_format
        )
        
        # Update progress
        jobs_storage[job_id]["progress"] = 0.3
        
        # Generate model
        app_instance = get_shapeforge_app()
        result = app_instance.generate_for_roblox(
            prompt=request_data.prompt,
            filename=request_data.filename,
            config=config
        )
        
        # Update job with result
        jobs_storage[job_id]["status"] = "completed" if result["success"] else "failed"
        jobs_storage[job_id]["progress"] = 1.0
        jobs_storage[job_id]["result"] = result
        jobs_storage[job_id]["completed_at"] = datetime.now()
        
        if not result["success"]:
            jobs_storage[job_id]["error"] = result.get("error", "Unknown error")
            
    except Exception as e:
        jobs_storage[job_id]["status"] = "failed"
        jobs_storage[job_id]["error"] = str(e)
        jobs_storage[job_id]["completed_at"] = datetime.now()

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ShapeForge for Roblox</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f0f2f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .header { text-align: center; margin-bottom: 30px; }
            .form-group { margin-bottom: 20px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, textarea, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box; }
            button { background: #4CAF50; color: white; padding: 12px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
            button:hover { background: #45a049; }
            .result { margin-top: 20px; padding: 15px; border-radius: 5px; }
            .success { background: #d4edda; border: 1px solid #c3e6cb; color: #155724; }
            .error { background: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; }
            .loading { background: #d1ecf1; border: 1px solid #bee5eb; color: #0c5460; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎮 ShapeForge for Roblox</h1>
                <p>Generate 3D models from text for Roblox games</p>
            </div>
            
            <form id="generateForm">
                <div class="form-group">
                    <label for="prompt">Describe your 3D object:</label>
                    <textarea id="prompt" name="prompt" rows="3" placeholder="e.g., a medieval sword with golden handle" required></textarea>
                </div>
                
                <div class="form-group">
                    <label for="format">Export Format:</label>
                    <select id="format" name="format">
                        <option value="obj">OBJ (Recommended)</option>
                        <option value="fbx">FBX</option>
                        <option value="gltf">GLTF</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="triangles">Max Triangles (Roblox limit: 10,000):</label>
                    <input type="number" id="triangles" name="triangles" value="10000" min="100" max="10000">
                </div>
                
                <button type="submit">Generate 3D Model</button>
            </form>
            
            <div id="result"></div>
        </div>
        
        <script>
            document.getElementById('generateForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const formData = new FormData(e.target);
                const data = {
                    prompt: formData.get('prompt'),
                    target_format: formData.get('format'),
                    max_triangles: parseInt(formData.get('triangles'))
                };
                
                const resultDiv = document.getElementById('result');
                resultDiv.innerHTML = '<div class="result loading">🔄 Generating your 3D model... This may take a few minutes.</div>';
                
                try {
                    const response = await fetch('/api/generate', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    
                    const result = await response.json();
                    
                    if (response.ok) {
                        // Poll for job completion
                        pollJobStatus(result.job_id);
                    } else {
                        resultDiv.innerHTML = `<div class="result error">❌ Error: ${result.detail}</div>`;
                    }
                } catch (error) {
                    resultDiv.innerHTML = `<div class="result error">❌ Network error: ${error.message}</div>`;
                }
            });
            
            async function pollJobStatus(jobId) {
                const resultDiv = document.getElementById('result');
                
                const poll = async () => {
                    try {
                        const response = await fetch(`/api/jobs/${jobId}`);
                        const job = await response.json();
                        
                        if (job.status === 'completed') {
                            if (job.result.success) {
                                resultDiv.innerHTML = `
                                    <div class="result success">
                                        ✅ Success! Your 3D model is ready.<br>
                                        <strong>Triangles:</strong> ${job.result.triangle_count}<br>
                                        <strong>Vertices:</strong> ${job.result.vertex_count}<br>
                                        <strong>Watertight:</strong> ${job.result.is_watertight ? 'Yes' : 'No'}<br>
                                        <a href="${job.result.output_path}" download>📥 Download Model</a>
                                    </div>
                                `;
                            } else {
                                resultDiv.innerHTML = `<div class="result error">❌ Generation failed: ${job.result.error}</div>`;
                            }
                        } else if (job.status === 'failed') {
                            resultDiv.innerHTML = `<div class="result error">❌ Generation failed: ${job.error}</div>`;
                        } else {
                            // Still processing
                            const progress = Math.round((job.progress || 0) * 100);
                            resultDiv.innerHTML = `<div class="result loading">🔄 Processing... ${progress}%</div>`;
                            setTimeout(poll, 2000);
                        }
                    } catch (error) {
                        resultDiv.innerHTML = `<div class="result error">❌ Error checking status: ${error.message}</div>`;
                    }
                };
                
                poll();
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/api/generate", response_model=GenerationResponse)
async def generate_3d_model(request: GenerationRequest, background_tasks: BackgroundTasks):
    """Start 3D model generation job"""
    job_id = str(uuid.uuid4())
    
    # Store job info
    jobs_storage[job_id] = JobStatus(
        job_id=job_id,
        status="queued",
        created_at=datetime.now()
    ).dict()
    
    # Start background task
    background_tasks.add_task(generate_3d_model_task, job_id, request)
    
    return GenerationResponse(
        job_id=job_id,
        status="queued",
        message="3D model generation started"
    )

@app.get("/api/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get job status and results"""
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatus(**jobs_storage[job_id])

@app.get("/api/jobs")
async def list_jobs():
    """List all jobs"""
    return {"jobs": list(jobs_storage.values())}

@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job"""
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del jobs_storage[job_id]
    return {"message": "Job deleted"}

@app.get("/favicon.ico")
async def favicon():
    """Return a simple favicon"""
    # Return a simple 1x1 transparent PNG as favicon
    import base64
    favicon_data = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    )
    return Response(content=favicon_data, media_type="image/png")

@app.get("/api/health")
async def health_check():
    """Health check endpoint for Docker health checks"""
    try:
        # Check if the app is initialized
        if shapeforge_app is None:
            return {"status": "initializing", "timestamp": datetime.now()}
        
        # Check Redis connection if available
        redis_status = "unknown"
        try:
            import redis
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
            r = redis.from_url(redis_url, socket_timeout=1)
            r.ping()
            redis_status = "connected"
        except:
            redis_status = "disconnected"
        
        return {
            "status": "healthy",
            "timestamp": datetime.now(),
            "redis": redis_status,
            "jobs_count": len(jobs_storage),
            "version": "1.0.0"
        }
    except Exception as e:
        return {
            "status": "unhealthy", 
            "timestamp": datetime.now(),
            "error": str(e)
        }

@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download generated model file"""
    file_path = Path("output") / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type='application/octet-stream'
    )

if __name__ == "__main__":
    # Create necessary directories
    Path("output").mkdir(exist_ok=True)
    Path("static").mkdir(exist_ok=True)
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )