DEST="/home/ach221/software/redfun"   # change this to your target path
mkdir -p "$DEST"

# 1. Stop Ollama before moving its binary or model weights
pkill -f "ollama serve" || true

# 2. Move Ollama, downloaded models, uv, and your sandbox folder
mv ~/ollama "$DEST/ollama"
[ -d ~/.ollama/models ] && mv ~/.ollama/models "$DEST/models"
mv ~/.local/bin/uv ~/.local/bin/uvx "$DEST/"
rm -rf ~/llm-sandbox/.venv
mv ~/llm-sandbox "$DEST/llm-sandbox"

# 3. Update environment variables (add these to ~/.bashrc to make them permanent)
export PATH="$DEST:$DEST/ollama/bin:$PATH"
export OLLAMA_MODELS="$DEST/models"

# 4. Recreate the Python venv in the new location and restart Ollama
cd "$DEST/llm-sandbox"
uv venv --python 3.12
source .venv/bin/activate
uv pip install ollama numpy zstandard

ollama serve > "$DEST/ollama/server.log" 2>&1 &
sleep 3
ollama list   # confirms your pulled models are still recognized