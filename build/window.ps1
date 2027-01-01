# Starts the finished game on this Windows machine, drawing with a software Vulkan driver, and checks that it stays up.
gh release download -R pal1000/mesa-dist-win -p '*release-msvc.7z' -O mesa.7z
7z x mesa.7z -oC:\mesa -y | Out-Null
$icd = (Get-ChildItem -Recurse C:\mesa -Filter 'lvp_icd*x86_64*.json' | Select-Object -First 1).FullName
$k = 'HKLM:\SOFTWARE\Khronos\Vulkan\Drivers'; New-Item -Force -Path $k | Out-Null
New-ItemProperty -Force -Path $k -Name $icd -Value 0 -PropertyType DWord | Out-Null
if (-not (Test-Path C:\Windows\System32\vulkan-1.dll)) { choco install vulkan-sdk -y --no-progress | Select-Object -Last 3 }
$env:GODOT_LATENCY_UPSCALING_VERBOSE = '1'
$g = (Resolve-Path 'gdo\Crossroads 1944.exe').Path
$p = Start-Process $g -ArgumentList '--windowed' -WorkingDirectory (Split-Path $g) -PassThru -RedirectStandardOutput o.txt -RedirectStandardError e.txt
$ended = $p.WaitForExit(170000)
$t = (Get-Content o.txt, e.txt -Raw) -join "`n"
($t -split "`n") | Select-Object -First 40
if ($ended) { Write-Output ('::error title=window::The game stopped by itself, code 0x{0:X8}' -f $p.ExitCode); exit 1 }
# a small picture of the screen, written into this log
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $m = New-Object System.Drawing.Bitmap $b.Width, $b.Height
[System.Drawing.Graphics]::FromImage($m).CopyFromScreen(0, 0, 0, 0, $m.Size)
$s = New-Object System.Drawing.Bitmap $m, 800, ([int](800 * $b.Height / $b.Width)); $f = New-Object IO.MemoryStream; $s.Save($f, [System.Drawing.Imaging.ImageFormat]::Jpeg)
'PICTURE ' + [Convert]::ToBase64String($f.ToArray())
Stop-Process -Id $p.Id -Force; Start-Sleep 2; Get-Process node -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\gdo\*' } | Stop-Process -Force
# choosing another battle has to load it in the same window, without the game closing
$q = Start-Process $g -ArgumentList '--windowed', '--', 'swaptest' -WorkingDirectory (Split-Path $g) -PassThru -RedirectStandardOutput o2.txt -RedirectStandardError e2.txt
$ok = $false; for ($i = 0; $i -lt 90 -and -not $q.HasExited; $i++) { Start-Sleep 10; if ((Get-Content e2.txt -Raw) -match 'SWITCHED ready') { $ok = $true; break } }
if ($ok) { Start-Sleep 15 }
(Get-Content o2.txt, e2.txt) | Where-Object { $_ -match 'SWITCH|SCRIPT|ERROR' } | Select-Object -Last 20
if (-not $ok -or $q.HasExited) { Write-Output "::error title=switch::Changing battle failed (loaded: $ok, game closed: $($q.HasExited))"; exit 1 }
'Changing battle works'; Stop-Process -Id $q.Id -Force
Get-Process node -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\gdo\*' } | Stop-Process -Force
Remove-Item -Recurse -Force gdo\nvidia -ErrorAction SilentlyContinue
if ($t -notmatch 'created through the layer' -or $t -notmatch 'Vulkan .* Using Device') { Write-Output '::error title=window::Vulkan did not start through the add-on'; exit 1 }
'All good'; exit 0
