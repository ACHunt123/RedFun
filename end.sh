#!/usr/bin/env bash

# 1. Stop the Ollama server and any active model runner processes
if pgrep -u "$USER" -f "ollama" > /dev/null; then
    echo "Stopping Ollama server and unloading models..."
    pkill -u "$USER" -x ollama || true
    pkill -u "$USER" -f "ollama runner" || true
    sleep 1
else
    echo "Ollama is not running."
fi

# 2. Verify all Ollama processes have exited
if pgrep -u "$USER" -f "ollama" > /dev/null; then
    echo "Force-stopping remaining Ollama processes..."
    pkill -9 -u "$USER" -f "ollama" || true
else
    echo "Confirmed: Ollama stopped and GPU/RAM freed."
fi

# 3. Deactivate the virtual environment (if sourced) or remind to exit subshell
if [[ "${BASH_SOURCE[0]}" != "${0}" ]] && type deactivate > /dev/null 2>&1; then
    deactivate
    echo "Virtual environment deactivated."
elif [[ -n "$VIRTUAL_ENV" ]]; then
    echo "Type 'exit' to close the sandbox subshell (or 'deactivate' to stay in this directory)."
fi
