# bucle.ps1 - Bucle de la escuela de trazo natural
#
# Cada vuelta le da a un agente la misma orden: "lee PROMPT.md y cumplelo".
# Usa Claude Code mientras tenga cuota; cuando Claude se queda sin cuota, usa Codex
# y vuelve a intentar con Claude cada cierto tiempo (o a la hora que diga el aviso).
# Se detiene a la hora tope, cuando ya no quedan tareas o con Ctrl+C.
#
# Uso (desde la carpeta del proyecto):
#   & .\proyectos\02_trazo_natural\bucle\bucle.ps1
#   & .\proyectos\02_trazo_natural\bucle\bucle.ps1 -HoraTope 09:45
#   & .\proyectos\02_trazo_natural\bucle\bucle.ps1 -UnaVuelta        (solo una vuelta, para probar)
#   & .\proyectos\02_trazo_natural\bucle\bucle.ps1 -SoloCodex        (no usa Claude)

param(
  [string]$HoraTope = "13:15",
  [int]$MaxVueltas = 80,
  [int]$MinutosPorVuelta = 60,
  [int]$MinutosReintentoClaude = 20,
  [int]$MinutosReintentoCodex = 30,
  [string]$ModeloCodex = "gpt-6.2-astra",
  [string]$EsfuerzoCodex = "high",
  [string]$ModeloClaude = "claude-opus-5-5",
  [string]$EsfuerzoClaude = "high",
  [switch]$SoloCodex,
  [switch]$SoloClaude,
  [switch]$UnaVuelta,
  [double]$MaxRamGB = 8
)

$ErrorActionPreference = "Continue"
$InicioBucle = Get-Date   # solo se vigilan los Python que lancen las vueltas de esta corrida
$Raiz = "C:\Users\USUARIO\Documents\Estudio_Animacion_IA"
$Dir = Join-Path $Raiz "proyectos\02_trazo_natural\bucle"
$Salidas = Join-Path $Dir "salidas"
$LogFile = Join-Path $Dir "bucle.log"
$Tareas = Join-Path $Dir "TAREAS.md"
$Vacio = Join-Path $Salidas "_vacio.txt"
New-Item -ItemType Directory -Force $Salidas | Out-Null
Set-Content -Path $Vacio -Value "" -NoNewline
Set-Location $Raiz

$Orden = "Lee el archivo proyectos/02_trazo_natural/bucle/PROMPT.md y sigue sus instrucciones al pie de la letra."
$Permitidos = "Read,Edit,Write,Glob,Grep,WebSearch,WebFetch,Bash(python:*),Bash(ffmpeg:*),Bash(ffprobe:*),Bash(ls:*),Bash(mkdir:*),Bash(cp:*),Bash(head:*),Bash(tail:*),Bash(wc:*),Bash(grep:*),Bash(find:*),Bash(nvidia-smi:*)"

$ExeClaude = (Get-Command claude -ErrorAction SilentlyContinue).Source
$ExeCodex = $null
$c = Get-Command codex -ErrorAction SilentlyContinue
if ($c) { $ExeCodex = Join-Path (Split-Path $c.Source) "codex.cmd" }
$ExePython = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $ExeClaude) { $SoloCodex = $true }
if (-not $ExeCodex -or -not (Test-Path $ExeCodex)) { $SoloClaude = $true }

# Que Windows no se duerma mientras corre el bucle.
$firma = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$Despierto = Add-Type -MemberDefinition $firma -Name "Despierto" -Namespace "BucleNocturno" -PassThru
[void]$Despierto::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS + ES_SYSTEM_REQUIRED

function Write-Registro([string]$Mensaje) {
  $linea = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Mensaje
  Write-Host $linea
  Add-Content -Path $LogFile -Value $linea
}

function Test-Pendientes {
  foreach ($r in (Get-Content $Tareas -Encoding UTF8)) {
    if ($r -match '^\s*- \[( |~)\]') { return $true }
  }
  return $false
}

function Get-Resumen {
  $t = Get-Content $Tareas -Encoding UTF8
  $h = ($t | Where-Object { $_ -match '^\s*- \[x\]' }).Count
  $m = ($t | Where-Object { $_ -match '^\s*- \[~\]' }).Count
  $p = ($t | Where-Object { $_ -match '^\s*- \[ \]' }).Count
  $n = ($t | Where-Object { $_ -match '^\s*- \[!\]' }).Count
  return "hechas $h, a medias $m, pendientes $p, no se pudieron $n"
}

