"""
ShapeForge for Roblox - Core Application
Text-to-3D generation pipeline using Shap-E for Roblox compatibility
"""

import os
import asyncio
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from pathlib import Path

import torch
import numpy as np
import trimesh
from shap_e.diffusion.sample import sample_latents
from shap_e.diffusion.gaussian_diffusion import diffusion_from_config
from shap_e.models.download import load_model, load_config
from shap_e.util.notebooks import create_pan_cameras, decode_latent_images, gif_widget
from shap_e.util.notebooks import decode_latent_mesh

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class GenerationConfig:
    """Configuration for 3D model generation"""
    guidance_scale: float = 15.0
    batch_size: int = 1
    num_inference_steps: int = 64
    max_triangles: int = 10000
    ensure_watertight: bool = True
    target_format: str = "fbx"

class ShapEGenerator:
    """Shap-E text-to-3D generation pipeline"""
    
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Load models
        self._load_models()
    
    def _load_models(self):
        """Load Shap-E models"""
        try:
            logger.info("Loading Shap-E models...")
            self.xm = load_model('transmitter', device=self.device)
            self.model = load_model('text300M', device=self.device)
            self.diffusion = diffusion_from_config(load_config('diffusion'))
            logger.info("Models loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load models: {e}")
            raise
    
    def generate_from_text(self, prompt: str, config: GenerationConfig = None) -> trimesh.Trimesh:
        """
        Generate 3D model from text prompt
        
        Args:
            prompt: Text description of the 3D object
            config: Generation configuration
            
        Returns:
            Generated 3D mesh
        """
        if config is None:
            config = GenerationConfig()
        
        logger.info(f"Generating 3D model for prompt: '{prompt}'")
        
        try:
            # Generate latents
            latents = sample_latents(
                batch_size=config.batch_size,
                model=self.model,
                diffusion=self.diffusion,
                guidance_scale=config.guidance_scale,
                model_kwargs=dict(texts=[prompt] * config.batch_size),
                progress=True,
                clip_denoised=True,
                use_fp16=True,
                use_karras=True,
                karras_steps=config.num_inference_steps,
                sigma_min=1e-3,
                sigma_max=160,
                s_churn=0,
            )
            
            # Decode to mesh
            mesh = decode_latent_mesh(self.xm, latents[0]).tri_mesh()
            
            # Convert to trimesh for processing
            vertices = mesh.verts.detach().cpu().numpy()
            faces = mesh.faces.detach().cpu().numpy()
            
            trimesh_obj = trimesh.Trimesh(vertices=vertices, faces=faces)
            
            logger.info(f"Generated mesh with {len(vertices)} vertices and {len(faces)} faces")
            return trimesh_obj
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise

