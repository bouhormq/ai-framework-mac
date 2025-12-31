#!/bin/bash
# =============================================================================
# SCRIPT PRINCIPAL - EJECUTAR ESTUDIO COMPLETO
# Framework de Generación Multimodal Adaptativo
# Mac M2 - 100% Open Source
# =============================================================================

set -e

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  FRAMEWORK DE GENERACIÓN MULTIMODAL ADAPTATIVO            ║${NC}"
echo -e "${BLUE}║  Ejecución del Estudio Completo - Mac M2                  ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Directorio del script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/ai-framework"

# Crear directorios
mkdir -p "$SCRIPT_DIR/outputs" "$SCRIPT_DIR/logs" "$SCRIPT_DIR/assets/images" "$SCRIPT_DIR/assets/audio"

# Buscar entorno virtual
VENV_PATH=""
if [ -d "$SCRIPT_DIR/venv" ]; then
    VENV_PATH="$SCRIPT_DIR/venv"
elif [ -d "$INSTALL_DIR/venv" ]; then
    VENV_PATH="$INSTALL_DIR/venv"
elif [ -d "$HOME/venv" ]; then
    VENV_PATH="$HOME/venv"
fi

if [ -z "$VENV_PATH" ]; then
    echo -e "${RED}✗ Entorno virtual no encontrado${NC}"
    echo "Ejecuta primero: ./install_mac_m2.sh"
    exit 1
fi

# Activar entorno virtual
echo -e "${YELLOW}[1/6] Activando entorno virtual...${NC}"
echo "  Usando: $VENV_PATH"
source "$VENV_PATH/bin/activate"
echo -e "${GREEN}✓ Entorno activado${NC}"

cd "$SCRIPT_DIR"

# IMPORTANTE: Forzar output sin buffer para ver logs en tiempo real
export PYTHONUNBUFFERED=1

# Verificar Ollama
echo ""
echo -e "${YELLOW}[2/6] Verificando Ollama...${NC}"

if ! command -v ollama &> /dev/null; then
    echo -e "${RED}✗ Ollama no instalado${NC}"
    exit 1
fi

if ! pgrep -f "ollama" > /dev/null 2>&1; then
    echo "  Iniciando Ollama..."
    if [ -d "/Applications/Ollama.app" ]; then
        open -a Ollama
        sleep 5
    else
        ollama serve &
        sleep 3
    fi
fi

if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ollama OK${NC}"
else
    echo -e "${RED}✗ Ollama no responde${NC}"
    exit 1
fi

# Verificar modelo
if ! ollama list | grep -q "llama3.2"; then
    echo "  Descargando modelo llama3.2:3b..."
    ollama pull llama3.2:3b
fi

# Menú
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo "¿Qué deseas ejecutar?"
echo ""
echo "  1) Estudio completo (10 conceptos × 3 personas = 30 paquetes)"
echo "  2) Un concepto para todas las personas"
echo "  3) Todos los conceptos para una persona"
echo "  4) Un concepto y una persona específicos"
echo "  5) Solo generar imágenes (requiere contenido previo)"
echo "  6) Solo generar audio (requiere contenido previo)"
echo "  7) Solo evaluar (requiere contenido previo)"
echo "  8) Listar conceptos y personas disponibles"
echo "  9) Limpiar imágenes/audio generados"
echo "  0) Salir"
echo ""
read -p "Opción [0-9]: " option

