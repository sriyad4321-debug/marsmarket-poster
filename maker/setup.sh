#!/bin/bash
# Prepares a fresh workspace for the MarsMarket video maker. Free, open models only.
set -e
export MM_ASR="${MM_ASR:-$PWD/asr}"; mkdir -p "$MM_ASR"; B=https://github.com/k2-fsa/sherpa-onnx/releases/download
pip install -q --break-system-packages cairocffi soundfile numpy 2>/dev/null
[ -d "$MM_ASR/old/sherpa_onnx" ] || pip install -q --break-system-packages --target "$MM_ASR/old" sherpa-onnx==1.12.26 2>/dev/null
cd "$MM_ASR"
[ -f kokoro-multi-lang-v1_0/model.onnx ] || { curl -sfL -o k.tbz $B/tts-models/kokoro-multi-lang-v1_0.tar.bz2; tar xjf k.tbz; rm k.tbz; }
[ -d sherpa-onnx-whisper-small.en ] || { curl -sfL -o w.tbz $B/asr-models/sherpa-onnx-whisper-small.en.tar.bz2; tar xjf w.tbz; rm w.tbz; }
fc-list | grep -q "Archivo Black" || echo "WARNING: Archivo Black font missing, stop and report"
echo READY