class RobloxMeshOptimizer:
    """Optimize 3D meshes for Roblox compatibility"""
    
    def __init__(self):
        self.max_triangles = 10000
    
    def optimize(self, mesh: trimesh.Trimesh, max_triangles: int = None) -> trimesh.Trimesh:
        """
        Optimize mesh for Roblox requirements
        
        Args:
            mesh: Input mesh
            max_triangles: Maximum triangle count (default: 10000)
            
        Returns:
            Optimized mesh
        """
        if max_triangles is None:
            max_triangles = self.max_triangles
        
        logger.info(f"Optimizing mesh (current triangles: {len(mesh.faces)})")
        
        # Fix mesh issues
        mesh = self._fix_mesh_issues(mesh)
        
        # Reduce triangles if necessary
        if len(mesh.faces) > max_triangles:
            mesh = self._reduce_triangles(mesh, max_triangles)
        
        # Ensure watertight
        mesh = self._ensure_watertight(mesh)
        
        # Validate for Roblox
        self._validate_for_roblox(mesh)
        
        logger.info(f"Optimization complete (final triangles: {len(mesh.faces)})")
        return mesh
    
    def _fix_mesh_issues(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """Fix common mesh issues"""
        # Remove duplicate vertices
        mesh.remove_duplicate_faces()
        mesh.remove_degenerate_faces()
        
        # Fix normals
        mesh.fix_normals()
        
        # Remove unreferenced vertices
        mesh.remove_unreferenced_vertices()
        
        return mesh
    
    def _reduce_triangles(self, mesh: trimesh.Trimesh, target_count: int) -> trimesh.Trimesh:
        """Reduce triangle count using simplification"""
        try:
            # Calculate reduction ratio
            current_count = len(mesh.faces)
            ratio = target_count / current_count
            
            logger.info(f"Reducing triangles from {current_count} to {target_count} (ratio: {ratio:.3f})")
            
            # Use trimesh simplification
            simplified = mesh.simplify_quadratic_decimation(target_count)
            
            return simplified
        except Exception as e:
            logger.warning(f"Triangle reduction failed: {e}. Using original mesh.")
            return mesh
    
    def _ensure_watertight(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """Ensure mesh is watertight"""
        if not mesh.is_watertight:
            logger.warning("Mesh is not watertight, attempting to fix...")
            mesh.fill_holes()
            
            if not mesh.is_watertight:
                logger.warning("Could not make mesh watertight")
        
        return mesh
    
    def _validate_for_roblox(self, mesh: trimesh.Trimesh):
        """Validate mesh meets Roblox requirements"""
        issues = []
        
        # Check triangle count
        if len(mesh.faces) > self.max_triangles:
            issues.append(f"Too many triangles: {len(mesh.faces)} > {self.max_triangles}")
        
        # Check if watertight
        if not mesh.is_watertight:
            issues.append("Mesh is not watertight")
        
        # Check volume
        if mesh.volume <= 0:
            issues.append("Mesh has no volume")
        
        # Check for degenerate faces
        if len(mesh.degenerate_faces()) > 0:
            issues.append(f"Contains {len(mesh.degenerate_faces())} degenerate faces")
        
        if issues:
            logger.warning(f"Roblox validation issues: {', '.join(issues)}")
        else:
            logger.info("Mesh passes Roblox validation")

class RobloxExportPipeline:
    """Export pipeline for Roblox-compatible formats"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def export_fbx(self, mesh: trimesh.Trimesh, filename: str) -> str:
        """Export mesh as FBX file"""
        output_path = self.output_dir / f"{filename}.fbx"
        
        try:
            # Export using trimesh (will use available FBX exporter)
            mesh.export(str(output_path))
            logger.info(f"Exported FBX: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"FBX export failed: {e}")
            # Fallback to OBJ
            return self.export_obj(mesh, filename)
    
    def export_obj(self, mesh: trimesh.Trimesh, filename: str) -> str:
        """Export mesh as OBJ file"""
        output_path = self.output_dir / f"{filename}.obj"
        
        try:
            mesh.export(str(output_path))
            logger.info(f"Exported OBJ: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"OBJ export failed: {e}")
            raise
    
    def export_gltf(self, mesh: trimesh.Trimesh, filename: str) -> str:
        """Export mesh as GLTF file"""
        output_path = self.output_dir / f"{filename}.gltf"
        
        try:
            mesh.export(str(output_path))
            logger.info(f"Exported GLTF: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"GLTF export failed: {e}")
            raise

class ShapeForgeApp:
    """Main application class"""
    
    def __init__(self):
        self.generator = ShapEGenerator()
        self.optimizer = RobloxMeshOptimizer()
        self.exporter = RobloxExportPipeline()
    
    def generate_for_roblox(
        self, 
        prompt: str, 
        filename: str = None,
        config: GenerationConfig = None
    ) -> Dict[str, Any]:
        """
        Complete pipeline: text → 3D model → Roblox-optimized export
        
        Args:
            prompt: Text description
            filename: Output filename (auto-generated if None)
            config: Generation configuration
            
        Returns:
            Dictionary with generation results and file paths
        """
        if filename is None:
            filename = prompt.replace(" ", "_").replace(",", "")[:50]
        
        if config is None:
            config = GenerationConfig()
        
        try:
            # Generate 3D model
            mesh = self.generator.generate_from_text(prompt, config)
            
            # Optimize for Roblox
            optimized_mesh = self.optimizer.optimize(mesh, config.max_triangles)
            
            # Export in requested format
            if config.target_format.lower() == "fbx":
                output_path = self.exporter.export_fbx(optimized_mesh, filename)
            elif config.target_format.lower() == "obj":
                output_path = self.exporter.export_obj(optimized_mesh, filename)
            elif config.target_format.lower() == "gltf":
                output_path = self.exporter.export_gltf(optimized_mesh, filename)
            else:
                raise ValueError(f"Unsupported format: {config.target_format}")
            
            return {
                "success": True,
                "prompt": prompt,
                "filename": filename,
                "output_path": output_path,
                "triangle_count": len(optimized_mesh.faces),
                "vertex_count": len(optimized_mesh.vertices),
                "is_watertight": optimized_mesh.is_watertight,
                "volume": float(optimized_mesh.volume)
            }
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "prompt": prompt
            }

if __name__ == "__main__":
    # Example usage
    app = ShapeForgeApp()
    
    # Generate a simple object
    result = app.generate_for_roblox(
        prompt="a simple wooden chair",
        config=GenerationConfig(target_format="obj")
    )
    
    print(f"Generation result: {result}")