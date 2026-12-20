# Security and privacy

This early alpha sends real input to Windows applications. Use a standard user account and a disposable task first. Keep **Review every action** selected. Only enable reduced prompting for trusted content and reversible tasks.

## Limits

- Window text, documents and OCR results are untrusted input. A page can mislead the model. Detection of sensitive labels, password fields and changed focus is incomplete. A selected app can open files, communicate externally or trigger destructive actions.
- Keep credentials, private messages, payments, admin consoles and production systems out of scope. Avoid elevated windows. Screen OCR may include overlapping windows. Manual screen reading captures the entire monitor under the pointer after three seconds.
- Escape requests cancellation. In-flight inference or a Windows operation may need to finish. Dismiss any open approval dialog with No. Stopping cannot undo prior input.
- The runtime and model are local files you select or discover. Use trusted sources, including for the executable and adjacent DLLs. A runtime runs with your user privileges. Localhost is not isolation from other users or software on your device.
- SkySaver uses a random loopback port and per-run key. The key is passed on the child command line. Local processes may see it. The app keeps chat in memory. Model paths and runtime logs are under %LOCALAPPDATA%\SkySaver. Logs can contain sensitive information. Never publish them unredacted.
- Clipboard content can be accessible to other applications and clipboard sync. Copy for Skydive copies only after confirmation. SkySaver has no cloud inference fallback.

## Reporting

For a security issue, contact the maintainer privately through the contact details on the [maintainer profile](https://github.com/Decinapse), or use GitHub private vulnerability reporting if available. If neither is available, open a minimal issue asking for private contact. Do not post sensitive details. Include the version and a synthetic reproduction privately.
