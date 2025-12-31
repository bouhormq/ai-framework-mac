#!/usr/bin/env python3
# =============================================================================
# GENERADOR DE AUDIO - Coqui TTS
# Optimizado para Mac M2 - 100% Open Source
# VERSIÓN CORREGIDA: Usa modelo single-speaker o edge-tts como alternativa
# =============================================================================

import os
import re
import sys
import asyncio
from pathlib import Path
from typing import Optional
import subprocess

# Configuración de rutas
BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
ASSETS_DIR = BASE_DIR / "assets" / "audio"

# Crear directorio de assets
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


# Configuración de voces por persona (para edge-tts)
VOICE_CONFIGS = {
    "P1": {
        "voice": "es-ES-AlvaroNeural",  # Voz masculina profesional
        "rate": "+0%",
        "description": "Profesional, neutral, ritmo moderado"
    },
    "P2": {
        "voice": "es-MX-JorgeNeural",  # Voz joven mexicana
        "rate": "+5%",
        "description": "Entusiasta, dinámico, joven"
    },
    "P3": {
        "voice": "es-ES-ElviraNeural",  # Voz femenina cálida
        "rate": "-10%",
        "description": "Cálido, pausado, narrador de cuentos"
    }
}


class AudioGenerator:
    """Generador de audio con edge-tts (Microsoft) o Coqui TTS"""
    
    def __init__(self, use_edge_tts: bool = True):
        self.use_edge_tts = use_edge_tts
        self.tts = None
        self.model_loaded = False
        
        if use_edge_tts:
            print("✓ Usando Edge TTS (Microsoft) - Más rápido y estable")
        else:
            print("✓ Usando Coqui TTS")
    
    def clean_text(self, text: str) -> str:
        """Limpia el texto para que sea narrable directamente"""
        
        # Eliminar bloques de código
        text = re.sub(r'```[\s\S]*?```', '', text)
        text = re.sub(r'`[^`]+`', '', text)
        
        # Eliminar headers markdown
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
        
        # Eliminar acotaciones entre corchetes [INTRO], [CIERRE], etc.
        text = re.sub(r'\[[^\]]+\]', '', text)
        
        # Eliminar acotaciones entre paréntesis con instrucciones
        text = re.sub(r'\([^)]*(?:pausa|énfasis|tono|transición|técnico|segundos|minutos|intro|cierre|contexto)[^)]*\)', '', text, flags=re.IGNORECASE)
        
        # Eliminar timestamps
        text = re.sub(r'\(?\d+:\d+\s*[-–]\s*\d+:\d+\)?', '', text)
        
        # Eliminar referencias [Autor, Año]
        text = re.sub(r'\[[^\]]*\d{4}[^\]]*\]', '', text)
        
        # Eliminar URLs
        text = re.sub(r'https?://\S+', '', text)
        
        # Eliminar notación LaTeX
        text = re.sub(r'\$[^$]+\$', '', text)
        
        # Eliminar emojis y símbolos
        text = re.sub(r'[✅❌✓✗→←↑↓•▪▫●○◆◇★☆📦🔊🖼]', '', text)
        
        # Eliminar líneas que son instrucciones
        lines = text.split('\n')
        clean_lines = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            # Saltar líneas que parecen instrucciones
            if stripped.startswith(('-', '*', '>', '•')) and len(stripped) < 100:
                continue
            # Saltar líneas con palabras clave de instrucción
            lower = stripped.lower()
            if any(kw in lower for kw in ['tono:', 'pausa:', 'énfasis:', 'velocidad:', 'duración:']):
                continue
            clean_lines.append(stripped.lstrip('-*>•– '))
        
        text = ' '.join(clean_lines)
        
        # Limpiar puntuación múltiple
        text = re.sub(r'[.]{2,}', '.', text)
        text = re.sub(r'[,]{2,}', ',', text)
        text = re.sub(r'\s+', ' ', text)
        
        # Limitar longitud
        if len(text) > 5000:
            text = text[:5000] + "."
        
        return text.strip()
    
    async def generate_edge_tts(self, text: str, output_path: str, persona_id: str) -> bool:
        """Genera audio usando edge-tts"""
        try:
            import edge_tts
            
            config = VOICE_CONFIGS.get(persona_id, VOICE_CONFIGS["P1"])
            
            communicate = edge_tts.Communicate(
                text=text,
                voice=config["voice"],
                rate=config["rate"]
            )
            
            await communicate.save(output_path)
            return True
            
        except Exception as e:
            print(f"  ✗ Error con edge-tts: {e}")
            return False
    
    def generate_coqui_tts(self, text: str, output_path: str, persona_id: str) -> bool:
        """Genera audio usando Coqui TTS (modelo single-speaker)"""
        try:
            from TTS.api import TTS
            
            if not self.model_loaded:
                print("Cargando modelo TTS...")
                # Usar modelo single-speaker en español
                self.tts = TTS("tts_models/es/css10/vits")
                self.model_loaded = True
                print("✓ Modelo cargado")
            
            self.tts.tts_to_file(
                text=text,
                file_path=output_path
            )
            return True
            
        except Exception as e:
            print(f"  ✗ Error con Coqui TTS: {e}")
            return False
    
    def generate(self,
                 text: str,
                 output_path: str,
                 persona_id: str = "P1") -> bool:
        """
        Genera audio a partir de texto
        """
        
        config = VOICE_CONFIGS.get(persona_id, VOICE_CONFIGS["P1"])
        
        # Limpiar texto
        clean_text = self.clean_text(text)
        
        if not clean_text:
            print("  ⚠ Texto vacío después de limpiar")
            return False
        
        print(f"  Generando audio para {persona_id}...")
        print(f"    Voz: {config['voice'] if self.use_edge_tts else 'CSS10 Spanish'}")
        print(f"    Texto: {clean_text[:80]}...")
        
        if self.use_edge_tts:
            # Usar edge-tts (async)
            try:
                result = asyncio.run(self.generate_edge_tts(clean_text, output_path, persona_id))
                if result:
                    print(f"  ✓ Audio guardado: {output_path}")
                return result
            except Exception as e:
                print(f"  ✗ Error: {e}")
                return False
        else:
            # Usar Coqui TTS
            result = self.generate_coqui_tts(clean_text, output_path, persona_id)
            if result:
                print(f"  ✓ Audio guardado: {output_path}")
            return result
    
    def generate_from_script(self, 
                            script_path: str,
                            output_path: str,
                            persona_id: str = "P1") -> bool:
        """Genera audio desde un archivo de guion"""
        
        if not os.path.exists(script_path):
            print(f"  ✗ Archivo no encontrado: {script_path}")
            return False
        
        with open(script_path, 'r', encoding='utf-8') as f:
            script = f.read()
        
        return self.generate(script, output_path, persona_id)


