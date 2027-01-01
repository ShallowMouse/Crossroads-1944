set -e
cd /home/claude/gdc; python3 build.py; python3 build_lq.py; python3 build_drop.py
for q in core quesnoy drop; do npx esbuild $q.mjs --bundle --platform=node --format=esm --outfile=dist/$q.mjs --external:node-web-audio-api --external:'./a/*' --legal-comments=none --banner:js='import{createRequire as __cr}from"module";const require=__cr(import.meta.url);' --log-level=error; done
O="/home/claude/gdo"; rm -rf $O; mkdir -p $O/logic/node_modules; L=$O/logic
cp dist/core.mjs dist/quesnoy.mjs dist/drop.mjs page.html voices.mp3 voice.cjs $L/; cp -r a $L/a; cp -rL tts $L/tts; mkdir -p $L/ear; cp ear/* $L/ear/; npx esbuild ear/ear.mjs --bundle --platform=node --format=esm --external:onnxruntime-web --outfile=$L/ear/ear.mjs --allow-overwrite --log-level=error; mkdir -p $L/node_modules/onnxruntime-web/dist $L/node_modules/onnxruntime-common; cp node_modules/onnxruntime-web/package.json $L/node_modules/onnxruntime-web/; cp node_modules/onnxruntime-web/dist/{ort.node.min.mjs,ort.node.min.js,ort-wasm-simd-threaded.mjs,ort-wasm-simd-threaded.wasm} $L/node_modules/onnxruntime-web/dist/; T3=$(dirname $(node -p 'require.resolve("three")'))/..; mkdir -p $L/node_modules/three/build; cp $T3/package.json $T3/LICENSE $L/node_modules/three/; cp $T3/build/three.module.js $T3/build/three.core.js $L/node_modules/three/build/ 2>/dev/null || cp $T3/build/three.module.js $L/node_modules/three/build/; cp -r node_modules/onnxruntime-common/{package.json,dist} $L/node_modules/onnxruntime-common/; echo '{"type":"module"}' > $L/package.json
cd node_modules; cp -r sherpa-onnx-node $L/node_modules/; cp -r /home/claude/desk/tts/win/package $L/node_modules/sherpa-onnx-win-x64
cp -r node-web-audio-api $L/node_modules/; rm -f $L/node_modules/node-web-audio-api/*{darwin,linux,arm64}*.node
for m in $(node -e "const s=new Set(),w=n=>{let p;try{p=require('/home/claude/gdc/node_modules/'+n+'/package.json')}catch(e){return}for(const d in p.dependencies||{})if(!s.has(d)){s.add(d);w(d)}};w('node-web-audio-api');console.log([...s].join(' '))"); do mkdir -p $L/node_modules/$(dirname $m); cp -r $m $L/node_modules/$m; done
cp /home/claude/gdc/win/node.exe $L/node.exe
cd /home/claude/gdp; timeout 500 xvfb-run -a /home/claude/gd/Godot_v4.7-stable_linux.x86_64 --headless --path . --export-release Windows "$O/Crossroads 1944.exe" 2>&1 | grep -i "error\|warn" | head -20 || true
printf '@echo off\r\ncd /d "%%~dp0"\r\nset GODOT_LATENCY_UPSCALING_DISABLE=1\r\nstart "" "Crossroads 1944.exe"\r\n' > "$O/Start without DLSS.bat"
printf '@echo off\r\ncd /d "%%~dp0"\r\nset GODOT_LATENCY_UPSCALING_DISABLE=1\r\nstart "" "Crossroads 1944.exe" --rendering-driver d3d12 --windowed\r\n' > "$O/Start in safe mode.bat"
cp /home/claude/gdc/CREDITS.txt $O/
ls -la $O; du -sh $O $L/* | sort -h | tail -8