# Procesos de Python del proyecto (entrenamientos, hojas, pruebas): los que lanzan las vueltas.
function Get-PythonDelProyecto {
  @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match '02_trazo_natural|trazo_' -and $_.CommandLine -notmatch 'revisor_trazo' -and $_.CreationDate -ge $InicioBucle })
}

function Watch-Memoria {
  try {
    foreach ($q in (Get-PythonDelProyecto)) {
      $gb = [double]$q.PrivatePageCount / 1GB
      if ($gb -gt $MaxRamGB) {
        Write-Registro ("  MEMORIA: Python {0} usa {1:N1} GB (maximo {2}). Lo detengo: {3}" -f $q.ProcessId, $gb, $MaxRamGB, $q.CommandLine)
        & taskkill /PID $q.ProcessId /T /F 2>&1 | Out-Null
      }
    }
    $os = Get-CimInstance Win32_OperatingSystem
    $libre = [double]$os.FreeVirtualMemory / 1MB
    if ($libre -lt 6) {
      $mayor = Get-PythonDelProyecto | Sort-Object { [double]$_.PrivatePageCount } -Descending | Select-Object -First 1
      if ($mayor) {
        Write-Registro ("  MEMORIA: Windows solo tiene {0:N1} GB libres. Detengo el Python mas grande ({1}): {2}" -f $libre, $mayor.ProcessId, $mayor.CommandLine)
        & taskkill /PID $mayor.ProcessId /T /F 2>&1 | Out-Null
      }
    }
  } catch {}
}

function Stop-Huerfanos {
  foreach ($q in (Get-PythonDelProyecto)) {
    Write-Registro ("  Quedo un Python suelto de la vuelta ({0}); lo detengo: {1}" -f $q.ProcessId, $q.CommandLine)
    & taskkill /PID $q.ProcessId /T /F 2>&1 | Out-Null
  }
}

function Invoke-Agente([string]$Exe, [string[]]$Argumentos, [string]$Base, [int]$Minutos) {
  $out = "$Base.salida.txt"
  $err = "$Base.errores.txt"
  $p = Start-Process -FilePath $Exe -ArgumentList $Argumentos -WorkingDirectory $Raiz -NoNewWindow -PassThru `
        -RedirectStandardInput $Vacio -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle
  # Espera de 30 en 30 s y vigila la memoria (2026-11-28: un Python llego a 24 GB, Windows se quedo sin memoria y el bucle murio).
  $limiteMs = [int64]($Minutos * 60 * 1000)
  $reloj = [Diagnostics.Stopwatch]::StartNew()
  $termino = $false
  while (-not $termino -and $reloj.ElapsedMilliseconds -lt $limiteMs) {
    $termino = $p.WaitForExit(30000)
    if (-not $termino) { Watch-Memoria }
  }
  if (-not $termino) {
    Write-Registro "  Se paso de $Minutos min: lo detengo (la siguiente vuelta sigue la tarea)."
    & taskkill /PID $p.Id /T /F 2>&1 | Out-Null
    Start-Sleep -Seconds 3
  }
  $texto = ""
  foreach ($f in @($out, $err)) {
    if (Test-Path $f) { $texto += [IO.File]::ReadAllText($f, [Text.Encoding]::UTF8) + "`n" }
  }
  $codigo = -1
  if ($termino) { $codigo = $p.ExitCode }
  return @{ Codigo = $codigo; Texto = $texto; Agotado = (-not $termino) }
}

function Get-HoraReinicio([string]$Texto, [int]$MinutosSiNoDice) {
  $ahora = Get-Date
  # Formato viejo: "usage limit reached|1764235800" (hora Unix)
  if ($Texto -match 'limit reached\|(\d{10})') {
    $t = [DateTimeOffset]::FromUnixTimeSeconds([int64]$Matches[1]).LocalDateTime
    if ($t -gt $ahora -and $t -lt $ahora.AddHours(8)) { return $t.AddMinutes(2) }
  }
  # Formato nuevo: "resets 5:30am" o "resets at 5am"
  if ($Texto -match '(?i)resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)') {
    $h = [int]$Matches[1]; $m = 0
    if ($Matches[2]) { $m = [int]$Matches[2] }
    $ampm = $Matches[3].ToLower()
    if ($ampm -eq "pm" -and $h -lt 12) { $h += 12 }
    if ($ampm -eq "am" -and $h -eq 12) { $h = 0 }
    $t = $ahora.Date.AddHours($h).AddMinutes($m)
    if ($t -le $ahora) { $t = $t.AddDays(1) }
    if ($t -lt $ahora.AddHours(8)) { return $t.AddMinutes(2) }
  }
  return $ahora.AddMinutes($MinutosSiNoDice)
}

