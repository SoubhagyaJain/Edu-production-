# Third-party notices

[MIT](LICENSE) covers original project code and documentation. It does not relicense third-party software, media, fonts, weights, voice data or material users supply. The source release contains three unmodified font files. It contains no downloaded wheels, external skill implementations, speech binaries, reference footage or derived frame sheets.

## Redistributed fonts

The Git blob IDs below match the corresponding files in Google Fonts. Preserve the accompanying license files when redistributing them.

| File | Upstream and terms | Git blob |
| --- | --- | --- |
| Lato-Black.ttf | [Łukasz Dziedzic / tyPoland](https://github.com/google/fonts/tree/main/ofl/lato), [SIL OFL 1.1](library/fonts/lato/OFL.txt), reserved name Lato | `53a31ac8f56e9e3f67d35844f2b41ef9ade0e156` |
| Lato-Bold.ttf | [Lato](https://github.com/google/fonts/tree/main/ofl/lato), [SIL OFL 1.1](library/fonts/lato/OFL.txt) | `1d23c7066e095b5bff2c373d4064dc4f33659783` |
| PermanentMarker-Regular.ttf | [Font Diner](https://github.com/google/fonts/tree/main/apache/permanentmarker), [Apache 2.0](library/fonts/marker/LICENSE.txt) | `3218fc5b3d395c3a3fc207fdf17a27bb32af3242` |

## Installed separately

The following inventory summarizes the primary license metadata of the 40 pinned packages in [requirements.lock](requirements.lock). The installed distributions' notices govern, including bundled native libraries with additional terms. Inspect those notices before distributing an environment, service or binary product.

| Terms | Packages |
| --- | --- |
| MIT | attrs, beautifulsoup4, charset-normalizer, dlinfo, iniconfig, jsonschema, jsonschema-specifications, [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), onnxruntime, pluggy, pytest, PyYAML, referencing, rpds-py, soupsieve, tabulate, urllib3 |
| BSD family | cloudpickle, colorama, idna, joblib, networkx, protobuf, psutil, pybind11, Pygments, scipy, skia-python |
| BSD-3-Clause, 0BSD, MIT, Zlib and CC0 components | numpy |
| Apache 2.0 | flatbuffers, requests |
| Apache 2.0 or BSD-2-Clause | packaging |
| MPL 2.0 | certifi |
| MIT-CMU | Pillow |
| PSF 2.0 | typing-extensions |
| GPL 3.0 or later | [phonemizer](https://pypi.org/project/phonemizer/) |
| MIT loader, separate library terms | [espeakng-loader](https://github.com/thewh1teagle/espeakng-loader) distributes [eSpeak NG](https://github.com/espeak-ng/espeak-ng), which includes GPL-3.0 code and component notices |
| GNU AGPL 3.0 or commercial | [PyMuPDF](https://pypi.org/project/PyMuPDF/2.2/). Its 2.2 wheel requires pymupdf-layout and pymupdf4llm 2.2. Both are empty compatibility packages in this lock. Their metadata states no separate license. |

[FFmpeg and ffprobe](https://ffmpeg.org/legal.html) come from the user's system. This renderer requires the libx264 encoder. FFmpeg licensing depends on the build and linked codecs. Check `ffmpeg -L` and `ffmpeg -buildconf` for your distribution. A source checkout under MIT does not establish licensing clearance for a combined product. Review the PDF and speech stack in particular.

## Optional downloads and inputs

[bootstrap.py](bootstrap.py) lists exact URLs and SHA-256 digests. Use `--no-weights` to skip all four model and vocabulary files.

- Narration uses the [Kokoro ONNX release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). The [Kokoro-82M model card](https://huggingface.co/hexgrad/Kokoro-82M) identifies the weights as Apache 2.0. The stock guide combines am_michael and am_puck. The runtime's MIT license alone gives no assurance about a particular voice or its permitted use.
- English alignment uses [Xenova's ONNX conversion](https://huggingface.co/Xenova/wav2vec2-base-960h) of [wav2vec2-base-960h](https://huggingface.co/facebook/wav2vec2-base-960h). The original model card lists Apache 2.0. The conversion and voice bank are not redistributed here. Check artifact-specific terms before repackaging them.
- The four v1 profiles are measurements and original editorial notes about private reference clips. Source names are replaced with aliases. Media rights remain with the respective owners. Add only original or properly licensed artwork and examples. Do not commit reference clips, extracts, scripts from other creators or personal skill folders.