def generate_for_package(package_dir: Path, generator: AudioGenerator) -> bool:
    """Genera audio para un paquete de contenido existente"""
    
    # Buscar guion de audio o texto
    script_file = package_dir / "guion_audio.txt"
    text_file = package_dir / "texto.md"
    cuento_file = package_dir / "cuento.md"
    
    script_path = None
    if script_file.exists():
        script_path = script_file
    elif text_file.exists():
        script_path = text_file
    elif cuento_file.exists():
        script_path = cuento_file
    
    if not script_path:
        print(f"  ⚠ No hay texto para audio en {package_dir.name}")
        return False
    
    # Detectar persona del nombre del directorio
    dir_name = package_dir.name
    persona_id = "P1"
    if dir_name.startswith("P1"):
        persona_id = "P1"
    elif dir_name.startswith("P2"):
        persona_id = "P2"
    elif dir_name.startswith("P3"):
        persona_id = "P3"
    
    output_path = package_dir / "audio.mp3"  # MP3 para edge-tts
    
    return generator.generate_from_script(
        str(script_path),
        str(output_path),
        persona_id
    )


def create_fallback_script(package_dir: Path) -> bool:
    """Crea un guion de audio si no existe"""
    
    script_file = package_dir / "guion_audio.txt"
    
    if script_file.exists():
        return False
    
    # Buscar texto existente
    text_file = package_dir / "texto.md"
    cuento_file = package_dir / "cuento.md"
    
    if text_file.exists():
        with open(text_file, 'r', encoding='utf-8') as f:
            content = f.read()
        # Eliminar headers markdown
        content = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  📝 Creado guion desde texto.md")
        return True
    
    elif cuento_file.exists():
        with open(cuento_file, 'r', encoding='utf-8') as f:
            content = f.read()
        content = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  📝 Creado guion desde cuento.md")
        return True
    
    return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generador de Audio TTS')
    parser.add_argument('--text', 
                       help='Texto a convertir en audio')
    parser.add_argument('--output', '-o', default='output.mp3',
                       help='Archivo de salida')
    parser.add_argument('--persona', '-p', choices=['P1', 'P2', 'P3'], default='P1',
                       help='Persona para estilo de voz')
    parser.add_argument('--all-packages', action='store_true',
                       help='Generar audio para todos los paquetes')
    parser.add_argument('--create-missing-scripts', action='store_true',
                       help='Crear guiones faltantes desde texto')
    parser.add_argument('--skip-existing', action='store_true',
                       help='Saltar paquetes que ya tienen audio')
    parser.add_argument('--use-coqui', action='store_true',
                       help='Usar Coqui TTS en lugar de Edge TTS')
    parser.add_argument('--list-voices', action='store_true',
                       help='Listar voces disponibles')
    
    args = parser.parse_args()
    
    if args.list_voices:
        print("\nVoces disponibles (Edge TTS):")
        for pid, config in VOICE_CONFIGS.items():
            print(f"  {pid}: {config['voice']} - {config['description']}")
        print("\nPara ver todas las voces: edge-tts --list-voices")
        return
    
    # Verificar edge-tts está instalado
    if not args.use_coqui:
        try:
            import edge_tts
        except ImportError:
            print("⚠ edge-tts no instalado. Instalando...")
            subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts", "--break-system-packages"])
            import edge_tts
    
    generator = AudioGenerator(use_edge_tts=not args.use_coqui)
    
    if args.all_packages:
        print("Generando audio para todos los paquetes...\n")
        
        success_count = 0
        fail_count = 0
        skip_count = 0
        existing_count = 0
        
        for package_dir in sorted(OUTPUTS_DIR.iterdir()):
            if package_dir.is_dir() and not package_dir.name.startswith('.'):
                print(f"\n📦 {package_dir.name}")
                
                # Saltar si ya existe
                existing_audio = list(package_dir.glob("audio.*"))
                if args.skip_existing and existing_audio:
                    print(f"  ⏭ Audio ya existe, saltando...")
                    existing_count += 1
                    continue
                
                # Crear guion si no existe
                if args.create_missing_scripts:
                    create_fallback_script(package_dir)
                
                if generate_for_package(package_dir, generator):
                    success_count += 1
                else:
                    fail_count += 1
        
        print(f"\n{'='*50}")
        print(f"RESUMEN DE GENERACIÓN DE AUDIO")
        print(f"{'='*50}")
        print(f"  ✓ Exitosos: {success_count}")
        print(f"  ✗ Fallidos: {fail_count}")
        if args.skip_existing:
            print(f"  ⏭ Ya existían: {existing_count}")
        print(f"{'='*50}\n")
    
    elif args.text:
        print(f"Generando audio...")
        generator.generate(args.text, args.output, args.persona)
    
    else:
        print("Uso:")
        print("  python audio_generator.py --all-packages")
        print("  python audio_generator.py --all-packages --create-missing-scripts")
        print("  python audio_generator.py --all-packages --skip-existing")
        print("  python audio_generator.py --text 'Hola mundo' --output audio.mp3")
        print("  python audio_generator.py --list-voices")
        print("")
        print("Opciones:")
        print("  --use-coqui    Usar Coqui TTS (offline) en lugar de Edge TTS")


if __name__ == "__main__":
    main()