$PatronLimite = '(?i)(usage limit|hit your (usage )?limit|limit reached|rate.?limit|out of (extra )?usage|5-hour limit|weekly limit|quota|429|too many requests)'

$Tope = (Get-Date).Date.Add([TimeSpan]::Parse($HoraTope))
if ($Tope -lt (Get-Date)) { $Tope = $Tope.AddDays(1) }
# Si existe HORA_TOPE.txt (formato "yyyy-MM-dd HH:mm"), manda sobre -HoraTope y se vuelve a leer en cada vuelta:
# asi se puede alargar o acortar el bucle sin detenerlo.
$ArchivoTope = Join-Path $Dir "HORA_TOPE.txt"
function Update-Tope {
  if (-not (Test-Path $ArchivoTope)) { return }
  try {
    $txt = (Get-Content $ArchivoTope -Raw -Encoding UTF8).Trim()
    $nuevo = [datetime]::ParseExact($txt, 'yyyy-MM-dd HH:mm', [Globalization.CultureInfo]::InvariantCulture)
    if ($nuevo -ne $script:Tope) {
      $script:Tope = $nuevo
      Write-Registro "Hora tope desde HORA_TOPE.txt: $($nuevo.ToString('yyyy-MM-dd HH:mm'))"
    }
  } catch {}
}
$ClaudeLibre = Get-Date
$CodexLibre = Get-Date
$ErroresSeguidos = 0

Write-Registro "=== Bucle iniciado. Hora tope: $($Tope.ToString('yyyy-MM-dd HH:mm')). Claude: $ModeloClaude ($EsfuerzoClaude) | Codex: $ModeloCodex ($EsfuerzoCodex) ==="
Write-Registro "Tareas: $(Get-Resumen)"

