# Ultron local dashboard

The Ultron page provides a small, local dashboard for opening a browser, terminal, or file manager and checking system status. Voice input supports Marathi and English (India) in compatible browsers. It does not run arbitrary commands or install an AI model.

Voice recognition starts only after clicking the microphone button. Check the transcribed command and press **Send** to confirm it. Recognition support and audio processing depend on the browser; it may use the browser provider's online speech service.

## Windows setup

Install Git, Python 3, and Node.js LTS, then clone this repository. From the repository root, run PowerShell:

```powershell
.\app\scripts\install-ultron.ps1
.\app\scripts\start-app.ps1
```

If PowerShell blocks local scripts, use a one-time process-scoped policy for the command:

```powershell
powershell -ExecutionPolicy Bypass -File .\app\scripts\install-ultron.ps1
powershell -ExecutionPolicy Bypass -File .\app\scripts\start-app.ps1
```

Open [http://localhost:4321/ultron](http://localhost:4321/ultron). Stop the servers with Ctrl+C in the PowerShell window running `start-app.ps1`.
