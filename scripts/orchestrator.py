#!/usr/bin/env python3
# =============================================================================
# ORQUESTADOR SIMPLIFICADO
# Optimizado para Llama 3.2 3B - Genera contenido real sin JSON complejo
# =============================================================================

import os
import sys
import json
import yaml
import time
import re
import shutil
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# Configuración de rutas
BASE_DIR = Path(__file__).parent.parent
CONFIG_FILE = BASE_DIR / "config.yaml"
OUTPUTS_DIR = BASE_DIR / "outputs"
LOGS_DIR = BASE_DIR / "logs"

OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


class OllamaClient:
    """Cliente para Ollama"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.api_generate = f"{base_url}/api/generate"
        
    def is_available(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def list_models(self) -> list:
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                return [m['name'] for m in response.json().get('models', [])]
        except:
            pass
        return []
    
    def generate(self, prompt: str, model: str = "llama3.2:3b",
                 temperature: float = 0.7, max_tokens: int = 4096) -> Optional[str]:
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = requests.post(self.api_generate, json=payload, timeout=300)
            if response.status_code == 200:
                return response.json().get('response', '')
        except Exception as e:
            print(f"Error: {e}")
        return None


# Prompts simplificados para Llama 3.2
PROMPTS = {
    "P1": """Escribe un artículo técnico completo sobre {concepto} para ingenieros de machine learning.

REQUISITOS:
- Aproximadamente 800-1000 palabras
- Lenguaje técnico pero claro
- En español

ESTRUCTURA:
1. INTRODUCCIÓN: Qué es {concepto} y por qué es fundamental en IA/ML
2. FUNDAMENTOS: Cómo funciona técnicamente, los principios matemáticos básicos
3. IMPLEMENTACIÓN: Cómo se aplica en la práctica, consideraciones importantes
4. CONCLUSIÓN: Resumen y direcciones futuras

Escribe el artículo completo ahora. Solo texto, sin formato JSON.""",

    "P2": """Escribe un artículo divulgativo sobre {concepto} para adolescentes de 15-17 años.

REQUISITOS:
- Aproximadamente 600-800 palabras  
- Usa analogías con tecnología que conocen (apps, videojuegos, redes sociales)
- Tono amigable y entusiasta
- En español

ESTRUCTURA:
1. HOOK: Empieza con algo que les llame la atención
2. EXPLICACIÓN: Qué es {concepto} usando ejemplos cotidianos
3. POR QUÉ IMPORTA: Conexión con cosas que usan todos los días
4. CIERRE: Invitación a aprender más

Escribe el artículo completo ahora. Solo texto, sin formato JSON.""",

    "P3": """Escribe un cuento infantil que enseñe sobre {concepto} a niños de 8-10 años.

REQUISITOS:
- Aproximadamente 500-600 palabras
- Personaje principal: un pequeño robot llamado Pixel
- Lenguaje simple y mágico
- En español

ESTRUCTURA:
1. Empieza con "Érase una vez..."
2. Presenta a Pixel y su mundo
3. Un problema que Pixel debe resolver
4. Cómo {concepto} ayuda a resolverlo
5. Final feliz con una enseñanza

