#!/usr/bin/env bash

BASE_DIR="/home/ach221/software/redfun"
SANDBOX_DIR="$BASE_DIR/llm-sandbox"   # change to llm-sandmoix if you renamed the folder

export PATH="$BASE_DIR:$BASE_DIR/ollama/bin:$PATH"
export OLLAMA_MODELS="$BASE_DIR/models"

export OLLAMA_FLASH_ATTENTION=1
export OLLAMA_KV_CACHE_TYPE=q8_0

# 1. Start Ollama in the background if not already running
if ! pgrep -u "$USER" -x ollama > /dev/null; then
    echo "Starting Ollama server..."
    nohup ollama serve > "$BASE_DIR/ollama/server.log" 2>&1 &
    for _ in {1..15}; do
        ollama list > /dev/null 2>&1 && break
        sleep 0.5
    done
else
    echo "Ollama server already running."
fi

# 2. Show available models and enter the sandbox environment
ollama list
echo ""
echo "Ready. Run 'pkill -u $USER -x ollama' when you finish to free GPU memory."

cd "$SANDBOX_DIR" || exit 1
source "$SANDBOX_DIR/.venv/bin/activate"

# Keep the activated .venv open if executed directly (./start.sh) instead of sourced
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    exec bash --init-file <(echo "source ~/.bashrc; source \"$SANDBOX_DIR/.venv/bin/activate\"")
fi
