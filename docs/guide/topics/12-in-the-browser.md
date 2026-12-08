# 12. Emkay in the browser

*Track: How AI works · level 4 · grade 10 · say "let's learn about emkay in the browser"*

> Emkay is OpenVoiceOS in a browser: Python in WebAssembly, and the models on your own device. Let's look at what that takes.

Emkay in the browser: Pyodide, WebAssembly, models on the device.

**Levels:** *basic* from grade 10, *more* from grade 10

## The questions

The child answers yes or no; then the teacher explains – the *why* is the lesson. The first questions (●) come at the first level, all of them at the next.

| | Question | Answer | What the teacher says then |
|---|---|---|---|
| ● | Does OpenVoiceOS in a browser need a server to think? | **No** | No. In Emkay, understanding, skills and voices run in the browser. Only answers that need the internet – weather, Wikipedia – go out. |
| ● | Can speech models run in the browser with ONNX Runtime? | **Yes** | Yes. Whisper and the voices run in the browser with ONNX Runtime Web – on the processor, or on the graphics card with WebGPU. |
| ● | Can Python run in a web browser, compiled to WebAssembly? | **Yes** | Yes. Pyodide is Python compiled to WebAssembly. Emkay runs OpenVoiceOS that way, without a server. |
| ● | Do 8-bit weights make a model smaller, and a little less exact? | **Yes** | Yes. That's quantisation: about a quarter of the size, a little less exact – often a good trade on a phone. |
|  | Is a model downloaded once and kept by the browser? | **Yes** | Yes. Emkay keeps them in the browser's cache, so the next start is faster and works without the internet. |
|  | Is WebAssembly always as fast as native code? | **No** | No. It is fast, but often slower than the same code built for the machine – that's why Emkay makes some things lighter on weak devices. |
|  | Can WebGPU let the browser use the graphics card? | **Yes** | Yes. Where there is WebGPU, a model can run many times faster than on the processor alone. |