Escribe el cuento completo ahora. Solo texto, sin formato JSON.""",
}

PROMPT_VISUAL = {
    "P1": "Technical scientific diagram of {concepto}, academic illustration style, clean vector graphics, white background, labeled components, neural network visualization, professional scientific illustration, high quality",
    "P2": "Modern flat design illustration of {concepto}, vibrant gradient colors, Kurzgesagt style, isometric perspective, educational infographic, bright and colorful, engaging",
    "P3": "Children's book watercolor illustration about {concepto}, cute friendly robot named Pixel, soft pastel colors, whimsical storybook style, magical atmosphere, warm lighting"
}

PROMPT_NEGATIVO = {
    "P1": "cartoon, childish, blurry, low quality, dark, black image, text, watermark",
    "P2": "realistic photo, dark, scary, black image, low quality, boring, text",
    "P3": "scary, dark, realistic, violence, black image, horror, sad, text"
}


def clean_text_for_audio(text: str) -> str:
    """Limpia el texto para que sea narrable"""
    
    # Eliminar markdown
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]+)\*', r'\1', text)
    text = re.sub(r'`[^`]+`', '', text)
    text = re.sub(r'```[\s\S]*?```', '', text)
    
    # Eliminar URLs y referencias
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\[[^\]]*\]', '', text)
    
    # Eliminar bullets y números
    text = re.sub(r'^[\d]+\.\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^[-*•]\s*', '', text, flags=re.MULTILINE)
    
    # Eliminar secciones en mayúsculas (INTRODUCCIÓN:, etc.)
    text = re.sub(r'^[A-ZÁÉÍÓÚÑ]+:\s*', '', text, flags=re.MULTILINE)
    
    # Limpiar espacios
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\n', ' ', text)
    text = re.sub(r' {2,}', ' ', text)
    
    return text.strip()


def generate_content(llm: OllamaClient, concepto: Dict, persona_id: str, model: str) -> Dict:
    """Genera contenido usando prompts simples"""
    
    concepto_nombre = concepto['nombre']
    
    prompt_template = PROMPTS.get(persona_id, PROMPTS["P1"])
    prompt = prompt_template.format(concepto=concepto_nombre)
    
    print(f"  → Generando texto...")
    
    response = llm.generate(prompt, model, temperature=0.7, max_tokens=4096)
    
    if not response or len(response) < 200:
        print(f"  ⚠ Respuesta corta, reintentando...")
        response = llm.generate(prompt, model, temperature=0.8, max_tokens=4096)
    
    if not response:
        return None
    
    texto = response.strip()
    
    # Crear guion de audio limpio
    guion = clean_text_for_audio(texto)
    
    # Añadir intro según persona
    if persona_id == "P1":
        intro = f"Hoy vamos a explorar en profundidad {concepto_nombre}, un concepto fundamental en inteligencia artificial. "
    elif persona_id == "P2":
        intro = f"¡Hola! Hoy vamos a descubrir qué es {concepto_nombre} y por qué es tan importante. "
    else:
        intro = ""  # El cuento ya tiene su propia intro
    
    guion = intro + guion
    
    # Limitar a ~700 palabras
    palabras = guion.split()
    if len(palabras) > 700:
        guion = ' '.join(palabras[:700])
        ultimo_punto = guion.rfind('.')
        if ultimo_punto > len(guion) * 0.7:
            guion = guion[:ultimo_punto + 1]
        else:
            guion += '.'
    
    # Prompts visuales
    prompt_visual = PROMPT_VISUAL.get(persona_id, PROMPT_VISUAL["P1"]).format(concepto=concepto_nombre)
    prompt_negativo = PROMPT_NEGATIVO.get(persona_id, PROMPT_NEGATIVO["P1"])
    
    return {
        "texto": texto,
        "guion_audio": guion,
        "prompt_visual": prompt_visual,
        "prompt_negativo": prompt_negativo,
        "palabras": len(texto.split())
    }


def save_package(output_dir: Path, concepto: Dict, persona_id: str, content: Dict):
    """Guarda el paquete de contenido"""
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Guardar texto
    texto_file = "cuento.md" if persona_id == "P3" else "texto.md"
    with open(output_dir / texto_file, 'w', encoding='utf-8') as f:
        f.write(f"# {concepto['nombre']}\n\n")
        f.write(content['texto'])
    
    # Guardar guion de audio LIMPIO
    with open(output_dir / "guion_audio.txt", 'w', encoding='utf-8') as f:
        f.write(content['guion_audio'])
    
    # Guardar prompt de imagen
    with open(output_dir / "prompt_imagen.txt", 'w', encoding='utf-8') as f:
        f.write(f"PROMPT PRINCIPAL:\n{content['prompt_visual']}\n\n")
        f.write(f"PROMPT NEGATIVO:\n{content['prompt_negativo']}\n\n")
        f.write(f"ESTILO: educational illustration\n")
    
    # Guardar package.json
    package = {
        "concepto_id": concepto['id'],
        "concepto_nombre": concepto['nombre'],
        "persona_id": persona_id,
        "contenido": {
            "texto_completo": content['texto'],
            "guion_audio": content['guion_audio'],
            "palabras": content['palabras']
        },
        "prompt_visual": {
            "prompt_principal": content['prompt_visual'],
            "prompt_negativo": content['prompt_negativo']
        },
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "model": "llama3.2:3b"
        }
    }
    
    with open(output_dir / "package.json", 'w', encoding='utf-8') as f:
        json.dump(package, f, ensure_ascii=False, indent=2)
    
    print(f"  ✓ Guardado: {output_dir.name} ({content['palabras']} palabras)")


def clear_outputs():
    """Limpia outputs anteriores"""
    if OUTPUTS_DIR.exists():
        for item in OUTPUTS_DIR.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
        print("✓ Outputs anteriores eliminados")


def get_existing_outputs() -> list:
    """Lista outputs existentes"""
    if not OUTPUTS_DIR.exists():
        return []
    return [d.name for d in OUTPUTS_DIR.iterdir() if d.is_dir()]


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Framework de Generación Multimodal')
    parser.add_argument('--concepto', '-c', help='Concepto específico')
    parser.add_argument('--persona', '-p', choices=['P1', 'P2', 'P3'], help='Persona específica')
    parser.add_argument('--list', '-l', action='store_true', help='Listar conceptos')
    parser.add_argument('--clear', action='store_true', help='Limpiar outputs')
    parser.add_argument('--skip-existing', action='store_true', help='Saltar existentes')
    
    args = parser.parse_args()
    
    # Cargar config
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    if args.list:
        print("\nConceptos disponibles:")
        for c in config['conceptos']:
            print(f"  - {c['id']}: {c['nombre']}")
        print("\nPersonas disponibles:")
        print("  - P1: Experto/Ingeniero")
        print("  - P2: Adolescente")
        print("  - P3: Niño")
        return
    
    # Inicializar LLM
    llm = OllamaClient()
    model = config['models']['llm']['model']
    
    print("\n" + "="*60)
    print("FRAMEWORK DE GENERACIÓN MULTIMODAL")
    print("="*60 + "\n")
    
    # Verificar Ollama
    print("Verificando dependencias...")
    if not llm.is_available():
        print("  ✗ Ollama no está corriendo")
        print("  Ejecuta: ollama serve")
        return
    print("  ✓ Ollama OK")
    
    if model not in llm.list_models():
        print(f"  ✗ Modelo {model} no disponible")
        print(f"  Ejecuta: ollama pull {model}")
        return
    print(f"  ✓ Modelo {model} OK\n")
    
    # Manejar outputs existentes
    existing = get_existing_outputs()
    if existing and not args.clear and not args.skip_existing:
        print(f"⚠ Se encontraron {len(existing)} paquetes existentes.")
        print("\n¿Qué deseas hacer?")
        print("  1) Limpiar todo y empezar de nuevo")
        print("  2) Saltar los existentes")
        print("  3) Sobrescribir todo")
        print("  0) Cancelar")
        
        try:
            choice = input("\nOpción [0-3]: ").strip()
        except EOFError:
            choice = '3'
        
        if choice == '1':
            clear_outputs()
            existing = []
            try:
                cont = input("\n¿Continuar? (s/n): ").strip().lower()
                if cont != 's':
                    return
            except EOFError:
                pass
        elif choice == '2':
            args.skip_existing = True
        elif choice == '3':
            pass
        else:
            print("Cancelado.")
            return
    
    if args.clear:
        clear_outputs()
        existing = []
    
    # Obtener conceptos y personas
    conceptos = config['conceptos']
    personas = ['P1', 'P2', 'P3']
    
    if args.concepto:
        conceptos = [c for c in conceptos if c['id'] == args.concepto]
        if not conceptos:
            print(f"Concepto '{args.concepto}' no encontrado")
            return
    
    if args.persona:
        personas = [args.persona]
    
    # Generar
    total = len(conceptos) * len(personas)
    completed = 0
    failed = 0
    
    print(f"Generando {total} paquetes...\n")
    
    start_time = time.time()
    
    for concepto in conceptos:
        for persona_id in personas:
            task_id = f"{persona_id}_{concepto['id']}"
            
            print(f"{'─'*50}")
            print(f"📚 {concepto['nombre']} → {persona_id}")
            print(f"{'─'*50}")
            
            if args.skip_existing and task_id in existing:
                print(f"  ⏭ Ya existe, saltando")
                continue
            
            content = generate_content(llm, concepto, persona_id, model)
            
            if content:
                output_dir = OUTPUTS_DIR / task_id
                save_package(output_dir, concepto, persona_id, content)
                completed += 1
            else:
                print(f"  ✗ Error generando contenido")
                failed += 1
            
            print(f"  Progreso: {completed}/{total}")
    
    elapsed = time.time() - start_time
    
    # Resumen
    print("\n" + "="*60)
    print("RESUMEN DE EJECUCIÓN")
    print("="*60)
    print(f"  ✓ Completados: {completed}")
    print(f"  ✗ Fallidos: {failed}")
    print(f"  ⏱ Tiempo: {elapsed:.1f}s ({elapsed/60:.1f} min)")
    print(f"\n  Outputs en: {OUTPUTS_DIR}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()