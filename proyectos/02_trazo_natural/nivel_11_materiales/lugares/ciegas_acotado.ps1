param(
    [ValidateSet('leer','repetir')][string]$Accion = 'leer',
    [ValidateSet('gemma4:12b','gemma3:4b')][string]$Modelo = 'gemma4:12b',
    [ValidateRange(0,49)][int]$CapasGpu = 0,
    [ValidateRange(1,12)][int]$Lote = 12
)

$ErrorActionPreference = 'Stop'
if (-not $env:TRAZO_ENFRIAR) { throw 'Ejecuta este script desde trazo_vigilante.py.' }
if (Get-NetTCPConnection -LocalPort 11435 -State Listen -ErrorAction SilentlyContinue) {
    throw 'El puerto local 11435 ya está ocupado.'
}
$env:OLLAMA_HOST = '127.0.0.1:11435'
$env:OLLAMA_NUM_PARALLEL = '1'
$env:OLLAMA_MAX_LOADED_MODELS = '1'
$env:OLLAMA_CONTEXT_LENGTH = '1024'
$env:OLLAMA_NO_CLOUD = '1'
if ($Modelo -eq 'gemma4:12b') {
    $env:LLAMA_ARG_REPACK = '0'
    $env:LLAMA_ARG_IMAGE_MAX_TOKENS = '128'
}
$carpeta = Join-Path $PSScriptRoot 'a_ciegas'
$registro = 'ollama_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$servidor = Start-Process -FilePath (Get-Command ollama).Source -ArgumentList 'serve' -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $carpeta ($registro + '_stdout.log')) `
    -RedirectStandardError (Join-Path $carpeta ($registro + '.log'))
$codigo = 1
try {
    $limite = (Get-Date).AddSeconds(15)
    do {
        try { $modelos = Invoke-RestMethod 'http://127.0.0.1:11435/api/tags' -TimeoutSec 2 }
        catch { Start-Sleep -Milliseconds 350 }
    } while (-not $modelos -and -not $servidor.HasExited -and (Get-Date) -lt $limite)
    if ($modelos.models.name -notcontains $Modelo) { throw 'El modelo solicitado no está disponible localmente.' }
    & python -I -B -X utf8 (Join-Path $PSScriptRoot 'ciegas.py') $Accion --puerto 11435 `
        --modelo $Modelo --capas-gpu $CapasGpu --lote $Lote
    $codigo = $LASTEXITCODE
} finally {
    if (-not $servidor.HasExited) { & taskkill.exe /PID $servidor.Id /T /F | Out-Null }
}
exit $codigo
