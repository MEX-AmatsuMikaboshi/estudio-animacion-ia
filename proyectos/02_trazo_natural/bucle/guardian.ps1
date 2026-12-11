# guardian.ps1 - Vuelve a lanzar el bucle si se detiene antes de la hora tope.
#
# - Si se le pasa -EsperarPid, primero espera a que termine ese bucle (el que ya esta corriendo).
# - La hora tope sale de HORA_TOPE.txt ("yyyy-MM-dd HH:mm"); se lee cada vez, asi que se puede cambiar sin detener nada.
# - Si el bucle duro menos de 5 min (por ejemplo, sin cuota de Claude ni de Codex), espera 20 min antes de relanzarlo.
# - No sirve contra un apagon: si la PC se apaga, hay que lanzarlo otra vez a mano.
#
# Uso:
#   powershell -NoProfile -ExecutionPolicy Bypass -File proyectos\02_trazo_natural\bucle\guardian.ps1 [-EsperarPid 1234]

param([int]$EsperarPid = 0)

$Raiz = "C:\Users\USUARIO\Documents\Estudio_Animacion_IA"
$Dir = Join-Path $Raiz "proyectos\02_trazo_natural\bucle"
$Bucle = Join-Path $Dir "bucle.ps1"
$LogFile = Join-Path $Dir "bucle.log"
$ArchivoTope = Join-Path $Dir "HORA_TOPE.txt"
$Tareas = Join-Path $Dir "TAREAS.md"

function Write-Registro([string]$Mensaje) {
  $linea = "[{0}] [guardian] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Mensaje
  Write-Host $linea
  Add-Content -Path $LogFile -Value $linea
}

function Get-Tope {
  try {
    $txt = (Get-Content $ArchivoTope -Raw -Encoding UTF8).Trim()
    return [datetime]::ParseExact($txt, 'yyyy-MM-dd HH:mm', [Globalization.CultureInfo]::InvariantCulture)
  } catch { return (Get-Date) }
}

function Test-Pendientes {
  foreach ($r in (Get-Content $Tareas -Encoding UTF8)) {
    if ($r -match '^\s*- \[( |~)\]') { return $true }
  }
  return $false
}

if ($EsperarPid -gt 0) {
  Write-Registro "Espero a que termine el bucle que ya corre (PID $EsperarPid)."
  Wait-Process -Id $EsperarPid -ErrorAction SilentlyContinue
}

while ($true) {
  $tope = Get-Tope
  if ((Get-Date) -ge $tope.AddMinutes(-5)) { Write-Registro "Ya es la hora tope ($($tope.ToString('HH:mm'))). Fin."; break }
  if (-not (Test-Pendientes)) { Write-Registro "Ya no quedan tareas. Fin."; break }
  Write-Registro "Lanzo el bucle (hora tope $($tope.ToString('yyyy-MM-dd HH:mm')))."
  $inicio = Get-Date
  $p = Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$Bucle`" -HoraTope $($tope.ToString('HH:mm'))" `
        -WorkingDirectory $Raiz -WindowStyle Minimized -PassThru
  $p.WaitForExit()
  $duro = ((Get-Date) - $inicio).TotalMinutes
  Write-Registro ("El bucle termino despues de {0:N0} min (codigo {1})." -f $duro, $p.ExitCode)
  if ($duro -lt 5) { Write-Registro "Duro muy poco: espero 20 min antes de volver a intentar."; Start-Sleep -Seconds 1200 }
  else { Start-Sleep -Seconds 60 }
}
