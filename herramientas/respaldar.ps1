# respaldar.ps1 - Respaldo del estudio en el disco D: (disco USB WD de 1 TB del usuario).
#
# Que guarda, dentro de D:\Respaldos_Estudio_Animacion_IA\ :
#   copia\                      copia completa del proyecto. Agrega y actualiza; NUNCA borra nada:
#                               si un archivo se borra en C:, se queda aqui.
#   versiones\AAAA-MM-DD_HHmm\  las notas, el codigo, las tareas y los datos chicos (menos de 2 MB)
#                               que cambiaron desde el respaldo anterior. Sirve para volver a una
#                               version vieja si un archivo se pisa o se echa a perder.
#   memoria_claude\             la memoria de Claude de este proyecto.
#   respaldos.log               una linea por respaldo.
#
# Uso (desde cualquier carpeta):
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\USUARIO\Documents\Estudio_Animacion_IA\herramientas\respaldar.ps1
# La primera vez se agrega -Primera (crea la carpeta y la marca del disco). Despues, si no
# encuentra la marca, se detiene: asi no escribe en otro disco que quede con la letra D:.

param(
  [string]$Disco = "D:",
  [switch]$Primera
)

$ErrorActionPreference = "Continue"
$Origen  = "C:\Users\USUARIO\Documents\Estudio_Animacion_IA"
$Memoria = "C:\Users\USUARIO\.claude\projects\C--Users-USUARIO-Documents-Estudio-Animacion-IA\memory"
$Destino = Join-Path $Disco "Respaldos_Estudio_Animacion_IA"
$Marca   = Join-Path $Destino "ES_EL_DISCO_DE_RESPALDO.txt"
$Log     = Join-Path $Destino "respaldos.log"
$Ultimo  = Join-Path $Destino "ultimo_respaldo.txt"
$Candado = Join-Path $Destino "respaldo_en_curso.txt"
# Registro local en C: (por si D: no esta o algo falla antes de escribir en D:) y transcripcion de la ultima corrida.
$LogLocal = Join-Path $Origen "herramientas\respaldo_local.log"
try { Start-Transcript -Path (Join-Path $env:LOCALAPPDATA "respaldo_estudio_ultima_corrida.txt") -Force | Out-Null } catch {}
Add-Content -Path $LogLocal -Value ("[{0}] inicio PID {1}; {2}\ existe: {3}; marca: {4}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $PID, $Disco, (Test-Path "$Disco\"), (Test-Path $Marca))

function Salir([string]$Mensaje, [int]$Codigo) {
  Write-Host $Mensaje
  $linea = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Mensaje
  Add-Content -Path $LogLocal -Value $linea
  if (Test-Path $Destino) { Add-Content -Path $Log -Value $linea }
  try { Stop-Transcript | Out-Null } catch {}
  exit $Codigo
}

# 1) El disco correcto
if (-not (Test-Path "$Disco\")) { Salir "NO HAY DISCO $Disco conectado. No se hizo el respaldo." 2 }
if (-not (Test-Path $Marca)) {
  if (-not $Primera) { Salir "En $Disco no esta la marca del disco de respaldo. No se hizo nada (usa -Primera solo la primera vez)." 3 }
  New-Item -ItemType Directory -Force $Destino | Out-Null
  $disk = Get-Partition -DriveLetter $Disco.TrimEnd(':') -ErrorAction SilentlyContinue | Get-Disk -ErrorAction SilentlyContinue
  @(
    "Este disco guarda los respaldos del Estudio de Animacion IA."
    "Creado: $(Get-Date -Format 'yyyy-MM-dd HH:mm')   Disco: $($disk.FriendlyName)  Serie: $($disk.SerialNumber)"
    ""
    "Como recuperar algo:"
    " - Un archivo o carpeta: copialo de copia\ a su mismo lugar en C:\Users\USUARIO\Documents\Estudio_Animacion_IA\"
    " - Una version vieja de una nota, tarea o codigo: buscala en versiones\ (cada carpeta es un respaldo,"
    "   con solo lo que cambio ese dia; la mas reciente antes del problema es la buena)."
    " - La memoria de Claude: memoria_claude\ va en C:\Users\USUARIO\.claude\projects\C--Users-USUARIO-Documents-Estudio-Animacion-IA\memory\"
  ) | Set-Content -Path $Marca -Encoding UTF8
}

# 2) Que no corran dos respaldos a la vez
if (Test-Path $Candado) {
  $pidViejo = (Get-Content $Candado -Raw).Trim()
  if ($pidViejo -and (Get-Process -Id $pidViejo -ErrorAction SilentlyContinue)) { Salir "Ya hay un respaldo corriendo (PID $pidViejo)." 4 }
}
Set-Content -Path $Candado -Value $PID

# 3) Espacio libre: el proyecto completo mas 5 GB de margen
$libre = (Get-PSDrive $Disco.TrimEnd(':')).Free
$tamProyecto = (Get-ChildItem $Origen -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
if ($libre -lt ($tamProyecto + 5GB)) {
  Remove-Item $Candado -Force
  Salir ("Poco espacio en {0}: {1:N1} GB libres. No se hizo el respaldo." -f $Disco, ($libre / 1GB)) 5
}

$inicio = Get-Date
$sello = $inicio.ToString("yyyy-MM-dd_HHmm")

# 4) Copia completa (sin borrar nada en el respaldo)
$roboLog = Join-Path $Destino "robocopy_ultimo.log"
robocopy $Origen (Join-Path $Destino "copia") /E /COPY:DAT /DCOPY:T /R:1 /W:2 /XJ /MT:4 /NP /NFL /NDL /XD __pycache__ /LOG:$roboLog | Out-Null
$codigoCopia = $LASTEXITCODE
robocopy $Memoria (Join-Path $Destino "memoria_claude") /E /COPY:DAT /R:1 /W:2 /NP /NFL /NDL | Out-Null
$codigoMemoria = $LASTEXITCODE

# 5) Versiones: lo chico que cambio desde el respaldo anterior
$desde = [datetime]::MinValue
if (Test-Path $Ultimo) {
  try { $desde = [datetime]::ParseExact((Get-Content $Ultimo -Raw).Trim(), 'yyyy-MM-dd HH:mm:ss', [Globalization.CultureInfo]::InvariantCulture) } catch {}
}
$ext = @('.md', '.json', '.py', '.ps1', '.csv', '.txt', '.toml', '.html', '.yaml', '.yml')
$cambiados = Get-ChildItem $Origen -Recurse -File -ErrorAction SilentlyContinue | Where-Object {
  ($ext -contains $_.Extension.ToLower()) -and ($_.Length -lt 2MB) -and ($_.LastWriteTime -gt $desde) -and
  ($_.FullName -notmatch '\\__pycache__\\') -and ($_.FullName -notmatch '\\proyectos\\02_trazo_natural\\datos\\')
}
$carpetaVersion = Join-Path $Destino ("versiones\" + $sello)
$nVersiones = 0; $fallos = 0
foreach ($a in $cambiados) {
  $rel = $a.FullName.Substring($Origen.Length + 1)
  $dest = Join-Path $carpetaVersion $rel
  try {
    New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
    Copy-Item -LiteralPath $a.FullName -Destination $dest -Force -ErrorAction Stop
    $nVersiones++
  } catch { $fallos++ }
}

# 6) Resultado
$ok = ($codigoCopia -lt 8) -and ($codigoMemoria -lt 8)
if ($ok) { Set-Content -Path $Ultimo -Value $inicio.ToString('yyyy-MM-dd HH:mm:ss') }
Remove-Item $Candado -Force -ErrorAction SilentlyContinue
$min = [math]::Round(((Get-Date) - $inicio).TotalMinutes, 1)
$libreDespues = (Get-PSDrive $Disco.TrimEnd(':')).Free / 1GB
$estado = if ($ok) { "OK" } else { "FALLO (robocopy $codigoCopia / memoria $codigoMemoria; ver robocopy_ultimo.log)" }
Salir ("Respaldo {0}: copia completa (robocopy {1}), {2} archivos en versiones\{3}, {4} sin copiar, {5} min, {6:N1} GB libres en {7}." -f $estado, $codigoCopia, $nVersiones, $sello, $fallos, $min, $libreDespues, $Disco) ([int](-not $ok))
