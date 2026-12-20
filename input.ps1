param([string]$mode)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
if ($mode -eq 'voice' -or $mode -eq 'check') {
    Add-Type -AssemblyName System.Speech
    $rec=New-Object System.Speech.Recognition.SpeechRecognitionEngine
    try {
        $rec.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
        if ($mode -eq 'check') { 'Speech ready'; return }
        $rec.SetInputToDefaultAudioDevice()
        $res=$rec.Recognize([TimeSpan]::FromSeconds(7))
        if ($res) { $res.Text }
    } finally { $rec.Dispose() }
    return
}
Add-Type -AssemblyName System.Drawing,System.Windows.Forms,System.Runtime.WindowsRuntime
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
function Wait-Result($op,[Type]$type) {
    $method=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1' } | Select-Object -First 1
    $method.MakeGenericMethod($type).Invoke($null,@($op)).GetAwaiter().GetResult()
}
if ($mode -eq 'test') {
    $img=New-Object Drawing.Bitmap 500,100
    $g=[Drawing.Graphics]::FromImage($img)
    $g.Clear([Drawing.Color]::White)
    $g.DrawString('SKYSAVER 123',(New-Object Drawing.Font 'Arial',28),[Drawing.Brushes]::Black,10,10)
} else {
    $b=[Windows.Forms.Screen]::FromPoint([Windows.Forms.Cursor]::Position).Bounds
    $img=New-Object Drawing.Bitmap $b.Width,$b.Height
    $g=[Drawing.Graphics]::FromImage($img)
    $g.CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size)
}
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
$result.Lines | ForEach-Object Text
