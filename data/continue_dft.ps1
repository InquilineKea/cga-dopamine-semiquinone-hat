$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$orca = '<orca_dir>\orca.exe'
$env:Path = 'C:\Program Files\Microsoft MPI\Bin;' + (Split-Path $orca) + ';' + $env:Path
$env:OMP_NUM_THREADS = '1'

function Invoke-OrcaJob([string]$Name) {
    if (Test-Path "$Name.out") {
        throw "$Name.out already exists. Review the current output before restarting."
    }
    Write-Output "$(Get-Date -Format s) Starting $Name"
    $job = Start-Process -FilePath $orca -ArgumentList "$Name.inp" `
        -WorkingDirectory $PSScriptRoot -RedirectStandardOutput "$Name.out" `
        -RedirectStandardError "$Name.err" -WindowStyle Hidden -Wait -PassThru
    if ($job.ExitCode -ne 0 -or !(Select-String "$Name.out" -Pattern 'ORCA TERMINATED NORMALLY' -Quiet)) {
        throw "$Name did not terminate normally. Review its output."
    }
}

function Read-Vibrations([string]$Name) {
    $hessian = Get-Content "$Name.hess" -Raw
    $section = [regex]::Match($hessian, '(?ms)^\$vibrational_frequencies\s*\r?\n.*?^\$')
    if (!$section.Success) {
        throw "Unable to read frequencies from $Name.hess."
    }
    [regex]::Matches($section.Value, '(?m)^\s*\d+\s+(-?\d+\.\d+)\s*$') |
        ForEach-Object { [double]::Parse($_.Groups[1].Value, [Globalization.CultureInfo]::InvariantCulture) }
}

function Confirm-Optimization([string]$Name) {
    if (!(Select-String "$Name.out" -Pattern 'ORCA TERMINATED NORMALLY' -Quiet) -or
        !(Select-String "$Name.out" -Pattern 'THE OPTIMIZATION HAS CONVERGED' -Quiet) -or
        !(Test-Path "$Name.xyz")) {
        throw "$Name did not yield a converged geometry. Review its output."
    }
}

$optJobs = @{'01_reactant_opt'=79728; '02_product_opt'=6012; '08_dft_opt_ts'=73088}
foreach ($job in $optJobs.GetEnumerator()) {
    $running = Get-Process -Id $job.Value -ErrorAction SilentlyContinue
    if ($running -and $running.ProcessName -eq 'orca') {
        Wait-Process -Id $running.Id -ErrorAction SilentlyContinue
    }
    Confirm-Optimization $job.Key
}

Copy-Item -LiteralPath '08_dft_opt_ts.xyz' -Destination 'verified_ts.xyz'
foreach ($job in '03_reactant_freq', '04_product_freq', '06_ts_freq') {
    Invoke-OrcaJob $job
    $spectrum = @(Read-Vibrations $job)
    if ($spectrum.Count -ne 192) { throw "Expected 192 frequency entries for $job." }
    $imaginary = $spectrum | Where-Object { $_ -lt -5 }
    Write-Output "$job frequencies below -5 cm^-1: $imaginary"
    $required = [int]($job -eq '06_ts_freq')
    if (@($imaginary | Where-Object { $null -ne $_ }).Count -ne $required) {
        throw "$job has an unexpected number of imaginary modes."
    }
}

$modeSummary = python .\inspect_path.py .\verified_ts.xyz --hess .\06_ts_freq.hess
if ($LASTEXITCODE -ne 0) { throw 'Unable to inspect the DFT imaginary mode.' }
$modeSummary
$modeLine = $modeSummary | Where-Object { $_ -like 'Mode *displaced*' } | Select-Object -First 1
$numberPattern = '\(\s*([\d.Ee+\-]+),\s*([\d.Ee+\-]+),\s*([\d.Ee+\-]+)\)'
$displacements = [regex]::Matches([string]$modeLine, $numberPattern)
if ($displacements.Count -ne 2) { throw 'Could not verify the DFT hydrogen-transfer mode.' }
$donorChange = [double]$displacements[0].Groups[1].Value - [double]$displacements[1].Groups[1].Value
$acceptorChange = [double]$displacements[0].Groups[2].Value - [double]$displacements[1].Groups[2].Value
if ($donorChange * $acceptorChange -ge 0 -or [math]::Min([math]::Abs($donorChange), [math]::Abs($acceptorChange)) -lt 0.04) {
    throw 'The DFT imaginary mode does not clearly exchange the mapped O-H distances.'
}
Invoke-OrcaJob '07_irc'
Write-Output "$(Get-Date -Format s) DFT IRC finished. Verify both trajectories, endpoint assignments and SCF populations."