$v = 0
while ($v -lt $MaxVueltas) {
  Update-Tope
  $ahora = Get-Date
  if ($ahora -ge $Tope) { Write-Registro "Llego la hora tope. Fin."; break }
  if (-not (Test-Pendientes)) { Write-Registro "Ya no quedan tareas. Fin."; break }

  # Revisiones pendientes: las atiende otro modelo (Opus 5.5 y GPT-6.2-Astra en xhigh) entre vuelta y vuelta.
  $pedidos = @(Get-ChildItem -Path (Join-Path $Raiz "proyectos\02_trazo_natural") -Recurse -Filter "pedir_revision.json" -ErrorAction SilentlyContinue)
  if ($pedidos.Count -gt 0 -and $ExePython) {
    Write-Registro "Hay $($pedidos.Count) pedido(s) de revision: los atiende el revisor externo."
    $baseRev = Join-Path $Salidas ("revision_{0}" -f (Get-Date -Format "HHmmss"))
    $rr = Invoke-Agente $ExePython @("-I", ('"' + (Join-Path $Raiz "herramientas\revisor_trazo.py") + '"')) $baseRev 60
    foreach ($l in ($rr.Texto -split "`n")) { if ($l -match '\[revisor') { Write-Registro ("  " + $l.Trim()) } }
    $ahora = Get-Date
    if ($ahora -ge $Tope) { Write-Registro "Llego la hora tope. Fin."; break }
  }

  $usar = $null
  if (-not $SoloCodex -and $ahora -ge $ClaudeLibre) { $usar = "claude" }
  elseif (-not $SoloClaude -and $ahora -ge $CodexLibre) { $usar = "codex" }

  if (-not $usar) {
    $prox = $null
    if (-not $SoloCodex) { $prox = $ClaudeLibre }
    if (-not $SoloClaude -and (($prox -eq $null) -or ($CodexLibre -lt $prox))) { $prox = $CodexLibre }
    if ($prox -ge $Tope) { Write-Registro "Ni Claude ni Codex tienen cuota antes de la hora tope. Fin."; break }
    $seg = [int][Math]::Max(60, ($prox - (Get-Date)).TotalSeconds)
    Write-Registro "Claude y Codex sin cuota por ahora. Espero hasta las $($prox.ToString('HH:mm'))."
    Start-Sleep -Seconds $seg
    continue
  }

  $v++
  $limite = [int][Math]::Min($MinutosPorVuelta, [Math]::Floor(($Tope.AddMinutes(15) - $ahora).TotalMinutes))
  if ($limite -lt 5) { $limite = 5 }
  $base = Join-Path $Salidas ("{0:000}_{1}_{2}" -f $v, $usar, (Get-Date -Format "HHmm"))
  Write-Registro "Vuelta $v con $usar (maximo $limite min)."

  if ($usar -eq "claude") {
    $argumentos = @("-p", ('"' + $Orden + '"'), "--model", $ModeloClaude, "--effort", $EsfuerzoClaude, "--output-format", "json", "--permission-mode", "acceptEdits", "--allowedTools", ('"' + $Permitidos + '"'))
    $r = Invoke-Agente $ExeClaude $argumentos $base $limite
    $json = $null
    try {
      $lineaJson = ($r.Texto -split "`n" | Where-Object { $_.Trim().StartsWith('{') } | Select-Object -Last 1)
      if ($lineaJson) { $json = $lineaJson | ConvertFrom-Json }
    } catch {}
    if ($json -and $json.result) { Set-Content -Path "$base.respuesta.md" -Value $json.result -Encoding UTF8 }
    $exito = ($r.Codigo -eq 0) -and $json -and (-not $json.is_error)
    if ($exito) {
      $ErroresSeguidos = 0
      $ultima = ($json.result -split "`n" | Where-Object { $_ -match 'VUELTA TERMINADA' } | Select-Object -Last 1)
      Write-Registro ("  Claude termino: {0} turnos, {1} min. {2}" -f $json.num_turns, [int]($json.duration_ms / 60000), $ultima)
    } elseif ($r.Agotado) {
      $ErroresSeguidos = 0
    } elseif ($r.Texto -match $PatronLimite) {
      $ClaudeLibre = Get-HoraReinicio $r.Texto $MinutosReintentoClaude
      Write-Registro "  Claude sin cuota. Lo vuelvo a intentar a las $($ClaudeLibre.ToString('HH:mm')). Mientras tanto, Codex."
    } else {
      $ErroresSeguidos++
      $msg = ($r.Texto.Trim() -split "`n" | Select-Object -Last 2) -join " | "
      Write-Registro "  Error de Claude (codigo $($r.Codigo)): $msg"
      if ($ErroresSeguidos -ge 3) {
        $ClaudeLibre = (Get-Date).AddMinutes(10); $ErroresSeguidos = 0
        Write-Registro "  Tres errores seguidos: dejo descansar a Claude 10 min."
      } else { Start-Sleep -Seconds 60 }
    }
  } else {
    $resumen = "$base.respuesta.md"
    $argumentos = @("exec", "-m", $ModeloCodex, "-c", "model_reasoning_effort=$EsfuerzoCodex", "-c", "web_search=live",
                    "--skip-git-repo-check", "-C", ('"' + $Raiz + '"'), "-o", ('"' + $resumen + '"'),
                    ('"' + $Orden + ' Eres Codex."'))
    $r = Invoke-Agente $ExeCodex $argumentos $base $limite
    $exito = ($r.Codigo -eq 0) -and (Test-Path $resumen) -and ((Get-Item $resumen).Length -gt 0)
    if ($exito) {
      $ErroresSeguidos = 0
      $ultima = (Get-Content $resumen -Encoding UTF8 | Where-Object { $_ -match 'VUELTA TERMINADA' } | Select-Object -Last 1)
      Write-Registro "  Codex termino. $ultima"
    } elseif ($r.Agotado) {
      $ErroresSeguidos = 0
    } elseif ($r.Texto -match $PatronLimite) {
      $CodexLibre = Get-HoraReinicio $r.Texto $MinutosReintentoCodex
      Write-Registro "  Codex sin cuota. Lo vuelvo a intentar a las $($CodexLibre.ToString('HH:mm'))."
    } else {
      $ErroresSeguidos++
      $msg = ($r.Texto.Trim() -split "`n" | Select-Object -Last 2) -join " | "
      Write-Registro "  Error de Codex (codigo $($r.Codigo)): $msg"
      if ($ErroresSeguidos -ge 3) {
        $CodexLibre = (Get-Date).AddMinutes(10); $ErroresSeguidos = 0
        Write-Registro "  Tres errores seguidos: dejo descansar a Codex 10 min."
      } else { Start-Sleep -Seconds 60 }
    }
  }

  Stop-Huerfanos
  Write-Registro "  Tareas: $(Get-Resumen)"
  if ($UnaVuelta) { Write-Registro "Era solo una vuelta de prueba. Fin."; break }
}

[void]$Despierto::SetThreadExecutionState([uint32]2147483648)   # Windows ya puede dormirse
Write-Registro "=== Bucle detenido. Tareas: $(Get-Resumen) ==="
