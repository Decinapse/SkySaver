# SkySaver

**Windows desktop automation with a local language model** · v0.1.0 Early Alpha · MIT

Give SkySaver a short task, select the windows it may use and review the next action. A local GGUF model chooses what to do from the controls Windows exposes. SkySaver checks the window again before acting and reads the result.

[Download the Windows alpha](https://github.com/Decinapse/SkySaver/releases/tag/v0.1.0-alpha) · [Watch the MP4 demo](https://github.com/Decinapse/SkySaver/releases/download/v0.1.0-alpha/SkySaver-demo.mp4) · [Security and privacy](SECURITY.md)

![SkySaver and the practice form after a verified local task](docs/result.png)

The demo records a real local inference run against a disposable form. The test harness approves only entering “Juniper” and clicking Preview. The model reads the resulting label. The test independently checks the field, label and action count.

## Install

You need **64-bit Windows, Python 3.11+ with Tk, Windows PowerShell 5.1, a GGUF chat model and a compatible llama.cpp server**. The release is a source package with a per-user installer. No pip dependencies, administrator rights, API key or OpenAI account are required. Model weights and inference software are separate downloads with their own licenses.

1. Install 64-bit [Python for Windows](https://www.python.org/downloads/windows/) with Tk and the Python launcher. Use a trusted local GGUF chat model and a recent [llama.cpp build](https://github.com/ggml-org/llama.cpp/releases) with its supporting DLLs. An existing LM Studio installation with a compatible llama.cpp backend can supply both.
2. Download **SkySaver-v0.1.0-alpha-windows.zip** from Releases. Compare its SHA-256 with the release checksum using `Get-FileHash`. Review the code before running. Extract the ZIP to a writable folder.
3. Run `install.cmd` to install into `%LOCALAPPDATA%\Programs\SkySaver` with a desktop shortcut. For a portable run, use `python SkySaver.py` in the extracted folder. Run `python install.py --check` to check the Python and Windows dependencies.
4. Open **Model settings**. Confirm the suggested files or browse to a chat model and a trusted `llama-server.exe`. Choose a model that fits your RAM and VRAM with an 8,192-token context. Pick an instruction-tuned model that supports structured JSON output.
5. Try **Ask locally** with a short question. First launch loads the model. The app unloads it after three idle minutes. You can also choose **Unload model**.

The app searches common LM Studio, Magnitude, Hugging Face, Hermes and user Models folders. Runtime discovery checks common LM Studio CUDA 12, Vulkan and CPU backends. For other builds, browse manually. Detection is a suggestion. Validate the files before use.

## Try a desktop task

From the extracted directory, run `python practice_test.py` for the limited background test shown above. To try the form interactively, run `powershell.exe -NoProfile -File .\sandbox.ps1`, then enter this request in SkySaver.

> Enter Juniper in Project name and click Preview. Report the resulting preview message.

Choose **Control desktop**, select **SkySaver practice** and keep **Review every action** checked. Select **Background mode** for this form. Click **Run locally**. Verify the displayed result yourself.

![Starting a local task](docs/desktop.png)

| Mode | What it does | Limits |
| --- | --- | --- |
| Foreground | Reads Windows accessibility controls and OCR text. Clicks, types, scrolls, uses navigation keys and switches among selected windows. | Keep windows visible. Avoid touching the mouse and keyboard. Focus changes can stop the task. |
| Background | Addresses standard Windows edit fields and buttons directly in one window. | Modern web apps, games and custom controls generally need another approach. |
| Local assistant | Answers questions, reads text files, dictates a phrase, checks PC status and plans launches for supported apps. | Dictation and OCR depend on installed Windows languages. Manual screen reading includes the monitor under the pointer. |

**Press Esc or Stop to request cancellation.** The default budget is 16 steps. Stop cannot undo input. Keep credentials, payments and destructive tasks out of scope. A model can misunderstand a screen or report success incorrectly. See [SECURITY.md](SECURITY.md) before allowing unattended steps.

SkySaver does not run Skydive or use a cloud AI fallback. **Copy for Skydive** places the request on your clipboard after confirmation. The reminder is a manual timer. Stop any separate listening session yourself. SkySaver is independent of OpenAI.

## Troubleshooting

- **No model or server** — Check Model settings. Use the first shard of a split GGUF. The server must support the flags in `engine.py`, a chat template and JSON schema responses. See `%LOCALAPPDATA%\SkySaver\engine.log` for startup errors.
- **Scripts blocked** — Windows may block downloaded PowerShell files. Review their contents and check your local policy. Only unblock verified files where your policy permits. Do not disable system protections.
- **Focus lost** — Return to the selected window within eight seconds when prompted. If the task stops, inspect the result and request only the remaining steps.
- **Uninstall** — Close the app. Remove its shortcut and installation directory. Remove `%LOCALAPPDATA%\SkySaver` separately to delete local settings and logs. Existing models are untouched.

## Development

Run `python -m unittest -v test_skysaver` on Windows for the model-free checks. Run `python practice_test.py` with a configured runtime for the live test. The GUI lives in `SkySaver.py`, local inference in `engine.py` and desktop actions in `desktop.py`. The PowerShell helpers provide Windows accessibility, OCR, speech and the practice form.

The live test configuration used Python 3.15, a Qwen 3.5 9B GGUF and a CUDA 12 backend on Windows. Other model, driver and hardware combinations need testing. Reports with Windows version, backend, model family and a synthetic example are welcome. Leave personal data out of issues.

[MIT license](LICENSE)
