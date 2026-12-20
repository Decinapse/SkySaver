Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$f=New-Object Windows.Forms.Form
$f.Text='SkySaver practice'
$f.Size=New-Object Drawing.Size(520,320)
$f.StartPosition='CenterScreen'
$f.Font=New-Object Drawing.Font('Segoe UI',14)
function Field($k,$t,$y) {
    $w=New-Object ("Windows.Forms."+$k)
    $w.Location=New-Object Drawing.Point(25,$y)
    $w.Size=New-Object Drawing.Size(440,42)
    $w.Text=$t
    $f.Controls.Add($w)
    return $w
}
$l=Field Label 'Project name' 12
$box=Field TextBox '' 55
$box.AccessibleName='Project name'
$btn=Field Button 'Preview' 112
$out=Field Label 'Waiting for a preview' 178
$btn.Add_Click({$out.Text='Preview ready for '+$box.Text})
$f.Add_Shown({$f.Activate()})
[Windows.Forms.Application]::Run($f)
