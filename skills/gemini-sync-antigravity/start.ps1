#Requires -Version 5.1
<#
  Sobe o servidor MCP local + tunel Tailscale de forma idempotente.
  Uso: .\start.ps1            (porta do .env, padrao 8000)
       .\start.ps1 -Port 8010 (forca outra porta)
#>
[CmdletBinding()]
param(
    [int]$Port = 0
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

function Write-Passo([string]$msg) { Write-Host "[start] $msg" -ForegroundColor Cyan }
function Write-Aviso([string]$msg) { Write-Host "[aviso] $msg" -ForegroundColor Yellow }

$envFile = Join-Path $PSScriptRoot ".env"

function Get-EnvValor([string]$nome) {
    if (-not (Test-Path $envFile)) { return "" }
    foreach ($linha in Get-Content -Path $envFile) {
        if ($linha -match "^\s*$([regex]::Escape($nome))\s*=") {
            return ($linha -split "=", 2)[1].Trim()
        }
    }
    return ""
}

function Set-EnvValor([string]$nome, [string]$valor) {
    $linhas = @()
    if (Test-Path $envFile) { $linhas = @(Get-Content -Path $envFile) }
    $achou = $false
    for ($i = 0; $i -lt $linhas.Count; $i++) {
        if ($linhas[$i] -match "^\s*$([regex]::Escape($nome))\s*=") {
            $linhas[$i] = "$nome=$valor"
            $achou = $true
        }
    }
    if (-not $achou) { $linhas += "$nome=$valor" }
    # UTF-8 sem BOM: Set-Content -Encoding UTF8 no PowerShell 5.1 grava BOM.
    [System.IO.File]::WriteAllLines($envFile, [string[]]$linhas, (New-Object System.Text.UTF8Encoding($false)))
}

function Novo-Token {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    return ([Convert]::ToBase64String($bytes)).Replace("+", "-").Replace("/", "_").Replace("=", "")
}

# 1. Python (aceita python, py -3 e instalacoes em %LOCALAPPDATA%)
# O atalho "python" do Windows pode ser o stub da Microsoft Store, que falha fora do terminal.
Write-Passo "Verificando Python..."
$candidatos = @()
$cmd = Get-Command python -ErrorAction SilentlyContinue
if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $candidatos += , @($cmd.Source, @()) }
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { $candidatos += , @($py.Source, @("-3")) }
foreach ($padrao in @(
    "$env:LOCALAPPDATA\Python\pythoncore-*\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe",
    "C:\Python3*\python.exe"
)) {
    Get-ChildItem $padrao -ErrorAction SilentlyContinue | ForEach-Object {
        $candidatos += , @($_.FullName, @())
    }
}

$exePython = $null
$preArgs = @()
$versao = 0
foreach ($c in $candidatos) {
    $exe = $c[0]
    $pre = @($c[1])
    try {
        $saiu = & $exe @pre -c "import sys; print(sys.version_info[0] * 100 + sys.version_info[1])" 2>$null
        if ($saiu) {
            $num = [int]($saiu | Select-Object -First 1)
            if ($num -ge 310) {
                $exePython = $exe
                $preArgs = $pre
                $versao = $num
                break
            }
        }
    } catch { }
}
if (-not $exePython) {
    throw "Python 3.10+ nao encontrado. Instale em python.org e marque 'Add Python to PATH'."
}
Write-Passo "Python $versao encontrado: $exePython"

# 2. Ambiente virtual + dependencias
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
    Write-Passo "Criando ambiente virtual (.venv)..."
    & $exePython @preArgs -m venv .venv
}
Write-Passo "Instalando dependencias..."
& $venvPy -m pip install --quiet --upgrade pip
& $venvPy -m pip install --quiet -r requirements.txt

# 3. .env
if (-not (Test-Path $envFile)) {
    Copy-Item -Path (Join-Path $PSScriptRoot ".env.example") -Destination $envFile
    Write-Passo ".env criado a partir do .env.example."
}
if ([string]::IsNullOrWhiteSpace((Get-EnvValor "MCP_API_TOKEN"))) {
    Set-EnvValor "MCP_API_TOKEN" (Novo-Token)
    Write-Passo "Token OAuth gerado e salvo no .env."
}

# 4. Porta
if ($Port -gt 0) { Set-EnvValor "MCP_PORT" "$Port" }
$porta = Get-EnvValor "MCP_PORT"
if ([string]::IsNullOrWhiteSpace($porta)) {
    $porta = "8000"
    Set-EnvValor "MCP_PORT" $porta
}

# 5. URL publica + tunel
$baseUrl = Get-EnvValor "MCP_BASE_URL"
if ([string]::IsNullOrWhiteSpace($baseUrl)) {
    if (Get-Command tailscale -ErrorAction SilentlyContinue) {
        Write-Passo "Abrindo tunel Tailscale na porta $porta..."
        & tailscale funnel --bg $porta | Out-Null
        Start-Sleep -Seconds 3
        $status = (& tailscale funnel status) -join "`n"
        $m = [regex]::Match($status, "https://[A-Za-z0-9.-]+\.ts\.net")
        if ($m.Success) {
            $baseUrl = $m.Value
            Set-EnvValor "MCP_BASE_URL" $baseUrl
            Write-Passo "URL publica salva no .env: $baseUrl"
        }
    }
}
if ([string]::IsNullOrWhiteSpace($baseUrl)) {
    Write-Aviso "MCP_BASE_URL vazio: o Gemini Web so alcanca o servidor por uma URL https publica."
}

# 6. Servidor
$logDir = Join-Path $PSScriptRoot "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$saida = Join-Path $logDir "server.out.log"
$erro = Join-Path $logDir "server.err.log"

Write-Passo "Iniciando servidor MCP..."
$proc = Start-Process -FilePath $venvPy -ArgumentList "server.py" -WorkingDirectory $PSScriptRoot `
    -RedirectStandardOutput $saida -RedirectStandardError $erro -PassThru -WindowStyle Hidden

$pronto = $false
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Milliseconds 500
    try {
        Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$porta/.well-known/oauth-authorization-server" -TimeoutSec 2 | Out-Null
        $pronto = $true
        break
    } catch { }
}
if (-not $pronto) {
    Write-Aviso "O servidor nao respondeu em 20s. Veja os logs em: $logDir"
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Write-Host " Servidor local : http://127.0.0.1:$porta"
if ($baseUrl) { Write-Host " URL do Gemini  : $baseUrl/mcp" }
Write-Host " Client ID      : $(Get-EnvValor 'MCP_CLIENT_ID')"
Write-Host " Client secret  : valor de MCP_API_TOKEN no .env"
Write-Host " Logs           : logs\server.out.log | logs\server.err.log"
Write-Host " PID            : $($proc.Id)"
Write-Host "==========================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Para parar: Stop-Process -Id $($proc.Id) -Force"
