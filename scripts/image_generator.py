#!/usr/bin/env python3
# =============================================================================
# GENERADOR DE IMÁGENES - Stable Diffusion
# Optimizado para Mac M2 (Apple Silicon) con MPS
# Usa modelo más ligero y estable para evitar problemas de descarga
# =============================================================================

import os
import sys
import json
import torch
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict
from tqdm import tqdm

# Configuración de rutas
BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
ASSETS_DIR = BASE_DIR / "assets" / "images"

# Crear directorio de assets
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Modelos disponibles (en orden de preferencia)
MODELS = [
    {
        "name": "runwayml/stable-diffusion-v1-5",
        "steps": 25,
        "guidance": 7.5,
        "size": 512
    },
    {
        "name": "stabilityai/stable-diffusion-2-1-base",
        "steps": 25,
        "guidance": 7.5,
        "size": 512
    },
    {
        "name": "stabilityai/sdxl-turbo",
        "steps": 4,
        "guidance": 0.0,
        "size": 512
    }
]


class ImageGenerator:
    """Generador de imágenes con Stable Diffusion optimizado para Mac M2"""
    
    def __init__(self, model_index: int = 0):
        self.device = self._get_device()
        self.pipe = None
        self.model_loaded = False
        self.model_config = MODELS[model_index]
        
    def _get_device(self) -> str:
        """Detecta el mejor dispositivo disponible"""
        if torch.backends.mps.is_available():
            print("✓ Usando Apple Silicon (MPS)")
            return "mps"
        elif torch.cuda.is_available():
            print("✓ Usando CUDA")
            return "cuda"
        else:
            print("⚠ Usando CPU (más lento)")
            return "cpu"
    
    def load_model(self):
        """Carga el modelo de Stable Diffusion"""
        if self.model_loaded:
            return True
        
        model_name = self.model_config["name"]
        print(f"Cargando {model_name}...")
        
        try:
            from diffusers import StableDiffusionPipeline, AutoPipelineForText2Image
            
            # Configurar timeout más largo
            os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '300'
            
            # Intentar cargar el modelo
            if "sdxl" in model_name.lower():
                self.pipe = AutoPipelineForText2Image.from_pretrained(
                    model_name,
                    torch_dtype=torch.float32,
                    use_safetensors=True,
                    local_files_only=False
                )
            else:
                self.pipe = StableDiffusionPipeline.from_pretrained(
                    model_name,
                    torch_dtype=torch.float32,
                    safety_checker=None,
                    use_safetensors=True
                )
            
            self.pipe = self.pipe.to(self.device)
            
            # Optimizaciones para Mac
            if self.device == "mps":
                self.pipe.enable_attention_slicing(slice_size=1)
            
            self.model_loaded = True
            print("✓ Modelo cargado correctamente")
            return True
            
        except Exception as e:
            print(f"✗ Error cargando modelo: {e}")
            return False
    
    def generate(self, 
                 prompt: str,
                 negative_prompt: str = "",
                 width: int = None,
                 height: int = None,
                 num_steps: int = None,
                 guidance_scale: float = None,
                 seed: Optional[int] = None):
        """Genera una imagen a partir de un prompt"""
        
        if not self.model_loaded:
            if not self.load_model():
                return None
        
        # Usar valores del modelo o defaults
        width = width or self.model_config["size"]
        height = height or self.model_config["size"]
        num_steps = num_steps or self.model_config["steps"]
        guidance_scale = guidance_scale if guidance_scale is not None else self.model_config["guidance"]
        
        # Generar semilla
        if seed is None:
            seed = torch.randint(0, 2**32 - 1, (1,)).item()
        
        # Para MPS, el generador debe ser en CPU
        if self.device == "mps":
            generator = torch.Generator("cpu").manual_seed(seed)
        else:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        
        try:
            # Asegurar dimensiones válidas
            width = (width // 8) * 8
            height = (height // 8) * 8
            
            # Mejorar prompt
            enhanced_prompt = f"high quality, detailed, professional, {prompt}"
            enhanced_negative = f"low quality, blurry, dark, black image, {negative_prompt}"
            
            result = self.pipe(
                prompt=enhanced_prompt,
                negative_prompt=enhanced_negative if enhanced_negative.strip() else None,
                width=width,
                height=height,
                num_inference_steps=num_steps,
                guidance_scale=guidance_scale,
                generator=generator
            )
            
            return result.images[0]
            
        except Exception as e:
            print(f"Error generando imagen: {e}")
            return None
    
    def save_image(self, image, output_path: str):
        """Guarda la imagen en disco"""
        if image is not None:
            image.save(output_path)
            print(f"  ✓ Imagen guardada: {output_path}")
            return True
        return False


def generate_for_package(package_dir: Path, generator: ImageGenerator) -> bool:
    """Genera imagen para un paquete de contenido existente"""
    
    prompt_file = package_dir / "prompt_imagen.txt"
    
    if not prompt_file.exists():
        print(f"  ⚠ No hay prompt de imagen en {package_dir.name}")
        return False
    
    with open(prompt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    prompt_principal = ""
    prompt_negativo = ""
    
    lines = content.split('\n')
    current_section = None
    
    for line in lines:
        if "PROMPT PRINCIPAL:" in line:
            current_section = "principal"
        elif "PROMPT NEGATIVO:" in line:
            current_section = "negativo"
        elif "ESTILO:" in line:
            current_section = None
        elif current_section == "principal" and line.strip():
            prompt_principal += line + " "
        elif current_section == "negativo" and line.strip():
            prompt_negativo += line + " "
    
    prompt_principal = prompt_principal.strip()
    prompt_negativo = prompt_negativo.strip()
    
    if not prompt_principal:
        print(f"  ⚠ Prompt vacío en {package_dir.name}")
        return False
    
    print(f"  Generando imagen...")
    print(f"    Prompt: {prompt_principal[:80]}...")
    
    image = generator.generate(
        prompt=prompt_principal,
        negative_prompt=prompt_negativo,
        seed=42
    )
    
    if image:
        output_path = package_dir / "imagen.png"
        generator.save_image(image, str(output_path))
        return True
    
    return False


def create_fallback_prompt(package_dir: Path) -> bool:
    """Crea un prompt de imagen por defecto si no existe"""
    
    prompt_file = package_dir / "prompt_imagen.txt"
    
    if prompt_file.exists():
        return False
    
    dir_name = package_dir.name
    parts = dir_name.split('_')
    
    persona = parts[0] if parts else "P1"
    concepto = '_'.join(parts[1:]) if len(parts) > 1 else "concept"
    
    default_prompts = {
        "P1": {
            "prompt": f"Technical scientific diagram illustrating {concepto.replace('_', ' ')}, clean professional style, academic paper illustration, high contrast, detailed labels, white background",
            "negative": "cartoon, childish, blurry, low quality, text, watermark, dark, black"
        },
        "P2": {
            "prompt": f"Modern flat design illustration of {concepto.replace('_', ' ')}, vibrant gradient colors, isometric perspective, educational infographic, bright colors",
            "negative": "realistic, photograph, dark, scary, text, watermark, black image"
        },
        "P3": {
            "prompt": f"Children's book watercolor illustration about {concepto.replace('_', ' ')}, cute friendly characters, soft pastel colors, whimsical storybook style, bright and cheerful",
            "negative": "scary, dark, realistic, violence, sad, horror, black image"
        }
    }
    
    prompt_data = default_prompts.get(persona, default_prompts["P1"])
    
    content = f"""PROMPT PRINCIPAL:
{prompt_data['prompt']}

PROMPT NEGATIVO:
{prompt_data['negative']}

ESTILO: educational illustration
"""
    
    with open(prompt_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  📝 Creado prompt por defecto para {dir_name}")
    return True


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generador de Imágenes Stable Diffusion')
    parser.add_argument('--prompt', 
                       help='Prompt personalizado')
    parser.add_argument('--output', '-o', default='output.png',
                       help='Archivo de salida')
    parser.add_argument('--all-packages', action='store_true',
                       help='Generar imágenes para todos los paquetes existentes')
    parser.add_argument('--create-missing-prompts', action='store_true',
                       help='Crear prompts por defecto para paquetes sin prompt')
    parser.add_argument('--skip-existing', action='store_true',
                       help='Saltar paquetes que ya tienen imagen')
    parser.add_argument('--seed', type=int, default=42,
                       help='Semilla para reproducibilidad')
    parser.add_argument('--size', type=int, default=512,
                       help='Tamaño de imagen (default: 512)')
    parser.add_argument('--model', type=int, default=0, choices=[0, 1, 2],
                       help='Modelo: 0=SD1.5 (default), 1=SD2.1, 2=SDXL-Turbo')
    
    args = parser.parse_args()
    
    print(f"Usando modelo: {MODELS[args.model]['name']}")
    generator = ImageGenerator(model_index=args.model)
    
    if args.all_packages:
        print("Generando imágenes para todos los paquetes...\n")
        
        success_count = 0
        fail_count = 0
        skip_count = 0
        existing_count = 0
        
        for package_dir in sorted(OUTPUTS_DIR.iterdir()):
            if package_dir.is_dir() and not package_dir.name.startswith('.'):
                print(f"\n📦 {package_dir.name}")
                
                # Saltar si ya existe y se pidió
                if args.skip_existing and (package_dir / "imagen.png").exists():
                    print(f"  ⏭ Imagen ya existe, saltando...")
                    existing_count += 1
                    continue
                
                # Crear prompt si no existe y se pide
                if args.create_missing_prompts:
                    create_fallback_prompt(package_dir)
                
                if generate_for_package(package_dir, generator):
                    success_count += 1
                else:
                    if not (package_dir / "prompt_imagen.txt").exists():
                        skip_count += 1
                    else:
                        fail_count += 1
        
        print(f"\n{'='*50}")
        print(f"RESUMEN DE GENERACIÓN DE IMÁGENES")
        print(f"{'='*50}")
        print(f"  ✓ Exitosas: {success_count}")
        print(f"  ✗ Fallidas: {fail_count}")
        print(f"  ⏭ Sin prompt: {skip_count}")
        if args.skip_existing:
            print(f"  ⏭ Ya existían: {existing_count}")
        print(f"{'='*50}\n")
    
    elif args.prompt:
        print(f"Generando imagen con prompt personalizado...")
        
        image = generator.generate(
            prompt=args.prompt,
            width=args.size,
            height=args.size,
            seed=args.seed
        )
        
        if image:
            generator.save_image(image, args.output)
    
    else:
        print("Uso:")
        print("  python image_generator.py --all-packages")
        print("  python image_generator.py --all-packages --create-missing-prompts")
        print("  python image_generator.py --all-packages --skip-existing")
        print("  python image_generator.py --prompt 'tu prompt' --output imagen.png")
        print("")
        print("Modelos disponibles:")
        for i, m in enumerate(MODELS):
            print(f"  --model {i}: {m['name']}")


if __name__ == "__main__":
    main()