case $option in
    1)
        echo ""
        echo -e "${YELLOW}[3/6] Generando contenido textual (30 paquetes)...${NC}"
        echo "  Esto puede tardar varias horas..."
        echo ""
        
        # python -u = unbuffered output (tiempo real)
        python -u scripts/orchestrator.py 2>&1 | tee logs/generation_$(date +%Y%m%d_%H%M%S).log
        
        echo ""
        echo -e "${YELLOW}[4/6] ¿Generar imágenes? (puede tardar ~30 min)${NC}"
        read -p "Continuar? (s/n): " gen_images
        
        if [ "$gen_images" = "s" ]; then
            python -u scripts/image_generator.py --all-packages --create-missing-prompts 2>&1 | tee logs/images_$(date +%Y%m%d_%H%M%S).log
        fi
        
        echo ""
        echo -e "${YELLOW}[5/6] ¿Generar audio? (puede tardar ~20 min)${NC}"
        read -p "Continuar? (s/n): " gen_audio
        
        if [ "$gen_audio" = "s" ]; then
            python -u scripts/audio_generator.py --all-packages 2>&1 | tee logs/audio_$(date +%Y%m%d_%H%M%S).log
        fi
        
        echo ""
        echo -e "${YELLOW}[6/6] Evaluando resultados...${NC}"
        python -u scripts/evaluator.py
        ;;
        
    2)
        echo ""
        echo "Conceptos disponibles:"
        echo "  backpropagation, transformers, attention, neural_networks,"
        echo "  gradient_descent, overfitting, cnn, rnn, generative_ai, ai_ethics"
        echo ""
        read -p "ID del concepto: " concepto
        
        python -u scripts/orchestrator.py --concepto "$concepto" 2>&1 | tee logs/gen_${concepto}_$(date +%Y%m%d_%H%M%S).log
        ;;
        
    3)
        echo ""
        echo "Personas disponibles:"
        echo "  P1 - Experto/Ingeniero"
        echo "  P2 - Adolescente"
        echo "  P3 - Niño"
        echo ""
        read -p "ID de persona (P1/P2/P3): " persona
        
        python -u scripts/orchestrator.py --persona "$persona" 2>&1 | tee logs/gen_${persona}_$(date +%Y%m%d_%H%M%S).log
        ;;
        
    4)
        echo ""
        echo "Conceptos: backpropagation, transformers, attention, neural_networks,"
        echo "           gradient_descent, overfitting, cnn, rnn, generative_ai, ai_ethics"
        echo ""
        echo "Personas: P1 (Experto), P2 (Adolescente), P3 (Niño)"
        echo ""
        read -p "ID del concepto: " concepto
        read -p "ID de persona (P1/P2/P3): " persona
        
        python -u scripts/orchestrator.py --concepto "$concepto" --persona "$persona" 2>&1 | tee logs/gen_${persona}_${concepto}_$(date +%Y%m%d_%H%M%S).log
        ;;
        
    5)
        echo ""
        # Contar imágenes existentes
        img_count=$(find "$SCRIPT_DIR/outputs" -name "imagen.png" 2>/dev/null | wc -l | tr -d ' ')
        
        if [ "$img_count" -gt 0 ]; then
            echo -e "${YELLOW}Se encontraron $img_count imágenes existentes.${NC}"
            echo ""
            echo "¿Qué deseas hacer?"
            echo "  1) Regenerar todas (sobrescribir)"
            echo "  2) Solo generar las faltantes"
            echo "  3) Eliminar todas y regenerar"
            echo "  0) Cancelar"
            echo ""
            read -p "Opción [0-3]: " img_option
            
            case $img_option in
                1)
                    echo -e "${YELLOW}Regenerando todas las imágenes...${NC}"
                    python -u scripts/image_generator.py --all-packages --create-missing-prompts 2>&1 | tee logs/images_$(date +%Y%m%d_%H%M%S).log
                    ;;
                2)
                    echo -e "${YELLOW}Generando solo imágenes faltantes...${NC}"
                    python -u scripts/image_generator.py --all-packages --create-missing-prompts --skip-existing 2>&1 | tee logs/images_$(date +%Y%m%d_%H%M%S).log
                    ;;
                3)
                    echo "Eliminando imágenes existentes..."
                    find "$SCRIPT_DIR/outputs" -name "imagen.png" -delete
                    echo -e "${GREEN}✓ Imágenes eliminadas${NC}"
                    echo ""
                    echo -e "${YELLOW}Generando nuevas imágenes...${NC}"
                    python -u scripts/image_generator.py --all-packages --create-missing-prompts 2>&1 | tee logs/images_$(date +%Y%m%d_%H%M%S).log
                    ;;
                *)
                    echo "Cancelado."
                    exit 0
                    ;;
            esac
        else
            echo -e "${YELLOW}Generando imágenes para todos los paquetes...${NC}"
            python -u scripts/image_generator.py --all-packages --create-missing-prompts 2>&1 | tee logs/images_$(date +%Y%m%d_%H%M%S).log
        fi
        ;;
        
    6)
        echo ""
        # Contar audios existentes
        audio_count=$(find "$SCRIPT_DIR/outputs" -name "audio.wav" 2>/dev/null | wc -l | tr -d ' ')
        
        if [ "$audio_count" -gt 0 ]; then
            echo -e "${YELLOW}Se encontraron $audio_count audios existentes.${NC}"
            echo ""
            echo "¿Qué deseas hacer?"
            echo "  1) Regenerar todos (sobrescribir)"
            echo "  2) Solo generar los faltantes"
            echo "  3) Eliminar todos y regenerar"
            echo "  0) Cancelar"
            echo ""
            read -p "Opción [0-3]: " audio_option
            
            case $audio_option in
                1)
                    echo -e "${YELLOW}Regenerando todos los audios...${NC}"
                    python -u scripts/audio_generator.py --all-packages 2>&1 | tee logs/audio_$(date +%Y%m%d_%H%M%S).log
                    ;;
                2)
                    echo -e "${YELLOW}Generando solo audios faltantes...${NC}"
                    python -u scripts/audio_generator.py --all-packages --skip-existing 2>&1 | tee logs/audio_$(date +%Y%m%d_%H%M%S).log
                    ;;
                3)
                    echo "Eliminando audios existentes..."
                    find "$SCRIPT_DIR/outputs" -name "audio.wav" -delete
                    echo -e "${GREEN}✓ Audios eliminados${NC}"
                    echo ""
                    echo -e "${YELLOW}Generando nuevos audios...${NC}"
                    python -u scripts/audio_generator.py --all-packages 2>&1 | tee logs/audio_$(date +%Y%m%d_%H%M%S).log
                    ;;
                *)
                    echo "Cancelado."
                    exit 0
                    ;;
            esac
        else
            echo -e "${YELLOW}Generando audio para todos los paquetes...${NC}"
            python -u scripts/audio_generator.py --all-packages 2>&1 | tee logs/audio_$(date +%Y%m%d_%H%M%S).log
        fi
        ;;
        
    7)
        echo ""
        echo -e "${YELLOW}Evaluando paquetes existentes...${NC}"
        python -u scripts/evaluator.py
        ;;
        
    8)
        echo ""
        echo "=== CONCEPTOS DISPONIBLES ==="
        echo "  - backpropagation (Retropropagación)"
        echo "  - transformers (Arquitectura Transformer)"
        echo "  - attention (Mecanismo de Atención)"
        echo "  - neural_networks (Redes Neuronales)"
        echo "  - gradient_descent (Descenso de Gradiente)"
        echo "  - overfitting (Sobreajuste)"
        echo "  - cnn (Redes Convolucionales)"
        echo "  - rnn (Redes Recurrentes)"
        echo "  - generative_ai (IA Generativa)"
        echo "  - ai_ethics (Ética en IA)"
        echo ""
        echo "=== PERSONAS DISPONIBLES ==="
        echo "  - P1: Experto/Ingeniero (25-45 años)"
        echo "  - P2: Adolescente (14-17 años)"
        echo "  - P3: Niño (8-10 años)"
        echo ""
        ;;
    
    9)
        echo ""
        echo "=== LIMPIAR CONTENIDO GENERADO ==="
        echo ""
        
        img_count=$(find "$SCRIPT_DIR/outputs" -name "imagen.png" 2>/dev/null | wc -l | tr -d ' ')
        audio_count=$(find "$SCRIPT_DIR/outputs" -name "audio.wav" 2>/dev/null | wc -l | tr -d ' ')
        
        echo "Contenido encontrado:"
        echo "  🖼  Imágenes: $img_count"
        echo "  🔊 Audios: $audio_count"
        echo ""
        echo "¿Qué deseas eliminar?"
        echo "  1) Solo imágenes"
        echo "  2) Solo audios"
        echo "  3) Imágenes y audios"
        echo "  4) Todo (incluye textos y paquetes)"
        echo "  0) Cancelar"
        echo ""
        read -p "Opción [0-4]: " clean_option
        
        case $clean_option in
            1)
                if [ "$img_count" -gt 0 ]; then
                    find "$SCRIPT_DIR/outputs" -name "imagen.png" -delete
                    echo -e "${GREEN}✓ $img_count imágenes eliminadas${NC}"
                else
                    echo "No hay imágenes que eliminar."
                fi
                ;;
            2)
                if [ "$audio_count" -gt 0 ]; then
                    find "$SCRIPT_DIR/outputs" -name "audio.wav" -delete
                    echo -e "${GREEN}✓ $audio_count audios eliminados${NC}"
                else
                    echo "No hay audios que eliminar."
                fi
                ;;
            3)
                find "$SCRIPT_DIR/outputs" -name "imagen.png" -delete
                find "$SCRIPT_DIR/outputs" -name "audio.wav" -delete
                echo -e "${GREEN}✓ Imágenes y audios eliminados${NC}"
                ;;
            4)
                echo ""
                echo -e "${RED}⚠ ATENCIÓN: Esto eliminará TODOS los paquetes generados.${NC}"
                read -p "¿Estás seguro? (escribe 'SI' para confirmar): " confirm
                if [ "$confirm" = "SI" ]; then
                    rm -rf "$SCRIPT_DIR/outputs"/*
                    echo -e "${GREEN}✓ Todo el contenido eliminado${NC}"
                else
                    echo "Cancelado."
                fi
                ;;
            *)
                echo "Cancelado."
                ;;
        esac
        ;;
        
    0)
        echo "¡Hasta luego!"
        exit 0
        ;;
        
    *)
        echo "Opción no válida"
        exit 1
        ;;
esac

# Resumen final
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ EJECUCIÓN COMPLETADA${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo "Resultados en:"
echo "  📁 $SCRIPT_DIR/outputs/    - Paquetes de contenido"
echo "  📊 evaluation_report.json  - Métricas"
echo "  📝 $SCRIPT_DIR/logs/       - Registros de ejecución"
echo ""

if [ -f "$SCRIPT_DIR/evaluation_report.json" ]; then
    echo "Resumen rápido:"
    python -c "
import json
with open('evaluation_report.json') as f:
    data = json.load(f)
    s = data.get('summary', {})
    print(f\"  Total paquetes: {s.get('total_packages', 0)}\")
    print(f\"  Score promedio: {s.get('avg_overall_score', 0)}/5.0\")
" 2>/dev/null || true
fi

echo ""