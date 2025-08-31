import React, { useState } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera } from '@react-three/drei';
import { Upload, Download, Settings, Zap } from 'lucide-react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

// 3D Model Viewer Component
const ModelViewer = ({ modelUrl }) => {
  if (!modelUrl) {
    return (
      <div className="w-full h-64 bg-gray-100 rounded-lg flex items-center justify-center">
        <p className="text-gray-500">3D preview will appear here</p>
      </div>
    );
  }

  return (
    <div className="w-full h-64 bg-gray-900 rounded-lg overflow-hidden">
      <Canvas>
        <PerspectiveCamera makeDefault position={[0, 0, 5]} />
        <ambientLight intensity={0.4} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
        <OrbitControls enablePan={true} enableZoom={true} enableRotate={true} />
        
        {/* 3D model would be loaded here */}
        <mesh>
          <boxGeometry args={[1, 1, 1]} />
          <meshStandardMaterial color="hotpink" />
        </mesh>
      </Canvas>
    </div>
  );
};

// Generation Form Component
const GenerationForm = ({ onGenerate, isLoading }) => {
  const [prompt, setPrompt] = useState('');
  const [format, setFormat] = useState('obj');
  const [maxTriangles, setMaxTriangles] = useState(10000);
  const [guidanceScale, setGuidanceScale] = useState(15.0);

  const handleSubmit = (e) => {
    e.preventDefault();
    onGenerate({
      prompt,
      target_format: format,
      max_triangles: maxTriangles,
      guidance_scale: guidanceScale
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Describe your 3D object
        </label>
        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="e.g., a medieval sword with golden handle and ruby gem"
          className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          rows={3}
          required
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Export Format
          </label>
          <select
            value={format}
            onChange={(e) => setFormat(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="obj">OBJ (Recommended)</option>
            <option value="fbx">FBX</option>
            <option value="gltf">GLTF</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Max Triangles
          </label>
          <input
            type="number"
            value={maxTriangles}
            onChange={(e) => setMaxTriangles(parseInt(e.target.value))}
            min={100}
            max={10000}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Guidance Scale
          </label>
          <input
            type="number"
            value={guidanceScale}
            onChange={(e) => setGuidanceScale(parseFloat(e.target.value))}
            min={1}
            max={30}
            step={0.5}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading || !prompt}
        className="w-full flex items-center justify-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isLoading ? (
          <>
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
            Generating...
          </>
        ) : (
          <>
            <Zap className="h-4 w-4 mr-2" />
            Generate 3D Model
          </>
        )}
      </button>
    </form>
  );
};

// Job Status Component
const JobStatus = ({ job }) => {
  if (!job) return null;

  const statusColors = {
    queued: 'bg-yellow-100 text-yellow-800',
    processing: 'bg-blue-100 text-blue-800',
    completed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800'
  };

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-medium text-gray-900">Generation Status</h3>
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusColors[job.status]}`}>
          {job.status.toUpperCase()}
        </span>
      </div>

      {job.status === 'processing' && (
        <div className="mb-4">
          <div className="flex justify-between text-sm text-gray-600 mb-1">
            <span>Progress</span>
            <span>{Math.round((job.progress || 0) * 100)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${(job.progress || 0) * 100}%` }}
            ></div>
          </div>
        </div>
      )}

      {job.status === 'completed' && job.result && job.result.success && (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="font-medium">Triangles:</span> {job.result.triangle_count}
            </div>
            <div>
              <span className="font-medium">Vertices:</span> {job.result.vertex_count}
            </div>
            <div>
              <span className="font-medium">Watertight:</span> {job.result.is_watertight ? 'Yes' : 'No'}
            </div>
            <div>
              <span className="font-medium">Volume:</span> {job.result.volume.toFixed(3)}
            </div>
          </div>
          
          <a
            href={`${API_BASE}/${job.result.output_path}`}
            download
            className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700"
          >
            <Download className="h-4 w-4 mr-2" />
            Download Model
          </a>
        </div>
      )}

      {job.status === 'failed' && (
        <div className="text-red-600 text-sm">
          <p>Generation failed: {job.error}</p>
        </div>
      )}
    </div>
  );
};

// Main App Component
const App = () => {
  const [currentJob, setCurrentJob] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [modelUrl, setModelUrl] = useState(null);

  const pollJobStatus = async (jobId) => {
    try {
      const response = await axios.get(`${API_BASE}/api/jobs/${jobId}`);
      const job = response.data;
      setCurrentJob(job);

      if (job.status === 'completed') {
        setIsLoading(false);
        if (job.result && job.result.success) {
          setModelUrl(job.result.output_path);
        }
      } else if (job.status === 'failed') {
        setIsLoading(false);
      } else {
        // Continue polling
        setTimeout(() => pollJobStatus(jobId), 2000);
      }
    } catch (error) {
      console.error('Error polling job status:', error);
      setIsLoading(false);
    }
  };

  const handleGenerate = async (formData) => {
    setIsLoading(true);
    setCurrentJob(null);
    setModelUrl(null);

    try {
      const response = await axios.post(`${API_BASE}/api/generate`, formData);
      const { job_id } = response.data;
      
      // Start polling for job status
      pollJobStatus(job_id);
    } catch (error) {
      console.error('Error starting generation:', error);
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            🎮 ShapeForge for Roblox
          </h1>
          <p className="text-xl text-gray-600">
            Generate 3D models from text for your Roblox games
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column - Form */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-medium text-gray-900 mb-4">
                Create Your 3D Model
              </h2>
              <GenerationForm onGenerate={handleGenerate} isLoading={isLoading} />
            </div>

            {/* Usage Tips */}
            <div className="bg-blue-50 rounded-lg p-6">
              <h3 className="text-lg font-medium text-blue-900 mb-3">💡 Tips for Better Results</h3>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• Be specific about colors, materials, and style</li>
                <li>• Mention if you want "low-poly" or "game-ready" style</li>
                <li>• Include size references like "handheld" or "building-sized"</li>
                <li>• Keep descriptions concise but descriptive</li>
              </ul>
            </div>
          </div>

          {/* Right Column - Preview and Status */}
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-medium text-gray-900 mb-4">
                3D Preview
              </h2>
              <ModelViewer modelUrl={modelUrl} />
            </div>

            {currentJob && <JobStatus job={currentJob} />}

            {/* Roblox Integration Info */}
            <div className="bg-green-50 rounded-lg p-6">
              <h3 className="text-lg font-medium text-green-900 mb-3">🎯 Roblox Integration</h3>
              <div className="text-sm text-green-800 space-y-2">
                <p><strong>To import to Roblox Studio:</strong></p>
                <ol className="list-decimal list-inside space-y-1">
                  <li>Download your generated model</li>
                  <li>Open Roblox Studio</li>
                  <li>Go to Avatar tab → 3D Importer</li>
                  <li>Select your downloaded file</li>
                  <li>Click Import!</li>
                </ol>
                <p className="mt-3 text-xs text-green-600">
                  ✅ All models are automatically optimized for Roblox requirements
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;