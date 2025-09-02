@echo off
chcp 65001 >nul
title 🚀 Dashboard Avançado DICON - Launcher

echo.
echo ========================================
echo    🚀 Dashboard Avançado DICON
echo    Inteligência Artificial & ML
echo ========================================
echo.

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado! Instale Python 3.8+ primeiro.
    pause
    exit /b 1
)

echo ✅ Python encontrado!
echo.

echo Verificando dependências...
if not exist "requirements.txt" (
    echo ❌ Arquivo requirements.txt não encontrado!
    pause
    exit /b 1
)

echo ✅ Arquivo requirements.txt encontrado!
echo.

echo Instalando/atualizando dependências...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Erro ao instalar dependências!
    pause
    exit /b 1
)

echo ✅ Dependências instaladas com sucesso!
echo.

echo Iniciando Launcher do Dashboard...
echo.
echo 🎯 O launcher será aberto em uma nova janela
echo 🌐 Os dashboards abrirão automaticamente no navegador
echo.
echo Pressione qualquer tecla para continuar...
pause >nul

start pythonw launcher.py

echo.
echo 🚀 Launcher iniciado com sucesso!
echo.
echo 📊 Dashboard Principal: http://localhost:8050
echo 🧠 Dashboard Clustering: http://localhost:8051
echo.
echo Pressione qualquer tecla para sair...
pause >nul
