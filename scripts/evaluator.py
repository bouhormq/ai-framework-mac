#!/usr/bin/env python3
# =============================================================================
# EVALUADOR DE CONTENIDO GENERADO
# Versión simplificada y robusta
# =============================================================================

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"


class ContentEvaluator:
    """Evalúa la calidad del contenido generado"""
    
    def __init__(self):
        self.persona_ranges = {
            "P1": (600, 1500),
            "P2": (400, 1000),
            "P3": (300, 800)
        }
    
    def evaluate_text_length(self, text: str, persona_id: str) -> Dict:
        """Evalúa si el texto tiene longitud adecuada"""
        word_count = len(text.split()) if text else 0
        min_words, max_words = self.persona_ranges.get(persona_id, (400, 1200))
        
        in_range = min_words <= word_count <= max_words
        
        if word_count == 0:
            score = 0
        elif in_range:
            score = 1.0
        else:
            target = (min_words + max_words) / 2
            deviation = abs(word_count - target) / target
            score = max(0, 1 - deviation)
        
        return {
            "word_count": word_count,
            "expected_range": f"{min_words}-{max_words}",
            "in_range": in_range,
            "score": round(score, 2)
        }
    
    def evaluate_lexical_diversity(self, text: str) -> Dict:
        """Evalúa diversidad léxica del texto"""
        if not text:
            return {"diversity": 0, "unique_words": 0, "total_words": 0, "score": 0}
        
        words = text.lower().split()
        
        if len(words) == 0:
            return {"diversity": 0, "unique_words": 0, "total_words": 0, "score": 0}
        
        unique_words = set(words)
        diversity = len(unique_words) / len(words)
        
        return {
            "diversity": round(diversity, 3),
            "unique_words": len(unique_words),
            "total_words": len(words),
            "score": round(min(diversity * 2, 1.0), 2)
        }
    
    def check_files_completeness(self, package_dir: Path) -> Dict:
        """Verifica qué archivos existen"""
        expected = ["package.json", "guion_audio.txt", "prompt_imagen.txt"]
        optional = ["texto.md", "cuento.md", "imagen.png", "audio.mp3", "audio.wav"]
        
        files_status = {}
        for f in expected + optional:
            files_status[f] = (package_dir / f).exists()
        
        # Texto puede ser texto.md o cuento.md
        has_text = files_status.get("texto.md", False) or files_status.get("cuento.md", False)
        
        required_count = sum([
            files_status.get("package.json", False),
            files_status.get("guion_audio.txt", False),
            files_status.get("prompt_imagen.txt", False),
            has_text
        ])
        
        completeness = required_count / 4
        
        return {
            "files": files_status,
            "completeness": round(completeness, 2),
            "has_required": required_count == 4
        }
    
    def evaluate_package(self, package_dir: Path) -> Dict:
        """Evalúa un paquete de contenido"""
        
        result = {
            "package_name": package_dir.name,
            "evaluated_at": datetime.now().isoformat()
        }
        
        # Cargar package.json
        package_file = package_dir / "package.json"
        if not package_file.exists():
            result["error"] = "package.json no encontrado"
            result["overall_score"] = 0
            return result
        
        try:
            with open(package_file, 'r', encoding='utf-8') as f:
                package_data = json.load(f)
        except Exception as e:
            result["error"] = f"Error leyendo package.json: {e}"
            result["overall_score"] = 0
            return result
        
        persona_id = package_data.get("persona_id", "P1")
        
        # Obtener texto
        text = ""
        for filename in ["texto.md", "cuento.md"]:
            filepath = package_dir / filename
            if filepath.exists():
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                break
        
        # Evaluar
        result["text_length"] = self.evaluate_text_length(text, persona_id)
        result["lexical_diversity"] = self.evaluate_lexical_diversity(text)
        result["files_completeness"] = self.check_files_completeness(package_dir)
        
        # Verificar guion de audio
        guion_file = package_dir / "guion_audio.txt"
        if guion_file.exists():
            with open(guion_file, 'r', encoding='utf-8') as f:
                guion = f.read()
            guion_words = len(guion.split())
            has_json = '{' in guion or '"titulo"' in guion
            result["audio_script"] = {
                "word_count": guion_words,
                "has_json_artifacts": has_json,
                "quality": "good" if guion_words > 100 and not has_json else "needs_fix"
            }
        else:
            result["audio_script"] = {"quality": "missing"}
        
        # Score general
        scores = [
            result["text_length"].get("score", 0),
            result["lexical_diversity"].get("score", 0),
            result["files_completeness"].get("completeness", 0)
        ]
        
        result["overall_score"] = round(sum(scores) / len(scores) * 5, 1)
        
        return result
    
    def evaluate_all(self) -> Dict:
        """Evalúa todos los paquetes"""
        
        results = {
            "evaluated_at": datetime.now().isoformat(),
            "packages": {},
            "summary": {}
        }
        
        for package_dir in sorted(OUTPUTS_DIR.iterdir()):
            if package_dir.is_dir() and not package_dir.name.startswith('.'):
                print(f"Evaluando: {package_dir.name}")
                try:
                    results["packages"][package_dir.name] = self.evaluate_package(package_dir)
                except Exception as e:
                    print(f"  ⚠ Error: {e}")
                    results["packages"][package_dir.name] = {"error": str(e), "overall_score": 0}
        
        # Calcular resumen
        if results["packages"]:
            packages = list(results["packages"].values())
            
            scores = [p.get("overall_score", 0) for p in packages]
            word_counts = [p.get("text_length", {}).get("word_count", 0) for p in packages]
            
            results["summary"] = {
                "total_packages": len(packages),
                "average_score": round(sum(scores) / len(scores), 2) if scores else 0,
                "average_words": round(sum(word_counts) / len(word_counts)) if word_counts else 0,
                "packages_with_errors": sum(1 for p in packages if "error" in p),
                "audio_scripts_ok": sum(1 for p in packages if p.get("audio_script", {}).get("quality") == "good"),
                "audio_scripts_need_fix": sum(1 for p in packages if p.get("audio_script", {}).get("quality") == "needs_fix")
            }
            
            # Por persona
            for pid in ["P1", "P2", "P3"]:
                persona_packages = [p for name, p in results["packages"].items() if name.startswith(pid)]
                if persona_packages:
                    persona_scores = [p.get("overall_score", 0) for p in persona_packages]
                    persona_words = [p.get("text_length", {}).get("word_count", 0) for p in persona_packages]
                    results["summary"][f"{pid}_average_score"] = round(sum(persona_scores) / len(persona_scores), 2)
                    results["summary"][f"{pid}_average_words"] = round(sum(persona_words) / len(persona_words))
        
        return results
    
    def generate_report(self, output_path: str = "evaluation_report.json"):
        """Genera reporte de evaluación"""
        
        print("\n" + "="*50)
        print("EVALUACIÓN DEL FRAMEWORK")
        print("="*50)
        
        results = self.evaluate_all()
        
        # Guardar JSON
        report_file = OUTPUTS_DIR.parent / output_path
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        # Mostrar resumen
        summary = results.get("summary", {})
        
        print("\n" + "-"*50)
        print("RESUMEN")
        print("-"*50)
        print(f"  Total paquetes: {summary.get('total_packages', 0)}")
        print(f"  Score promedio: {summary.get('average_score', 0)}/5.0")
        print(f"  Palabras promedio: {summary.get('average_words', 0)}")
        print(f"  Guiones audio OK: {summary.get('audio_scripts_ok', 0)}")
        print(f"  Guiones a arreglar: {summary.get('audio_scripts_need_fix', 0)}")
        
        print("\n  Por persona:")
        for pid in ["P1", "P2", "P3"]:
            score = summary.get(f"{pid}_average_score", 0)
            words = summary.get(f"{pid}_average_words", 0)
            print(f"    {pid}: {score}/5.0 ({words} palabras)")
        
        print("-"*50)
        print(f"\n  Reporte guardado: {report_file}")
        print("="*50 + "\n")
        
        return results


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Evaluador de contenido')
    parser.add_argument('--output', '-o', default='evaluation_report.json',
                       help='Archivo de salida')
    parser.add_argument('--package', '-p', help='Evaluar solo un paquete')
    
    args = parser.parse_args()
    
    evaluator = ContentEvaluator()
    
    if args.package:
        package_dir = OUTPUTS_DIR / args.package
        if package_dir.exists():
            result = evaluator.evaluate_package(package_dir)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"Paquete no encontrado: {args.package}")
    else:
        evaluator.generate_report(args.output)


if __name__ == "__main__":
    main()