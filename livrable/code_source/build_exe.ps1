# Construit l'executable Windows de l'application (PyInstaller, mode --onedir --windowed),
# le controle avec --selftest, puis produit l'archive de remise dist\SatisfactionSupportIT.zip.
# Usage (depuis ce dossier, environnement virtuel actif) :  .\build_exe.ps1
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$Nom = "SatisfactionSupportIT"
$Python = "python"
$Exe = "dist\$Nom\$Nom.exe"
$Zip = "dist\$Nom.zip"

foreach ($f in @("models\model.joblib", "models\meta.json", "models\reference_explication.json")) {
    if (-not (Test-Path $f)) {
        throw "Fichier manquant : $f. Lancez d'abord 'python src/train.py' puis 'python src/explication.py'."
    }
}
if (-not (Get-Command $Python -ErrorAction SilentlyContinue)) { throw "Python introuvable : activez votre environnement virtuel." }

& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name $Nom --paths . `
    --add-data "models;models" src/app.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller a echoue (code $LASTEXITCODE)." }

# --windowed : pas de console, le resultat du controle est le code de sortie.
$proc = Start-Process -FilePath $Exe -ArgumentList "--selftest" -Wait -PassThru
if ($proc.ExitCode -ne 0) { throw "Le controle --selftest de l'executable a echoue (code $($proc.ExitCode))." }
Write-Host "Controle --selftest : OK (code 0)."

if (Test-Path $Zip) { Remove-Item $Zip -Force }
Compress-Archive -Path "dist\$Nom" -DestinationPath $Zip
Write-Host "Archive creee : $Zip"
