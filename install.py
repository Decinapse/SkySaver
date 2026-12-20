"""Per-user installation. No downloads, package managers or administrator rights."""
import os
from pathlib import Path
import subprocess
import shutil
import sys

FILES = ('SkySaver.py','engine.py','desktop.py','input.ps1','observe.ps1',
         'sandbox.ps1','practice_test.py','README.md','LICENSE','SECURITY.md')
SOURCE = Path(__file__).resolve().parent

def install(check_only=False):
    if sys.platform != 'win32' or sys.maxsize <= 2**32 or sys.version_info < (3,11):
        raise SystemExit('Requires 64-bit Windows Python 3.11+.')
    import tkinter
    tkinter.Tcl()
    python = Path(sys.executable).with_name('pythonw.exe')
    ps = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    for file in [python,ps]+[SOURCE/name for name in FILES]:
        if not file.is_file():raise SystemExit(f'Missing file: {file}')
    subprocess.run([str(ps),'-NoProfile','-NonInteractive','-Command',
                    "$ErrorActionPreference='Stop'; Add-Type -AssemblyName UIAutomationClient,System.Windows.Forms; Get-ExecutionPolicy"],check=True)
    if check_only:return
    target = Path(os.environ['LOCALAPPDATA'])/'Programs/SkySaver'
    if target.exists() and not (target/'.skysaver-install').exists():
        raise SystemExit('Existing unmanaged destination. Use the portable launcher instead.')
    target.mkdir(parents=True,exist_ok=True)
    (target/'.skysaver-install').touch()
    for name in FILES:
        if (SOURCE/name).resolve()!=(target/name).resolve():
            shutil.copy2(SOURCE/name,target/name)
    env = dict(os.environ, SKY_TARGET=str(target), SKY_PY=str(python))
    script = """
    $ErrorActionPreference='Stop'
    $path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'SkySaver.lnk'
    $ws=New-Object -ComObject WScript.Shell
    $sc=$ws.CreateShortcut($path)
    $argsText='"'+$env:SKY_TARGET+'\\SkySaver.py"'
    if ((Test-Path $path) -and $sc.Arguments -ne $argsText) {
        $path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'SkySaver Alpha.lnk'
        $sc=$ws.CreateShortcut($path)
        if ((Test-Path $path) -and $sc.Arguments -ne $argsText) {throw 'Shortcut name occupied'}
    }
    $sc.TargetPath=$env:SKY_PY
    $sc.Arguments=$argsText
    $sc.WorkingDirectory=$env:SKY_TARGET
    $sc.Description='SkySaver local desktop assistant'
    $sc.Save()
    Write-Output $path
    """
    subprocess.run([str(ps),'-NoProfile','-NonInteractive','-Command',script],env=env,check=True)

if __name__=='__main__':
    install('--check' in sys.argv)
