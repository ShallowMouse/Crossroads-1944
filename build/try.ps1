# starts the game several ways and says how each one went
$out = 'C:\out'; New-Item -Force -ItemType Directory $out | Out-Null
$icd = (Get-ChildItem -Recurse C:\mesa -Filter 'lvp_icd*x86_64*.json' | Select-Object -First 1).FullName
"driver file: $icd"; $k = 'HKLM:\SOFTWARE\Khronos\Vulkan\Drivers'; New-Item -Force -Path $k | Out-Null; New-ItemProperty -Force -Path $k -Name $icd -Value 0 -PropertyType DWord | Out-Null; Get-Content $icd
$logs = "$env:APPDATA\Godot\app_userdata\Crossroads 1944\logs"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
function Try-It($name, $exe, $argl, $vars, $secs) {
  "`n===== $name"; $t = Get-Date
  foreach ($k in $vars.Keys) { Set-Item "env:$k" $vars[$k] }
  $p = Start-Process $exe -ArgumentList $argl -WorkingDirectory (Split-Path $exe) -PassThru -RedirectStandardOutput "$out\$name.out" -RedirectStandardError "$out\$name.err"
  $done = $p.WaitForExit($secs * 1000)
  foreach ($k in $vars.Keys) { Remove-Item "env:$k" }
  if ($done) { "ENDED after {0:n1} s, code 0x{1:X8}" -f ((Get-Date) - $t).TotalSeconds, $p.ExitCode } else {
    "STILL RUNNING after $secs s (good)"
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $m = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    [System.Drawing.Graphics]::FromImage($m).CopyFromScreen(0, 0, 0, 0, $m.Size); $m.Save("$out\$name.png"); Stop-Process -Id $p.Id -Force; Get-Process node -ErrorAction SilentlyContinue | Where-Object { $_.Path -like 'C:\g\*' } | Stop-Process -Force }
  Get-Content "$out\$name.out", "$out\$name.err" -ErrorAction SilentlyContinue | Select-String 'Vulkan|ERROR|Using Device|Latency' | Select-Object -First 20
  $l = Get-ChildItem $logs -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1; if ($l) { "-- log"; Get-Content $l.FullName | Select-String 'Vulkan|ERROR|Device|Latency' | Select-Object -First 14 }
  Start-Sleep 3
  Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Id = 1000; StartTime = $t } -ErrorAction SilentlyContinue | Select-Object -First 1 | ForEach-Object { "-- Windows says"; $_.Message }
}
$g = 'C:\g\Crossroads 1944.exe'; $v = @{ GODOT_LATENCY_UPSCALING_VERBOSE = '1' }
Try-It 'vk-addon' $g '--windowed --verbose' $v 100
Try-It 'vk-no-addon' $g '--windowed --verbose' @{ GODOT_LATENCY_UPSCALING_DISABLE = '1' } 60
$dll = 'C:\g\godot_latency_upscaling.windows.template_release.x86_64.dll'
$new = Get-ChildItem -Recurse addon -Filter '*template_release*.dll' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($new) { Copy-Item $dll "$dll.mine"; Copy-Item -Force $new.FullName $dll; Try-It 'vk-addon-msvc' $g '--windowed --verbose' $v 150; Copy-Item -Force "$dll.mine" $dll } else { 'no rebuilt add-on' }
New-Item -Force -ItemType Directory C:\e | Out-Null; Set-Content C:\e\project.godot "config_version=5`n[application]`nconfig/name=`"e`"`nrun/main_scene=`"res://m.tscn`""; Set-Content C:\e\m.tscn "[gd_scene format=3]`n[node name=`"M`" type=`"Node3D`"]"
Try-It 'stock-godot' (Get-ChildItem C:\gd -Filter '*win64.exe').FullName '--windowed --verbose --rendering-driver vulkan --path C:\e' @{} 20
