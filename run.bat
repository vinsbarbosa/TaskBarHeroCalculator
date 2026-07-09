@echo off
title THB Calculator - Inicializador
echo ===================================================
echo   ⚔ Iniciando a Calculadora de Progresso THB ⚔
echo ===================================================
echo.

:: Verifica se o Python está no PATH
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado no sistema!
    echo Por favor, instale o Python e adicione-o ao PATH do Windows.
    echo.
    pause
    exit /b
)

:: Garante que as dependencias estao instaladas
echo [1/2] Verificando e instalando dependencias (Pillow, pytesseract, openpyxl)...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [AVISO] Ocorreu um problema ao instalar dependencias com 'pip install'.
    echo Tentando iniciar o aplicativo mesmo assim...
    echo.
)

echo.
echo [2/2] Iniciando aplicativo (main.py)...
python main.py
if %errorlevel% neq 0 (
    echo.
    echo [ERRO] O aplicativo encerrou com falha. Veja os detalhes acima.
    echo.
    pause
)
