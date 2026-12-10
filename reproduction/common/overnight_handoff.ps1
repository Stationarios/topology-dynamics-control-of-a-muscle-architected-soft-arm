$ErrorActionPreference='Stop'
Set-Location 'D:\octopus_sim\topology-dynamics-control-of-a-muscle-architected-soft-arm'
$root=(Get-Location).Path
$log=Join-Path $root 'reproduction/logs/scheduling/overnight-handoff.log'
function Log($message) { Add-Content -LiteralPath $log -Value (([DateTime]::UtcNow.ToString('o'))+' '+$message) }
New-Item -ItemType Directory -Force -Path 'reproduction/logs/scheduling' | Out-Null
$times=@('2026-12-08T20:00:00Z','2026-12-08T20:30:00Z','2026-12-08T21:00:00Z')
$env:NUMBA_CACHE_DIR='D:\octopus_sim\.cache\numba-a'
$env:MPLCONFIGDIR='D:\octopus_sim\.cache\matplotlib'
$env:PYTHONUNBUFFERED='1'
$env:OMP_NUM_THREADS='1';$env:OPENBLAS_NUM_THREADS='1';$env:MKL_NUM_THREADS='1';$env:NUMBA_NUM_THREADS='1'
Log 'Handoff armed: user local checks 04:00, 04:30, 05:00; system UTC-7 times 13:00, 13:30, 14:00.'
foreach($stamp in $times) {
 $target=[DateTimeOffset]::Parse($stamp).UtcDateTime
 while([DateTime]::UtcNow -lt $target) { Start-Sleep -Seconds 20 }
 $processes=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'")
 $active=@();$failed=@()
 foreach($case in @('figure4f','figure4g')) {
  $meta=Get-Content -LiteralPath ('reproduction/runs/'+$case+'/baseline-01/metadata.json') -Raw | ConvertFrom-Json
  $live=@($processes | Where-Object { $_.CommandLine -like ('*reproduction/cases/'+$case+'/compute.py*') })
  Log ($case+' status='+$meta.status+' process_count='+$live.Count)
  if($meta.status -in @('invalid','failed') -or ($meta.status -ne 'completed' -and $live.Count -eq 0)) { $failed+=$case }
  if($live.Count -gt 0 -and $meta.status -ne 'completed') { $active+=$case }
 }
 if($active.Count -gt 0 -and $failed.Count -eq 0) { Log 'Prior jobs still active; waiting for next check.'; continue }
 foreach($case in @('figure2e','sifigure10b','sifigure11a')) {
  $output='reproduction/runs/'+$case+'/overnight-02'
  if(Test-Path -LiteralPath $output) { Log ($case+' skipped: output exists'); continue }
  $live=@($processes | Where-Object { $_.CommandLine -like ('*reproduction/cases/'+$case+'/compute.py*') })
  if($live.Count -gt 0) { Log ($case+' skipped: already running'); continue }
  New-Item -ItemType Directory -Force -Path ('reproduction/logs/'+$case) | Out-Null
  $p=Start-Process -FilePath (Join-Path $root '.venv/Scripts/python.exe') -ArgumentList @('-u',('reproduction/cases/'+$case+'/compute.py'),'--output',$output) -WorkingDirectory $root -RedirectStandardOutput ('reproduction/logs/'+$case+'/'+$case+'-overnight-02.stdout.log') -RedirectStandardError ('reproduction/logs/'+$case+'/'+$case+'-overnight-02.stderr.log') -WindowStyle Hidden -PassThru
  Log ($case+' launched PID='+$p.Id)
  Start-Sleep -Seconds 5
  if($p.HasExited) { Log ($case+' exited during startup; inspect stderr') }
 }
 Log 'Handoff complete; diagnostics deferred.'
 exit 0
}
Log 'Final check: prior jobs still active. No additional jobs launched to avoid five concurrent simulations.'

