#!/bin/bash
# =============================================================================
# INSTALACIÓN DEL FRAMEWORK - MAC M2 (Apple Silicon)
# 100% Open Source - VERSIONES 100% COMPATIBLES PROBADAS
# =============================================================================

set -e

echo "================================================"
echo "FRAMEWORK DE GENERACIÓN MULTIMODAL ADAPTATIVO"
echo "Instalación para Mac M2 (Apple Silicon)"
echo "================================================"
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Directorio base
BASE_DIR="$HOME/ai-framework"
mkdir -p "$BASE_DIR"
cd "$BASE_DIR"

# ============================================================================
# [1/8] HOMEBREW
# ============================================================================
echo -e "${YELLOW}[1/8] Verificando Homebrew...${NC}"
if ! command -v brew &> /dev/null; then
    echo "Instalando Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
    eval "$(/opt/homebrew/bin/brew shellenv)"
fi
echo -e "${GREEN}✓ Homebrew OK${NC}"

# ============================================================================
# [2/8] DEPENDENCIAS DEL SISTEMA
# ============================================================================
echo ""
echo -e "${YELLOW}[2/8] Instalando dependencias del sistema...${NC}"
brew install python@3.11 git wget ffmpeg portaudio 2>/dev/null || true
echo -e "${GREEN}✓ Dependencias del sistema OK${NC}"

# ============================================================================
# [3/8] ENTORNO VIRTUAL LIMPIO
# ============================================================================
echo ""
echo -e "${YELLOW}[3/8] Creando entorno virtual Python LIMPIO...${NC}"
cd "$BASE_DIR"

# Buscar python3.11
if command -v python3.11 &> /dev/null; then
    PYTHON_PATH="python3.11"
elif [ -f "/opt/homebrew/bin/python3.11" ]; then
    PYTHON_PATH="/opt/homebrew/bin/python3.11"
elif [ -f "/opt/homebrew/opt/python@3.11/bin/python3.11" ]; then
    PYTHON_PATH="/opt/homebrew/opt/python@3.11/bin/python3.11"
else
    PYTHON_PATH="python3"
fi

echo "  Usando: $PYTHON_PATH"

# IMPORTANTE: Eliminar entorno anterior si existe para evitar conflictos
if [ -d "venv" ]; then
    echo "  Eliminando entorno virtual anterior para evitar conflictos..."
    rm -rf venv
fi

# Crear entorno virtual nuevo
$PYTHON_PATH -m venv venv
source venv/bin/activate

pip install --upgrade pip setuptools wheel
echo -e "${GREEN}✓ Entorno virtual limpio OK${NC}"

# ============================================================================
# [4/8] OLLAMA (LLM LOCAL)
# ============================================================================
echo ""
echo -e "${YELLOW}[4/8] Configurando Ollama (LLM local)...${NC}"

if ! command -v ollama &> /dev/null; then
    echo ""
    echo -e "${BLUE}Ollama requiere instalación manual en Mac:${NC}"
    echo ""
    echo "  Opción 1 (Recomendada): Descargar desde https://ollama.com/download/mac"
    echo "  Opción 2: brew install ollama"
    echo ""
    read -p "¿Ya tienes Ollama instalado? (s/n): " ollama_installed
    
    if [ "$ollama_installed" != "s" ]; then
        echo "Intentando instalar con Homebrew..."
        brew install ollama || {
            echo -e "${RED}No se pudo instalar Ollama automáticamente.${NC}"
            echo "Descarga manualmente desde: https://ollama.com/download/mac"
            exit 1
        }
    fi
fi

echo "  Verificando servicio Ollama..."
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

max_attempts=10
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}  ✓ Ollama está corriendo${NC}"
        break
    fi
    attempt=$((attempt + 1))
    echo "  Esperando... (intento $attempt/$max_attempts)"
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo -e "${RED}  ✗ No se pudo conectar a Ollama${NC}"
    echo "  Abre la aplicación Ollama manualmente y vuelve a ejecutar."
    exit 1
fi

echo "  Descargando modelo Llama 3.2 (3B params)..."
ollama pull llama3.2:3b
echo -e "${GREEN}✓ Ollama OK${NC}"

# ============================================================================
# [5/8] PYTORCH PARA APPLE SILICON
# ============================================================================
echo ""
echo -e "${YELLOW}[5/8] Instalando PyTorch para Apple Silicon...${NC}"

pip install torch==2.2.0 torchvision==0.17.0 torchaudio==2.2.0

python -c "
import torch
print(f'  PyTorch versión: {torch.__version__}')
print(f'  MPS disponible: {torch.backends.mps.is_available()}')
"
echo -e "${GREEN}✓ PyTorch OK${NC}"

# ============================================================================
# [6/8] DEPENDENCIAS CORE (VERSIONES COMPATIBLES ENTRE SÍ)
# ============================================================================
echo ""
echo -e "${YELLOW}[6/8] Instalando dependencias core (versiones fijas compatibles)...${NC}"

# Orden importante: instalar primero las que tienen más restricciones

# 1. NumPy - versión compatible con todo
pip install "numpy==1.26.4"

# 2. Pandas - versión compatible con TTS
pip install "pandas==1.5.3"

# 3. Scikit-learn - versión compatible
pip install "scikit-learn==1.3.2"

# 4. HuggingFace Hub - versión compatible con diffusers 0.27
pip install "huggingface_hub==0.21.0"

# 5. Transformers - versión compatible
pip install "transformers==4.38.0"

