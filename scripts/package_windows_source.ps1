$ErrorActionPreference = "Stop"

$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..")
$ProjectName = Split-Path $RootDir -Leaf
$OutputZip = Join-Path $RootDir "$ProjectName-windows-source.zip"
$StageDir = Join-Path $env:TEMP "$ProjectName-windows-source"

$ExcludeNames = @(
  ".git",
  ".pytest_cache",
  "__pycache__",
  "node_modules",
  "dist",
  "build",
  "release",
  ".venv"
)

$ExcludeFiles = @(
  ".DS_Store"
)

function Copy-ProjectTree {
  param(
    [string]$SourceDir,
    [string]$TargetDir
  )

  if (-not (Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Path $TargetDir | Out-Null
  }

  Get-ChildItem -LiteralPath $SourceDir -Force | ForEach-Object {
    if ($ExcludeNames -contains $_.Name) {
      return
    }

    if (-not $_.PSIsContainer -and $ExcludeFiles -contains $_.Name) {
      return
    }

    if (-not $_.PSIsContainer -and $_.Name -like "*.pyc") {
      return
    }

    if (-not $_.PSIsContainer -and $_.Name -like "*.tsbuildinfo") {
      return
    }

    $Destination = Join-Path $TargetDir $_.Name
    if ($_.PSIsContainer) {
      Copy-ProjectTree -SourceDir $_.FullName -TargetDir $Destination
      return
    }

    Copy-Item -LiteralPath $_.FullName -Destination $Destination
  }
}

if (Test-Path $StageDir) {
  Remove-Item -LiteralPath $StageDir -Recurse -Force
}

if (Test-Path $OutputZip) {
  Remove-Item -LiteralPath $OutputZip -Force
}

$StageRoot = Join-Path $StageDir $ProjectName
Copy-ProjectTree -SourceDir $RootDir -TargetDir $StageRoot
Compress-Archive -LiteralPath $StageRoot -DestinationPath $OutputZip

Write-Output "Created: $OutputZip"
