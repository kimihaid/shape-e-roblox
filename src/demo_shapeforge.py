"""
Demo version of ShapeForge for testing without Shap-E
Creates simple geometric shapes for demonstration
"""

import os
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from pathlib import Path
import time
import random

import numpy as np
import trimesh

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

class DemoShapeGenerator:
    """Demo shape generator for testing without Shap-E"""
    
    def __init__(self):
        logger.info("Demo generator initialized")
        
        # Predefined shapes for different prompts
        self.shape_templates = {
            "chair": self._create_chair,
            "table": self._create_table,
            "sword": self._create_sword,
            "car": self._create_car,
            "house": self._create_house,
            "tree": self._create_tree,
            "robot": self._create_robot,
            "castle": self._create_castle,
            "default": self._create_cube
        }
    
    def generate_from_text(self, prompt: str, config: GenerationConfig = None) -> trimesh.Trimesh:
        """
        Generate demo 3D model from text prompt
        """
        if config is None:
            config = GenerationConfig()
        
        logger.info(f"Generating demo model for prompt: '{prompt}'")
        
        # Simulate generation time
        time.sleep(2)
        
        # Find best matching shape
        prompt_lower = prompt.lower()
        shape_func = self.shape_templates["default"]
        
        for keyword, func in self.shape_templates.items():
            if keyword in prompt_lower:
                shape_func = func
                break
        
        # Generate the shape
        mesh = shape_func()
        
        # Add some randomness based on prompt
        mesh = self._add_variations(mesh, prompt)
        
        logger.info(f"Generated demo mesh with {len(mesh.vertices)} vertices and {len(mesh.faces)} faces")
        return mesh
    
    def _create_cube(self) -> trimesh.Trimesh:
        """Create a simple cube"""
        return trimesh.creation.box(extents=[2, 2, 2])
    
    def _create_chair(self) -> trimesh.Trimesh:
        """Create a chair-like shape"""
        # Chair seat
        seat = trimesh.creation.box(extents=[1.5, 1.5, 0.1])
        seat.apply_translation([0, 0, 0.8])
        
        # Chair back
        back = trimesh.creation.box(extents=[1.5, 0.1, 1.2])
        back.apply_translation([0, 0.7, 1.4])
        
        # Chair legs
        legs = []
        positions = [[-0.6, -0.6, 0.4], [0.6, -0.6, 0.4], [-0.6, 0.6, 0.4], [0.6, 0.6, 0.4]]
        for pos in positions:
            leg = trimesh.creation.cylinder(radius=0.05, height=0.8)
            leg.apply_translation(pos)
            legs.append(leg)
        
        # Combine all parts
        return trimesh.util.concatenate([seat, back] + legs)
    
    def _create_table(self) -> trimesh.Trimesh:
        """Create a table-like shape"""
        # Table top
        top = trimesh.creation.box(extents=[2, 1.5, 0.1])
        top.apply_translation([0, 0, 1])
        
        # Table legs
        legs = []
        positions = [[-0.8, -0.6, 0.5], [0.8, -0.6, 0.5], [-0.8, 0.6, 0.5], [0.8, 0.6, 0.5]]
        for pos in positions:
            leg = trimesh.creation.cylinder(radius=0.05, height=1)
            leg.apply_translation(pos)
            legs.append(leg)
        
        return trimesh.util.concatenate([top] + legs)
    
    def _create_sword(self) -> trimesh.Trimesh:
        """Create a sword-like shape"""
        # Blade
        blade = trimesh.creation.box(extents=[0.1, 0.05, 1.5])
        blade.apply_translation([0, 0, 0.75])
        
        # Handle
        handle = trimesh.creation.cylinder(radius=0.08, height=0.5)
        handle.apply_translation([0, 0, -0.25])
        
        # Guard
        guard = trimesh.creation.box(extents=[0.5, 0.05, 0.05])
        
        return trimesh.util.concatenate([blade, handle, guard])
    
    def _create_car(self) -> trimesh.Trimesh:
        """Create a car-like shape"""
        # Main body
        body = trimesh.creation.box(extents=[2, 1, 0.5])
        body.apply_translation([0, 0, 0.5])
        
        # Roof
        roof = trimesh.creation.box(extents=[1.2, 0.8, 0.4])
        roof.apply_translation([0, 0, 1])
        
        # Wheels
        wheels = []
        positions = [[-0.7, -0.6, 0.2], [0.7, -0.6, 0.2], [-0.7, 0.6, 0.2], [0.7, 0.6, 0.2]]
        for pos in positions:
            wheel = trimesh.creation.cylinder(radius=0.2, height=0.1)
            wheel.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
            wheel.apply_translation(pos)
            wheels.append(wheel)
        
        return trimesh.util.concatenate([body, roof] + wheels)
    
    def _create_house(self) -> trimesh.Trimesh:
        """Create a house-like shape"""
        # Main structure
        base = trimesh.creation.box(extents=[2, 2, 1.5])
        base.apply_translation([0, 0, 0.75])
        
        # Roof (triangular prism)
        roof_vertices = np.array([
            [-1, -1, 1.5], [1, -1, 1.5], [1, 1, 1.5], [-1, 1, 1.5],  # base
            [0, -1, 2.2], [0, 1, 2.2]  # peak
        ])
        roof_faces = np.array([
            [0, 1, 4], [1, 2, 4], [2, 3, 5], [3, 0, 5],  # sides
            [4, 5, 2], [4, 2, 1], [5, 4, 0], [5, 0, 3]   # triangular ends
        ])
        roof = trimesh.Trimesh(vertices=roof_vertices, faces=roof_faces)
        
        return trimesh.util.concatenate([base, roof])
    
    def _create_tree(self) -> trimesh.Trimesh:
        """Create a tree-like shape"""
        # Trunk
        trunk = trimesh.creation.cylinder(radius=0.2, height=2)
        trunk.apply_translation([0, 0, 1])
        
        # Leaves (sphere)
        leaves = trimesh.creation.icosphere(subdivisions=2, radius=0.8)
        leaves.apply_translation([0, 0, 2.5])
        
        return trimesh.util.concatenate([trunk, leaves])
    
    def _create_robot(self) -> trimesh.Trimesh:
        """Create a robot-like shape"""
        # Body
        body = trimesh.creation.box(extents=[1, 0.8, 1.5])
        body.apply_translation([0, 0, 1])
        
        # Head
        head = trimesh.creation.box(extents=[0.6, 0.6, 0.6])
        head.apply_translation([0, 0, 2])
        
        # Arms
        left_arm = trimesh.creation.cylinder(radius=0.1, height=1)
        left_arm.apply_translation([-0.7, 0, 1.2])
        right_arm = trimesh.creation.cylinder(radius=0.1, height=1)
        right_arm.apply_translation([0.7, 0, 1.2])
        
        # Legs
        left_leg = trimesh.creation.cylinder(radius=0.15, height=1)
        left_leg.apply_translation([-0.3, 0, 0])
        right_leg = trimesh.creation.cylinder(radius=0.15, height=1)
        right_leg.apply_translation([0.3, 0, 0])
        
        return trimesh.util.concatenate([body, head, left_arm, right_arm, left_leg, right_leg])
    
    def _create_castle(self) -> trimesh.Trimesh:
        """Create a castle-like shape"""
        # Main tower
        tower = trimesh.creation.cylinder(radius=0.8, height=3)
        tower.apply_translation([0, 0, 1.5])
        
        # Smaller towers
        towers = []
        positions = [[-1.5, -1.5, 1], [1.5, -1.5, 1], [-1.5, 1.5, 1], [1.5, 1.5, 1]]
        for pos in positions:
            small_tower = trimesh.creation.cylinder(radius=0.4, height=2)
            small_tower.apply_translation(pos)
            towers.append(small_tower)
        
        # Walls
        walls = []
        wall_configs = [
            ([0, -1.5, 0.75], [2.5, 0.2, 1.5]),  # front wall
            ([0, 1.5, 0.75], [2.5, 0.2, 1.5]),   # back wall
            ([-1.5, 0, 0.75], [0.2, 2.5, 1.5]),  # left wall
            ([1.5, 0, 0.75], [0.2, 2.5, 1.5])    # right wall
        ]
        for pos, size in wall_configs:
            wall = trimesh.creation.box(extents=size)
            wall.apply_translation(pos)
            walls.append(wall)
        
        return trimesh.util.concatenate([tower] + towers + walls)
    
    def _add_variations(self, mesh: trimesh.Trimesh, prompt: str) -> trimesh.Trimesh:
        """Add variations based on prompt keywords"""
        prompt_lower = prompt.lower()
        
        # Scale variations
        if "large" in prompt_lower or "big" in prompt_lower:
            mesh.apply_scale(1.5)
        elif "small" in prompt_lower or "tiny" in prompt_lower:
            mesh.apply_scale(0.7)
        
        # Color information (stored as visual)
        if "red" in prompt_lower:
            mesh.visual.face_colors = [255, 0, 0, 255]
        elif "blue" in prompt_lower:
            mesh.visual.face_colors = [0, 0, 255, 255]
        elif "green" in prompt_lower:
            mesh.visual.face_colors = [0, 255, 0, 255]
        elif "golden" in prompt_lower or "gold" in prompt_lower:
            mesh.visual.face_colors = [255, 215, 0, 255]
        
        # Rotation for variety
        if "tilted" in prompt_lower:
            mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/8, [0, 0, 1]))
        
        return mesh

