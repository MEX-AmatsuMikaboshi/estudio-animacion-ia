# lanzar_a_las.ps1 - Espera hasta una hora y entonces lanza el bucle (solo Codex).
#
# - Anota en bucle.log cuando se programa y cuando lanza ("[programado]").
# - Si a esa hora ya hay otro bucle corriendo, no lanza otro.
# - Duerme de minuto en minuto, para no pasarse si la PC estuvo suspendida.
# - Si la PC se apaga antes de la hora, se pierde: hay que programarlo otra vez.
#
# Uso:
#   powershell -NoProfile -ExecutionPolicy Bypass -File lanzar_a_las.ps1 -Hora "2026-12-07 14:30"

param(
  [Parameter(Mandatory = $true)][string]$Hora,
  [string]$Modelo = "gpt-6.2-sol",
  [string]$Esfuerzo = "xhigh",
  [int]$MinutosPorVuelta = 60
)

$Dir = $PSScriptRoot
$Log = Join-Path $Dir "bucle.log"

function Write-Registro([string]$Mensaje) {
  Add-Content -Path $Log -Value ("[{0}] [programado] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Mensaje)
}

$cuando = [datetime]::ParseExact($Hora, 'yyyy-MM-dd HH:mm', [Globalization.CultureInfo]::InvariantCulture)
Write-Registro "Lanzamiento del bucle programado para $Hora (PID $PID)."

while ((Get-Date) -lt $cuando) {
  $faltan = ($cuando - (Get-Date)).TotalSeconds
  Start-Sleep -Seconds ([int][math]::Max(1, [math]::Min(60, $faltan)))
}

$corriendo = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
  Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*bucle.ps1*' }
if ($corriendo) {
  Write-Registro ("No lanzo: ya hay un bucle corriendo (PID {0})." -f (($corriendo | ForEach-Object { $_.ProcessId }) -join ', '))
  exit
}

$argumentos = "-NoProfile -ExecutionPolicy Bypass -File `"$Dir\bucle.ps1`" -SoloCodex -ModeloCodex $Modelo -EsfuerzoCodex $Esfuerzo -MinutosPorVuelta $MinutosPorVuelta"
$p = Start-Process powershell.exe -ArgumentList $argumentos -WindowStyle Minimized -PassThru
Write-Registro "Bucle lanzado (PID $($p.Id))."
