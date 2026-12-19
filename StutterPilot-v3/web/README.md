# Speech explorer

This folder holds the authored browser code, the synthetic script and the real outputs of a WebAssembly run on that script. Use the deployed app for the assembled assets. The following steps rebuild a local version from the project root after the research run. Use FFmpeg with the flite filter, npm and the Python environment described above.

```sh
python -m pip install onnx==1.17.0
python export_web.py web
python export_asr.py "${PAIR_CACHE:-${STUTTER_WORK:-local_data}/pair}/base" web
python web/sample.py
npm install --ignore-scripts --prefix web/vendor onnxruntime-web@1.21.0 @fontsource/plus-jakarta-sans
cp web/vendor/node_modules/onnxruntime-web/dist/{ort.wasm.min.mjs,ort-wasm-simd-threaded.mjs,ort-wasm-simd-threaded.wasm} web/
cp web/vendor/node_modules/onnxruntime-web/LICENSE web/ONNX-LICENSE.txt
cp web/vendor/node_modules/@fontsource/plus-jakarta-sans/LICENSE web/FONT-LICENSE.txt
cp web/vendor/node_modules/@fontsource/plus-jakarta-sans/files/plus-jakarta-sans-latin-500-normal.woff2 web/type.woff2
cp results/{StutterPilot_results.json,SHA256SUMS} docs/{Figure_1_Agreement.png,Figure_2_Whisper.png,StutterPilot_Report.pdf} web/
git archive --format zip -o web/StutterPilot_Research.zip HEAD:StutterPilot-v3
python -m http.server --bind 127.0.0.1 --directory web 8050
```

The git archive step assumes the AHRJ checkout. If using the release ZIP instead, copy it to web/StutterPilot_Research.zip. Open http://127.0.0.1:8050 in a modern desktop browser. If local speech synthesis differs, select the supplied sample for a fresh run to see its actual scores. The browser uses greedy English Whisper Base drafts, fixed three-second windows and V3 cutoffs. The research audit uses Transformers on original recordings. The interface highlights missing reference words using longest common subsequence matching. It cannot prove deletion without human review. The stricter research statistic uses all optimal edit alignments.

Analysis runs in a worker. Model weights come from Hugging Face on first run or can be provided as local files. SHA-256 is verified before use. Export files can contain private text. Do not publish them. Keep enough memory free for model copies. The demo includes no patient audio, raw podcast files or rater forms.
