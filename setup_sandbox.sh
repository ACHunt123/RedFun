#!/usr/bin/env bash
# Roughly waht was done to setup the sandbox - i have forgotten, but have kept a rough record in case of fire

set -euo pipefail

PROJECT_DIR="/home/ach221/software/redfun/llm-sandbox"
VENV_DIR="$PROJECT_DIR/.venv"
MODEL_NAME="qwen3.5:4b"

# 1. Install Ollama (if missing) and ensure the server is running
if ! command -v ollama &> /dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh
fi

if ! pgrep -x "ollama" > /dev/null; then
    nohup ollama serve > /tmp/ollama.log 2>&1 &
    sleep 2
fi

# 2. Pull the model used for both the 1-token bouncer and generator
ollama pull "$MODEL_NAME"

# 3. Set up the project virtual environment
mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

if [ ! -d "$VENV_DIR" ]; then
    if command -v uv &> /dev/null; then
        uv venv "$VENV_DIR"
    else
        python3 -m venv "$VENV_DIR"
    fi
fi

# 4. Install Python dependencies (handles uv venvs that omit pip)
if command -v uv &> /dev/null; then
    uv pip install --python "$VENV_DIR/bin/python" ollama ipykernel jupyterlab
else
    "$VENV_DIR/bin/python" -m ensurepip --upgrade
    "$VENV_DIR/bin/python" -m pip install ollama ipykernel jupyterlab
fi

# 5. Register the .venv as a Jupyter kernel for VS Code / JupyterLab
"$VENV_DIR/bin/python" -m ipykernel install \
    --user \
    --name llm-sandbox \
    --display-name "Python (llm-sandbox)"

# 6. Verify the model and registered kernel
ollama list
"$VENV_DIR/bin/jupyter" kernelspec list