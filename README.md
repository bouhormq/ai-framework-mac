# Framework de Generación de Contenido Explicativo de IA Multimodal Adaptativo

## 🎯 Descripción

Este framework genera contenido educativo sobre conceptos de Inteligencia Artificial, adaptado a tres audiencias diferentes:

- **P1 (Experto)**: Ingenieros y científicos de datos
- **P2 (Adolescente)**: Jóvenes de 14-17 años curiosos por la tecnología
- **P3 (Niño)**: Niños de 8-10 años

Para cada concepto y audiencia, genera:
- 📝 **Texto**: Artículo técnico / Artículo divulgativo / Cuento
- 🖼️ **Imagen**: Diagrama técnico / Ilustración Kurzgesagt / Ilustración infantil
- 🔊 **Audio**: Narración adaptada al estilo de cada audiencia

## 🛠️ Stack Tecnológico (100% Open Source)

| Componente | Tecnología | Propósito |
|------------|------------|-----------|
| LLM | Ollama + Llama 3.2 | Generación de texto |
| Imágenes | SDXL-Turbo + Diffusers | Generación de imágenes |
| Audio | Coqui TTS (XTTS-v2) | Text-to-Speech |
| Orquestación | Python 3.11 | Scripts de automatización |

## 📋 Requisitos

- **macOS** con chip Apple Silicon (M1/M2/M3)
- **16GB RAM** mínimo (recomendado 32GB)
- **50GB** espacio en disco
- **Python 3.11+**
- **Homebrew**

## 🚀 Instalación Rápida

```bash
# 1. Clonar/descargar el proyecto
cd ~/
mkdir ai-framework && cd ai-framework

# 2. Ejecutar instalación
chmod +x install_mac_m2.sh
./install_mac_m2.sh

# 3. Activar entorno
source venv/bin/activate

# 4. Verificar instalación
python scripts/orchestrator.py --list
```

## 📖 Uso

### Ejecutar Estudio Completo

```bash
./run_study.sh
```

Esto abrirá un menú interactivo con opciones.

### Comandos Individuales

```bash
# Activar entorno
source venv/bin/activate

# Listar conceptos y personas
python scripts/orchestrator.py --list

# Generar contenido para un concepto específico
python scripts/orchestrator.py --concepto backpropagation

# Generar contenido para una persona específica
python scripts/orchestrator.py --persona P2

# Generar un paquete específico
python scripts/orchestrator.py --concepto transformers --persona P3

# Generar imágenes
python scripts/image_generator.py --all-packages
python scripts/image_generator.py --persona P2 --concepto backpropagation

# Generar audio
python scripts/audio_generator.py --all-packages
python scripts/audio_generator.py --persona P3 --test

# Evaluar resultados
python scripts/evaluator.py
```

## 📁 Estructura del Proyecto

```
ai-framework/
├── config.yaml              # Configuración principal
├── install_mac_m2.sh        # Script de instalación
├── run_study.sh             # Script de ejecución
├── prompts/                 # Prompts del framework
│   ├── 01_meta_ncr.txt      # Generador de NCR
│   ├── 02_columna_vertebral.txt
│   ├── 03_generacion_P1.txt # Experto
│   ├── 04_generacion_P2.txt # Adolescente
│   └── 05_generacion_P3.txt # Niño
├── scripts/                 # Scripts Python
│   ├── orchestrator.py      # Orquestador principal
│   ├── image_generator.py   # Generación de imágenes
│   ├── audio_generator.py   # Generación de audio
│   └── evaluator.py         # Evaluación de métricas
├── outputs/                 # Contenido generado
│   ├── P1_backpropagation/
│   │   ├── package.json     # Datos completos
│   │   ├── texto.md         # Texto generado
│   │   ├── prompt_imagen.txt
│   │   ├── guion_audio.txt
│   │   ├── imagen.png       # Imagen generada
│   │   └── audio.wav        # Audio generado
│   └── ...
├── assets/                  # Recursos adicionales
├── logs/                    # Registros de ejecución
└── evaluation_report.json   # Reporte de métricas
```

## 📊 Conceptos Incluidos (10)

1. **Backpropagation** - Retropropagación
2. **Transformers** - Arquitectura Transformer
3. **Attention** - Mecanismo de Atención
4. **Neural Networks** - Redes Neuronales
5. **Gradient Descent** - Descenso de Gradiente
6. **Overfitting** - Sobreajuste
7. **CNN** - Redes Convolucionales
8. **RNN** - Redes Recurrentes
9. **Generative AI** - IA Generativa
10. **AI Ethics** - Ética en IA

## 🎯 KPIs del Framework

| Métrica | Objetivo | Descripción |
|---------|----------|-------------|
| Fidelidad Conceptual | > 4.5/5 | Precisión técnica |
| Coherencia Narrativa | > 4.7/5 | Consistencia entre modalidades |
| Eficiencia de Prompt | < 3 iter | Iteraciones para generar |

## ⏱️ Tiempos Estimados

| Tarea | Tiempo (Mac M2) |
|-------|-----------------|
| Instalación | 15-30 min |
| 1 paquete (texto) | 2-5 min |
| 1 imagen | 10-30 seg |
| 1 audio (3 min) | 2-4 min |
| Estudio completo (30 paquetes) | 3-6 horas |

## 🔧 Solución de Problemas

### Ollama no responde
```bash
# Reiniciar Ollama
pkill ollama
ollama serve &
```

### Error de memoria con SDXL
```bash
# Usar modelo más ligero
# En image_generator.py, cambiar a:
# "stabilityai/sdxl-turbo" (más rápido, menos memoria)
```

### TTS muy lento
```bash
# El TTS funciona mejor en CPU en Mac
# Ya está configurado así por defecto
```

## 📄 Licencia

Este proyecto es para fines educativos y de investigación.
Todos los componentes utilizados son open source.

## 🤝 Contribuir

1. Fork del repositorio
2. Crear rama feature (`git checkout -b feature/mejora`)
3. Commit cambios (`git commit -am 'Añade mejora'`)
4. Push a la rama (`git push origin feature/mejora`)
5. Crear Pull Request

---

**Desarrollado como parte del Framework para la Generación de Contenido Explicativo de IA Multimodal Adaptativo**
# ai-framework-mac
