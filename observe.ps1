param([long]$target,[string]$mode='auto')
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes,WindowsBase
Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
public class SkyFocus {
 [DllImport("user32.dll")] public static extern System.IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern System.IntPtr SetThreadDpiAwarenessContext(System.IntPtr value);
}
'@
$null=[SkyFocus]::SetThreadDpiAwarenessContext([intptr](-4))
if ([SkyFocus]::GetForegroundWindow().ToInt64() -ne $target) { throw 'Focus changed' }
$root=[Windows.Automation.AutomationElement]::FromHandle([intptr]$target)
$b=$root.Current.BoundingRectangle
$rows=New-Object Collections.ArrayList
$private=$false
$fields=0
if ($true) {
    $req=New-Object Windows.Automation.CacheRequest
    foreach($key in 'Name','ClassName','ControlType','BoundingRectangle','IsOffscreen','IsEnabled','IsPassword','HasKeyboardFocus','AutomationId') {
        $req.Add([Windows.Automation.AutomationElement]::($key+'Property'))
    }
    $req.Add([Windows.Automation.ValuePattern]::ValueProperty)
    $active=$req.Activate()
    try {
        $visible=New-Object Windows.Automation.PropertyCondition ([Windows.Automation.AutomationElement]::IsOffscreenProperty),$false
        $all=$root.FindAll([Windows.Automation.TreeScope]::Descendants,$visible)
    } finally { $active.Dispose() }
    foreach($item in $all) {
        try {
            $c=$item.Cached
            if($c.IsPassword){$private=$true;continue}
            $p=$c.BoundingRectangle
            if($p.IsEmpty -or $p.Width -lt 2 -or $p.Height -lt 2){continue}
            $kind=$c.ControlType.ProgrammaticName.Split('.')[-1]
            if($kind -eq 'Pane'){
                if($c.ClassName -match 'EDIT'){ $kind='Edit' }
                elseif($c.ClassName -match 'BUTTON'){ $kind='Button' }
                elseif($c.Name){$kind='Text'}
            }
            if ($kind -in 'Pane','Window','TitleBar','ToolBar','MenuBar','Thumb','ScrollBar','Group','Separator'){continue}
            $name=([string]$c.Name).Trim()
            if ($kind -in 'Edit','Document','ComboBox'){
                $val=[string]$item.GetCachedPropertyValue([Windows.Automation.ValuePattern]::ValueProperty)
                if($val -and $val -ne $name){$name+=' = '+$val}
            }
            if(!$name){$name=$c.AutomationId}
            if(!$name -and $kind -notin 'Edit','Document','ComboBox'){continue}
            if($kind -notin 'Text','Image','Custom','StatusBar'){$fields++}
            $name=([string]$name).Trim()
            if($name.Length -gt 200){$name=$name.Substring(0,200)}
            $null=$rows.Add(@{kind=$kind;name=$name;x=[int]($p.Left+$p.Width/2);y=[int]($p.Top+$p.Height/2);enabled=$c.IsEnabled;focus=$c.HasKeyboardFocus})
            if($rows.Count -ge 180){break}
        } catch {continue}
    }
}
if ($private){ throw 'Password field visible. Complete sign-in manually.' }
if ($mode -eq 'ocr' -or ($mode -eq 'auto' -and $fields -lt 2)) {
    if ($b.Width -gt 6000 -or $b.Height -gt 4000) {throw 'Reduce window size for text recognition.'}
    Add-Type -AssemblyName System.Drawing,System.Windows.Forms,System.Runtime.WindowsRuntime
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
function Wait-Result($op,[Type]$type) {
    $method=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1' } | Select-Object -First 1
    $method.MakeGenericMethod($type).Invoke($null,@($op)).GetAwaiter().GetResult()
}

    $img=New-Object Drawing.Bitmap ([int]$b.Width),([int]$b.Height)
    $g=[Drawing.Graphics]::FromImage($img)
    $g.CopyFromScreen([int]$b.Left,[int]$b.Top,0,0,$img.Size)
    $g.Dispose()
$stream=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
$out=[System.IO.WindowsRuntimeStreamExtensions]::AsStreamForWrite($stream)
$img.Save($out,[Drawing.Imaging.ImageFormat]::Png)
$out.Flush()
$stream.Seek(0)
$decoder=Wait-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap=Wait-Result ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$ocr=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$result=Wait-Result ($ocr.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

    $lines=@($result.Lines | ForEach-Object {$_})
    foreach($line in $lines) {
        $words=@($line.Words | ForEach-Object {$_})
        $a=$words[0].BoundingRect
        $z=$words[-1].BoundingRect
        $null=$rows.Add(@{kind='OCR';name=$line.Text;x=[int]($b.Left+($a.X+$z.X+$z.Width)/2);y=[int]($b.Top+$a.Y+$a.Height/2);enabled=$true;focus=$false})
        if($rows.Count -ge 220){break}
    }
}
if ([SkyFocus]::GetForegroundWindow().ToInt64() -ne $target) { throw 'Focus changed' }
ConvertTo-Json -InputObject @($rows) -Compress -Depth 4