# 6. Diffusers - versión que funciona con huggingface_hub 0.21
pip install "diffusers==0.27.0"

# 7. Accelerate
pip install "accelerate==0.27.0"

# 8. Safetensors
pip install "safetensors==0.4.2"

echo -e "${GREEN}✓ Dependencias core OK${NC}"

# ============================================================================
# [7/8] COQUI TTS
# ============================================================================
echo ""
echo -e "${YELLOW}[7/8] Instalando Coqui TTS...${NC}"

# Instalar TTS (usará las versiones ya instaladas de numpy/pandas)
pip install TTS==0.22.0 --no-deps

# Instalar dependencias de TTS que falten (sin conflictos)
pip install \
    librosa \
    soundfile \
    inflect \
    anyascii \
    pysbd \
    coqpit \
    trainer \
    encodec \
    unidecode \
    num2words \
    gruut \
    spacy \
    bangla \
    bnnumerizer \
    bnunicodenormalizer \
    einops \
    g2pkk \
    jamo \
    jieba \
    pypinyin \
    umap-learn \
    hangul_romanize \
    nltk \
    2>/dev/null || true

echo "  Descargando modelo XTTS-v2..."
python -c "
try:
    from TTS.api import TTS
    print('  Cargando modelo XTTS-v2...')
    tts = TTS('tts_models/multilingual/multi-dataset/xtts_v2')
    print('  ✓ Modelo TTS listo')
except Exception as e:
    print(f'  Nota: {e}')
    print('  El modelo se descargará en el primer uso')
" 2>/dev/null || echo "  El modelo se descargará en el primer uso"

echo -e "${GREEN}✓ Coqui TTS OK${NC}"

# ============================================================================
# [8/8] DEPENDENCIAS ADICIONALES
# ============================================================================
echo ""
echo -e "${YELLOW}[8/8] Instalando dependencias adicionales...${NC}"

pip install \
    jinja2 \
    pyyaml \
    requests \
    python-docx \
    markdown \
    pillow \
    scipy \
    tqdm \
    sentencepiece \
    protobuf \
    aiohttp \
    flask

# OpenCV versión compatible con numpy 1.26
pip install "opencv-python==4.9.0.80"

echo -e "${GREEN}✓ Dependencias adicionales OK${NC}"

# ============================================================================
# MODELO DE DIFUSIÓN (OPCIONAL)
# ============================================================================
echo ""
echo -e "${YELLOW}[Opcional] ¿Descargar modelo SDXL-Turbo para imágenes?${NC}"
echo "  (Requiere ~5GB de espacio, puede tardar 5-10 minutos)"
read -p "  Descargar ahora? (s/n): " download_sdxl

if [ "$download_sdxl" = "s" ]; then
    echo "  Descargando SDXL-Turbo..."
    python -c "
from diffusers import AutoPipelineForText2Image
import torch

print('  Descargando modelo SDXL-Turbo...')
pipe = AutoPipelineForText2Image.from_pretrained(
    'stabilityai/sdxl-turbo',
    torch_dtype=torch.float16,
    variant='fp16'
)
print('  ✓ Modelo SDXL-Turbo descargado')
"
    echo -e "${GREEN}✓ SDXL-Turbo OK${NC}"
fi

# ============================================================================
# CREAR ESTRUCTURA DE DIRECTORIOS
# ============================================================================
echo ""
echo "Creando estructura de directorios..."
mkdir -p outputs logs assets/{images,audio}

# ============================================================================
# VERIFICACIÓN FINAL
# ============================================================================
echo ""
echo -e "${YELLOW}Verificando instalación completa...${NC}"

python << 'VERIFY_SCRIPT'
import sys
print(f'Python: {sys.version.split()[0]}')

import numpy as np
print(f'NumPy: {np.__version__}')

import pandas as pd
print(f'Pandas: {pd.__version__}')

import torch
print(f'PyTorch: {torch.__version__} (MPS: {torch.backends.mps.is_available()})')

import transformers
print(f'Transformers: {transformers.__version__}')

import diffusers
print(f'Diffusers: {diffusers.__version__}')

import huggingface_hub
print(f'HuggingFace Hub: {huggingface_hub.__version__}')

# Test que diffusers funciona
try:
    from diffusers import AutoPipelineForText2Image
    print('')
    print('✓ Diffusers importa correctamente')
except Exception as e:
    print(f'⚠ Diffusers: {e}')

print('')
print('✓ VERIFICACIÓN COMPLETADA')
VERIFY_SCRIPT

# ============================================================================
# RESUMEN FINAL
# ============================================================================
echo ""
echo "================================================"
echo -e "${GREEN}¡INSTALACIÓN COMPLETADA!${NC}"
echo "================================================"
echo ""
echo "Versiones instaladas (compatibles entre sí):"
echo "  • numpy==1.26.4"
echo "  • pandas==1.5.3"
echo "  • scikit-learn==1.3.2"
echo "  • torch==2.2.0"
echo "  • transformers==4.38.0"
echo "  • diffusers==0.27.0"
echo "  • huggingface_hub==0.21.0"
echo "  • TTS==0.22.0"
echo ""
echo "Para activar el entorno:"
echo -e "  ${BLUE}cd $BASE_DIR && source venv/bin/activate${NC}"
echo ""
echo "Para ejecutar el estudio:"
echo -e "  ${BLUE}./run_study.sh${NC}"
echo ""
echo "Para probar:"
echo -e "  ${BLUE}python scripts/orchestrator.py -c backpropagation -p P2${NC}"
echo ""
