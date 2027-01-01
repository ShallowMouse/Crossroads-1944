#!/bin/bash
# Builds the Windows game from nothing: fetches the engine, the speech models and the Windows parts (each checked), then packs it.
# The scripts expect the sources at /home/claude, so on GitHub that is a link to this folder.
set -euo pipefail
cd /home/claude; V=${1:-1.0.0}; G=https://github.com
get(){ # address, file, sha256
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status; then return; fi; mkdir -p "$(dirname "$2")"; curl -fsSL --retry 4 -o "$2" "$1"; echo "$3  $2" | sha256sum -c --quiet; }
get $G/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 dl/tts.tar.bz2 82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427
get $G/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet_tdt_ctc_110m-en-36000-int8.tar.bz2 dl/asr.tar.bz2 17f945007b52ccd8b7200ffc7c5652e9e8e961dfdf479cefcabd06cf5703630b
mkdir -p gdc/tts; tar xjf dl/tts.tar.bz2 -C gdc/tts --strip-components=1 --no-same-owner; mv gdc/tts/LICENSE gdc/tts/CODE-LICENSE.txt; rm -f gdc/tts/README.md; cp gdc/voice/voice.bin gdc/tts/
mkdir -p dl/asr; tar xjf dl/asr.tar.bz2 -C dl/asr --no-same-owner; cp "$(find dl/asr -name model.int8.onnx)" "$(find dl/asr -name tokens.txt)" gdc/ear/
if [ ! -x gd/Godot_v4.7-stable_linux.x86_64 ]; then mkdir -p gd; curl -fsSL --retry 4 -o dl/godot.zip $G/godotengine/godot-builds/releases/download/4.7-stable/Godot_v4.7-stable_linux.x86_64.zip; unzip -oq dl/godot.zip -d gd; chmod +x gd/Godot_v4.7-stable_linux.x86_64; fi
T=~/.local/share/godot/export_templates/4.7.stable; if [ ! -f "$T/windows_release_x86_64.exe" ]; then mkdir -p "$T"; curl -fsSL --retry 4 -o dl/t.tpz $G/godotengine/godot-builds/releases/download/4.7-stable/Godot_v4.7-stable_export_templates.tpz; unzip -ojq dl/t.tpz 'templates/windows_*_x86_64.exe' 'templates/version.txt' -d "$T"; rm dl/t.tpz; fi
python3 -c 'import numpy' 2>/dev/null || pip install --quiet --break-system-packages numpy
cd gdc; npm install --no-audit --no-fund --silent
# worklets given as Windows paths need turning into addresses first
python3 - <<'P'
p='node_modules/node-web-audio-api/js/AudioWorkletGlobalScope.js';s=open(p).read()
if 'pathToFileURL' not in s:
    a='await import(moduleUrl);';assert s.count(a)==1;s="import {pathToFileURL} from 'node:url';\n"+s.replace(a,"await import(/^[A-Za-z]:/.test(moduleUrl)?pathToFileURL(moduleUrl).href:moduleUrl);");open(p,'w').write(s)
P
cd ../dl; mkdir -p n ../desk/tts/win/package ../gdc/win; npm pack --silent node-win-x64@22.24.0 sherpa-onnx-win-x64@2.0.4 >/dev/null; tar xzf node-win-x64-22.24.0.tgz -C n; tar xzf sherpa-onnx-win-x64-2.0.4.tgz -C ../desk/tts/win
cp "$(find n -name node.exe | head -1)" ../gdc/win/node.exe; cd ..; echo "f691be7921d1e32d13307f3ed4ef16958d2ea36b69586c5a51043cbd220ca825  gdc/win/node.exe" | sha256sum -c --quiet
sed -i "s/^config\/version=.*/config\/version=\"$V\"/" gdp/project.godot
# Godot prepares the textures once before it can export
xvfb-run -a gd/Godot_v4.7-stable_linux.x86_64 --headless --path gdp --import > dl/import.log 2>&1 || { tail -30 dl/import.log; exit 1; }
bash gdc/pack.sh
# must be there, or the game would not start
for f in "Crossroads 1944.exe" "Crossroads 1944.pck" godot_latency_upscaling.windows.template_release.x86_64.dll logic/node.exe logic/core.mjs logic/quesnoy.mjs logic/drop.mjs logic/skirmish.mjs logic/a/drop44.bin logic/a/drop44.mp3 logic/a/cw18.bin logic/a/us18.bin logic/a/furn44.bin logic/a/steps.bin logic/a/vis.bin logic/a/vis18.bin logic/a/vis44.bin logic/a/guns18.bin logic/voice.cjs logic/ear/ear.cjs logic/ear/mic.cjs logic/ear/devs.cjs logic/node_modules/three/build/three.module.js logic/ear/model.int8.onnx logic/tts/voice.bin logic/a/vis.bin logic/node_modules/onnxruntime-web/dist/ort-wasm-simd-threaded.wasm logic/node_modules/node-web-audio-api/node-web-audio-api.win32-x64-msvc.node; do [ -s "gdo/$f" ] || { echo "::error title=package::$f is missing"; exit 1; }; done