class RobloxMeshOptimizer:
    """Optimize 3D meshes for Roblox compatibility"""
    
    def __init__(self):
        self.max_triangles = 10000
    
    def optimize(self, mesh: trimesh.Trimesh, max_triangles: int = None) -> trimesh.Trimesh:
        """Optimize mesh for Roblox requirements"""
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
        
        if issues:
            logger.warning(f"Roblox validation issues: {', '.join(issues)}")
        else:
            logger.info("Mesh passes Roblox validation")

class RobloxExportPipeline:
    """Export pipeline for Roblox-compatible formats"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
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
    
    def export_fbx(self, mesh: trimesh.Trimesh, filename: str) -> str:
        """Export mesh as FBX file (fallback to OBJ)"""
        # FBX export requires additional libraries, fallback to OBJ
        logger.info("FBX export not available, using OBJ format")
        return self.export_obj(mesh, filename)
    
    def export_gltf(self, mesh: trimesh.Trimesh, filename: str) -> str:
        """Export mesh as GLTF file"""
        output_path = self.output_dir / f"{filename}.gltf"
        
        try:
            mesh.export(str(output_path))
            logger.info(f"Exported GLTF: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"GLTF export failed: {e}")
            # Fallback to OBJ
            return self.export_obj(mesh, filename)

class ShapeForgeApp:
    """Main application class for demo version"""
    
    def __init__(self):
        self.generator = DemoShapeGenerator()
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
        prompt="a wooden chair",
        config=GenerationConfig(target_format="obj")
    )
    
    print(f"Generation result: {result}")