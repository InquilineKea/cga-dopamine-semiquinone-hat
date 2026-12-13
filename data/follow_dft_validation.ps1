$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$orca = '<orca_dir>\orca.exe'
$env:Path = 'C:\Program Files\Microsoft MPI\Bin;' + (Split-Path $orca) + ';' + $env:Path
$env:OMP_NUM_THREADS = '1'

function Test-Output([string]$Name, [string]$Pattern) {
    (Test-Path "$Name.out") -and (Select-String "$Name.out" -Pattern $Pattern -Quiet)
}

function Test-NormalExit([string]$Name) {
    Test-Output $Name 'ORCA TERMINATED NORMALLY'
}

function Test-Optimized([string]$Name) {
    (Test-NormalExit $Name) -and (Test-Output $Name 'THE OPTIMIZATION HAS CONVERGED') -and (Test-Path "$Name.xyz")
}

function Start-Orca([string]$Name) {
    if (Test-Path "$Name.out") { throw "$Name.out exists and must be reviewed before reuse." }
    Write-Host "$(Get-Date -Format s) Starting $Name"
    Start-Process -FilePath $orca -ArgumentList "$Name.inp" -WorkingDirectory $PSScriptRoot `
        -RedirectStandardOutput "$Name.out" -RedirectStandardError "$Name.err" -WindowStyle Hidden -PassThru
}

function Get-Modes([string]$Name) {
    $section = [regex]::Match((Get-Content "$Name.hess" -Raw), '(?ms)^\$vibrational_frequencies\s*\r?\n.*?^\$')
    $all = [regex]::Matches($section.Value, '(?m)^\s*\d+\s+(-?\d+\.\d+)\s*$')
    if ($all.Count -ne 192) { throw "Expected 192 frequencies in $Name.hess." }
    $all | ForEach-Object { [double]::Parse($_.Groups[1].Value, [Globalization.CultureInfo]::InvariantCulture) }
}

function Get-TransferModes([string]$Name, [string]$Geometry) {
    $summary = python .\inspect_path.py $Geometry --hess "$Name.hess"
    if ($LASTEXITCODE -ne 0) { throw "Could not inspect modes at $Geometry." }
    $summary | Write-Host
    $pattern = '\(\s*([\d.Ee+\-]+),\s*([\d.Ee+\-]+),\s*([\d.Ee+\-]+)\)'
    foreach ($line in $summary | Where-Object { $_ -like 'Mode *displaced*' }) {
        $points = [regex]::Matches($line, $pattern)
        if ($points.Count -ne 2) { continue }
        $donor = [double]$points[0].Groups[1].Value - [double]$points[1].Groups[1].Value
        $acceptor = [double]$points[0].Groups[2].Value - [double]$points[1].Groups[2].Value
        if (($donor * $acceptor -lt 0) -and ([math]::Min([math]::Abs($donor), [math]::Abs($acceptor)) -gt 0.04)) {
            $line
        }
    }
}

$original = '08_dft_opt_ts'
$checkpoint = 'dft_hessian_restart\ts_checkpoint_freq'
$restart = 'dft_saddle_restart'
$restartJob = $null
$saddle = $null
while (!$saddle) {
    if (Test-Optimized $original) {
        $saddle = $original
        break
    }
    if ($restartJob -and $restartJob.HasExited) {
        if (Test-Optimized $restart) {
            $saddle = $restart
            break
        }
        throw 'The DFT-Hessian saddle restart stopped before convergence.'
    }
    if (!$restartJob -and (Test-NormalExit $checkpoint)) {
        $transfer = @(Get-TransferModes $checkpoint 'dft_hessian_restart\checkpoint.xyz')
        if (!$transfer.Count) { throw 'The DFT checkpoint Hessian lacks an active H-transfer mode.' }
        @"
! UKS r2SCAN-3c CPCM(Water) TightSCF OptTS MOREAD
%pal nprocs 6 end
%maxcore 1200
%moinp "dft_hessian_restart/ts_checkpoint_freq.gbw"
%geom
  InHess read
  InHessName "dft_hessian_restart/ts_checkpoint_freq.hess"
  TS_Active_Atoms { 21 38 51 } end
  TS_Mode { B 38 51 } end
  MaxIter 60
end
* xyzfile 0 2 dft_hessian_restart/checkpoint.xyz
"@ | Set-Content "$restart.inp" -Encoding ascii
        $restartJob = Start-Orca $restart
    }
    if (!$restartJob -and !(Get-Process -Id 73088,46772 -ErrorAction SilentlyContinue)) {
        throw 'Both saddle attempts ended without a converged geometry or a usable checkpoint Hessian.'
    }
    Start-Sleep -Seconds 30
}

Write-Host "$(Get-Date -Format s) Saddle candidate selected from $saddle"
$saddleFreq = 'dft_saddle_final_freq'
@"
! UKS r2SCAN-3c CPCM(Water) TightSCF Freq MOREAD
%pal nprocs 6 end
%maxcore 1600
%moinp "$saddle.gbw"
* xyzfile 0 2 $saddle.xyz
"@ | Set-Content "$saddleFreq.inp" -Encoding ascii
$frequency = Start-Orca $saddleFreq
$frequency.WaitForExit()
if (!(Test-NormalExit $saddleFreq)) { throw 'The final saddle Hessian failed.' }
$imaginary = @(Get-Modes $saddleFreq | Where-Object { $_ -lt -5 })
$transfer = @(Get-TransferModes $saddleFreq "$saddle.xyz")
if ($imaginary.Count -ne 1 -or $transfer.Count -ne 1) { throw 'The candidate is not a verified first-order hydrogen-transfer saddle.' }
Write-Host "$(Get-Date -Format s) Verified the saddle frequency $imaginary cm^-1"

foreach ($direction in 'forward','backward') {
    $name = "dft_irc_$direction"
    @"
! UKS r2SCAN-3c CPCM(Water) TightSCF IRC MOREAD
%pal nprocs 6 end
%maxcore 1100
%moinp "$saddleFreq.gbw"
%irc
  Direction $direction
  InitHess read
  Hess_Filename "$saddleFreq.hess"
  MaxIter 60
  TolRMSG 0.0002
  TolMaxG 0.0008
  Monitor_Internals
    {B 21 38}
    {B 38 51}
    {B 21 51}
  end
end
* xyzfile 0 2 $saddle.xyz
"@ | Set-Content "$name.inp" -Encoding ascii
}
$branches = @{
    forward = Start-Orca 'dft_irc_forward'
    backward = Start-Orca 'dft_irc_backward'
}
$endJobs = @()
foreach ($direction in $branches.Keys) {
    $branches[$direction].WaitForExit()
    $name = "dft_irc_$direction"
    $suffix = $direction.Substring(0,1).ToUpperInvariant()
    $last = "${name}_IRC_$suffix.xyz"
    if (!(Test-NormalExit $name) -or !(Test-Path $last)) { throw "The $direction IRC failed. Review its output." }
    if (!(Test-Output $name 'THE IRC HAS CONVERGED')) {
        Write-Host "$direction IRC stopped without meeting its gradient threshold. Inspect its last geometry and trajectory."
    }
    $end = "${name}_end_opt"
    @"
! UKS r2SCAN-3c CPCM(Water) TightSCF Opt MOREAD
%pal nprocs 6 end
%maxcore 1200
%moinp "$name.gbw"
* xyzfile 0 2 $last
"@ | Set-Content "$end.inp" -Encoding ascii
    $endJobs += Start-Orca $end
}
foreach ($job in $endJobs) { $job.WaitForExit() }
Write-Host "$(Get-Date -Format s) IRC endpoint jobs finished. Verify convergence, geometry matches, energies, and spin."
