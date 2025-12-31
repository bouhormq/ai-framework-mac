#!/usr/bin/env python3
# =============================================================================
# REGENERADOR DE GUIONES DE AUDIO - VERSIÓN MEJORADA
# Extrae contenido real y genera guiones listos para narrar
# =============================================================================

import os
import re
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"


def clean_json_artifacts(text: str) -> str:
    """Elimina cualquier rastro de JSON o código del texto"""
    
    # Eliminar bloques JSON completos
    text = re.sub(r'\{[^{}]*"[^"]+"\s*:\s*[^{}]*\}', '', text, flags=re.DOTALL)
    
    # Eliminar patrones JSON parciales
    text = re.sub(r'"[a-z_]+"\s*:\s*"[^"]*"', '', text)
    text = re.sub(r'"[a-z_]+"\s*:\s*\d+', '', text)
    text = re.sub(r'"[a-z_]+"\s*:\s*\[', '', text)
    
    # Eliminar llaves sueltas
    text = re.sub(r'[{}]', '', text)
    
    # Eliminar comillas de JSON
    text = re.sub(r'&quot;', '', text)
    
    return text


def clean_for_narration(text: str) -> str:
    """Limpia el texto completamente para narración"""
    
    # Primero eliminar JSON
    text = clean_json_artifacts(text)
    
    # Eliminar bloques de código
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`[^`]+`', '', text)
    
    # Eliminar headers markdown
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    
    # Eliminar acotaciones entre corchetes
    text = re.sub(r'\[[^\]]*\]', '', text)
    
    # Eliminar acotaciones entre paréntesis (instrucciones de audio)
    text = re.sub(r'\([^)]*(?:pausa|énfasis|tono|transición|técnico|segundos|minutos|intro|cierre|contexto|energético|intrigante|profesional|cálido|narrativo)[^)]*\)', '', text, flags=re.IGNORECASE)
    
    # Eliminar timestamps
    text = re.sub(r'\d+:\d+\s*[-–]\s*\d+:\d+', '', text)
    text = re.sub(r'\(\d+:\d+\)', '', text)
    
    # Eliminar referencias académicas
    text = re.sub(r'\[[^\]]*\d{4}[^\]]*\]', '', text)
    text = re.sub(r'\([A-Z][a-z]+(?:\s+(?:et al\.|and|&)\s+[A-Z][a-z]+)*,?\s*\d{4}\)', '', text)
    
    # Eliminar URLs
    text = re.sub(r'https?://\S+', '', text)
    
    # Eliminar notación LaTeX
    text = re.sub(r'\$[^$]+\$', '', text)
    text = re.sub(r'\\[a-z]+\{[^}]*\}', '', text)
    
    # Eliminar emojis y símbolos
    text = re.sub(r'[✅❌✓✗→←↑↓•▪▫●○◆◇★☆📦🔊🖼️📚💡🎯🔑]', '', text)
    
    # Eliminar líneas que son solo instrucciones o etiquetas
    lines = text.split('\n')
    clean_lines = []
    skip_patterns = [
        r'^[-*>•]\s*$',  # Líneas que son solo bullets
        r'^(yaml|json|python|bash|xml|tono|pausa|énfasis|velocidad|duración|intro|contexto|cierre|hook|problema|solucion|cta)\s*:?\s*$',
        r'^[A-Z_]+\s*[-–]\s*',  # INTRO - , CIERRE - , etc.
        r'^\d+\.\s*[A-Z]+\s*$',  # 1. INTRO
    ]
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        
        # Saltar líneas que son instrucciones
        skip = False
        for pattern in skip_patterns:
            if re.match(pattern, stripped, re.IGNORECASE):
                skip = True
                break
        
        if skip:
            continue
        
        # Saltar líneas muy cortas que parecen etiquetas
        if len(stripped) < 20 and ':' in stripped:
            continue
        
        # Limpiar bullets al inicio
        stripped = re.sub(r'^[-*>•–]\s*', '', stripped)
        
        if stripped:
            clean_lines.append(stripped)
    
    text = ' '.join(clean_lines)
    
    # Limpiar puntuación problemática
    text = re.sub(r'[.]{2,}', '.', text)
    text = re.sub(r'[,]{2,}', ',', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([.,!?])', r'\1', text)
    
    return text.strip()


def read_markdown_file(filepath: Path) -> str:
    """Lee y limpia un archivo markdown"""
    if not filepath.exists():
        return ""
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Eliminar el título principal (primera línea con #)
    lines = content.split('\n')
    if lines and lines[0].startswith('#'):
        lines = lines[1:]
    
    return '\n'.join(lines)


def extract_content_from_package(package_dir: Path) -> dict:
    """Extrae el contenido estructurado del package.json"""
    
    package_file = package_dir / "package.json"
    result = {
        'concepto': '',
        'persona': '',
        'texto_principal': '',
        'ncr_resumen': ''
    }
    
    if not package_file.exists():
        return result
    
    try:
        with open(package_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        result['concepto'] = data.get('concepto_nombre', '')
        result['persona'] = data.get('persona_id', 'P1')
        
        # Extraer NCR para contexto
        ncr = data.get('ncr', {})
        if isinstance(ncr, dict) and 'ncr' in ncr:
            ncr_data = ncr['ncr']
            if isinstance(ncr_data, dict):
                principios = ncr_data.get('principios', [])
                if principios and isinstance(principios, list):
                    resumen_parts = []
                    for p in principios[:3]:  # Máximo 3 principios
                        if isinstance(p, dict):
                            titulo = p.get('titulo', '')
                            definicion = p.get('definicion_simplificada', p.get('definicion_tecnica', ''))
                            if titulo and definicion:
                                resumen_parts.append(f"{titulo}: {definicion}")
                    result['ncr_resumen'] = ' '.join(resumen_parts)
        
        # Extraer contenido principal
        contenido = data.get('contenido', {})
        
        if isinstance(contenido, dict):
            # Para artículos (P1, P2)
            if 'articulo' in contenido:
                articulo = contenido['articulo']
                if isinstance(articulo, dict):
                    partes = []
                    for key in ['introduccion', 'fundamentos', 'implementacion', 'conclusion']:
                        if key in articulo and articulo[key]:
                            texto = str(articulo[key])
                            if len(texto) > 50:  # Solo si tiene contenido sustancial
                                partes.append(texto)
                    result['texto_principal'] = '\n\n'.join(partes)
            
            # Para cuentos (P3)
            elif 'cuento' in contenido:
                cuento = contenido['cuento']
                if isinstance(cuento, dict):
                    partes = []
                    for key in ['erase_una_vez', 'aventura', 'descubrimiento', 'solucion', 'moraleja']:
                        if key in cuento and cuento[key]:
                            texto = str(cuento[key])
                            if len(texto) > 30:
                                partes.append(texto)
                    result['texto_principal'] = '\n\n'.join(partes)
            
            # Texto raw como fallback
            elif 'texto_raw' in contenido:
                result['texto_principal'] = str(contenido['texto_raw'])
        
    except Exception as e:
        print(f"  ⚠ Error leyendo package.json: {e}")
    
    return result


def generate_script(package_dir: Path) -> bool:
    """Genera un guion de audio completo y correcto"""
    
    dir_name = package_dir.name
    parts = dir_name.split('_')
    persona = parts[0] if parts else 'P1'
    concepto_id = '_'.join(parts[1:]) if len(parts) > 1 else dir_name
    
    # Extraer datos del package
    pkg_data = extract_content_from_package(package_dir)
    concepto_nombre = pkg_data['concepto'] or concepto_id.replace('_', ' ').title()
    
    # Obtener texto principal
    texto = pkg_data['texto_principal']
    
    # Si no hay texto en package, intentar con archivos md
    if not texto or len(texto) < 200:
        for filename in ['texto.md', 'cuento.md']:
            filepath = package_dir / filename
            if filepath.exists():
                texto = read_markdown_file(filepath)
                if len(texto) > 200:
                    break
    
    if not texto or len(texto) < 100:
        print(f"  ⚠ No hay contenido suficiente para {dir_name}")
        return False
    
    # Limpiar el texto
    texto_limpio = clean_for_narration(texto)
    
    if not texto_limpio or len(texto_limpio) < 100:
        print(f"  ⚠ Texto muy corto después de limpiar: {len(texto_limpio) if texto_limpio else 0}")
        return False
    
    # Crear introducción según persona
    if persona == 'P1':
        intro = f"Hoy vamos a explorar en profundidad {concepto_nombre}. Este es un concepto fundamental en el campo del aprendizaje automático y la inteligencia artificial. "
    elif persona == 'P2':
        intro = f"¡Hola! Hoy vamos a descubrir qué es {concepto_nombre} y por qué es tan importante en el mundo de la tecnología. "
    else:  # P3
        intro = f"Érase una vez, en el mundo de la inteligencia artificial, un concepto muy especial llamado {concepto_nombre}. "
    
    # Añadir contexto del NCR si existe
    if pkg_data['ncr_resumen']:
        ncr_limpio = clean_for_narration(pkg_data['ncr_resumen'])
        if ncr_limpio and len(ncr_limpio) > 50:
            intro += ncr_limpio + " "
    
    # Combinar
    guion_completo = intro + texto_limpio
    
    # Limitar longitud (~4-5 minutos = 600-750 palabras)
    palabras = guion_completo.split()
    if len(palabras) > 700:
        guion_completo = ' '.join(palabras[:700])
        # Asegurar que termina en punto
        if not guion_completo.endswith(('.', '!', '?')):
            # Buscar el último punto
            ultimo_punto = guion_completo.rfind('.')
            if ultimo_punto > len(guion_completo) * 0.8:
                guion_completo = guion_completo[:ultimo_punto + 1]
            else:
                guion_completo += '.'
    
    # Guardar
    output_file = package_dir / "guion_audio.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(guion_completo)
    
    palabra_count = len(guion_completo.split())
    print(f"  ✓ Guion generado: {palabra_count} palabras (~{palabra_count // 150} min)")
    return True


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Regenerar guiones de audio')
    parser.add_argument('--all', action='store_true', help='Procesar todos los paquetes')
    parser.add_argument('--package', '-p', help='Procesar un paquete específico')
    parser.add_argument('--overwrite', action='store_true', help='Sobrescribir guiones existentes')
    parser.add_argument('--check', action='store_true', help='Solo verificar sin modificar')
    
    args = parser.parse_args()
    
    if args.all:
        print("Regenerando guiones de audio...\n")
        
        success = 0
        skipped = 0
        failed = 0
        
        for package_dir in sorted(OUTPUTS_DIR.iterdir()):
            if package_dir.is_dir() and not package_dir.name.startswith('.'):
                print(f"📦 {package_dir.name}")
                
                existing = package_dir / "guion_audio.txt"
                
                if args.check:
                    if existing.exists():
                        with open(existing, 'r', encoding='utf-8') as f:
                            content = f.read()
                        # Verificar calidad
                        has_json = '{' in content or '"' in content[:100]
                        has_instructions = any(x in content.lower() for x in ['(pausa', '(tono', '[intro', 'hook:', 'cta:'])
                        too_short = len(content.split()) < 100
                        
                        if has_json or has_instructions or too_short:
                            print(f"  ⚠ Necesita regenerar (JSON:{has_json}, Instr:{has_instructions}, Corto:{too_short})")
                            failed += 1
                        else:
                            print(f"  ✓ OK ({len(content.split())} palabras)")
                            success += 1
                    else:
                        print(f"  ⚠ No existe")
                        failed += 1
                    continue
                
                if existing.exists() and not args.overwrite:
                    with open(existing, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Detectar problemas
                    has_problems = (
                        '{' in content or  # JSON
                        '"titulo"' in content or
                        '"hook"' in content or
                        '(pausa' in content.lower() or
                        '(tono' in content.lower() or
                        '(energético' in content.lower() or
                        '[INTRO' in content.upper() or
                        len(content.split()) < 100
                    )
                    
                    if not has_problems:
                        print(f"  ⏭ Guion OK")
                        skipped += 1
                        continue
                    else:
                        print(f"  → Regenerando (tiene problemas)...")
                
                if generate_script(package_dir):
                    success += 1
                else:
                    failed += 1
        
        print(f"\n{'='*50}")
        print(f"RESUMEN")
        print(f"{'='*50}")
        print(f"  ✓ {'Verificados OK' if args.check else 'Generados'}: {success}")
        print(f"  ⏭ Saltados: {skipped}")
        print(f"  ✗ {'Con problemas' if args.check else 'Fallidos'}: {failed}")
        print(f"{'='*50}\n")
    
    elif args.package:
        package_dir = OUTPUTS_DIR / args.package
        if package_dir.exists():
            print(f"📦 {args.package}")
            generate_script(package_dir)
        else:
            print(f"✗ Paquete no encontrado: {args.package}")
    
    else:
        print("Uso:")
        print("  python regenerate_scripts.py --all              # Regenerar los que tienen problemas")
        print("  python regenerate_scripts.py --all --overwrite  # Regenerar todos")
        print("  python regenerate_scripts.py --all --check      # Solo verificar")
        print("  python regenerate_scripts.py -p P1_backpropagation")


if __name__ == "__main__":
    main()