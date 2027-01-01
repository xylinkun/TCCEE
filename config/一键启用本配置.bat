@echo off
rem ==========================================================================
rem  TCCEE 一键启用本配置
rem  用途：重装 Total Commander、换机或把备份的 User 文件夹放回安装目录后，
rem        双击本 Bat 让 Total Commander 使用本目录这套配置（写 HKCU，无需管理员）。
rem  条件：本 Bat 与 WinCMD.ini 同在 User 目录内，上级目录要有 TotalCMD64.exe。
rem  做法：与安装程序写入的注册表一致（HKCU\Software\Ghisler\Total Commander）：
rem        IniFileName = 本目录\WinCMD.ini   （主配置）
rem        FtpIniName  = 本目录\Wcx_ftp.ini  （FTP 配置）
rem        InstallDir  = 安装目录
rem        随后启动 Total Commander，配置立即生效。
rem ==========================================================================
title TCCEE 一键启用本配置
setlocal EnableExtensions
set "SYS=%SystemRoot%\System32"

for %%I in ("%~dp0.") do set "USRDIR=%%~fI"
for %%I in ("%~dp0..") do set "TCROOT=%%~fI"

if not exist "%USRDIR%\WinCMD.ini" (
  echo 未找到 "%USRDIR%\WinCMD.ini"
  echo 请把本 Bat 放在 User 配置文件夹内（与 WinCMD.ini 同级）再运行。
  echo 请按任意键退出…
  pause >nul
  exit /b 1
)

set "TCEXE="
if exist "%TCROOT%\TotalCMD64.exe" set "TCEXE=%TCROOT%\TotalCMD64.exe"
if not defined TCEXE if exist "%TCROOT%\TotalCMD.EXE" set "TCEXE=%TCROOT%\TotalCMD.EXE"
if not defined TCEXE (
  echo 未在上级目录 "%TCROOT%" 找到 TotalCMD64.exe / TotalCMD.EXE。
  echo 请先把本 User 文件夹放回 Total Commander 安装目录
  echo （与 TotalCMD64.exe 同级）再运行本 Bat。
  echo 请按任意键退出…
  pause >nul
  exit /b 1
)

rem Total Commander 运行中改注册表不会立即生效，先提示退出（64 位 / 32 位都查）
set "TCRUN="
"%SYS%\tasklist.exe" /fi "imagename eq TotalCMD64.exe" 2>nul | "%SYS%\find.exe" /i "TotalCMD64.exe" >nul
if not errorlevel 1 set "TCRUN=1"
if not defined TCRUN (
  "%SYS%\tasklist.exe" /fi "imagename eq TotalCMD.exe" 2>nul | "%SYS%\find.exe" /i "TotalCMD.exe" >nul
  if not errorlevel 1 set "TCRUN=1"
)
if defined TCRUN (
  echo Total Commander 正在运行，请先退出它再运行本 Bat。
  echo 请按任意键退出…
  pause >nul
  exit /b 1
)

echo 正在启用本配置……
"%SYS%\reg.exe" add "HKCU\Software\Ghisler\Total Commander" /v IniFileName /t REG_SZ /d "%USRDIR%\WinCMD.ini" /f >nul
if errorlevel 1 goto failed
"%SYS%\reg.exe" add "HKCU\Software\Ghisler\Total Commander" /v FtpIniName /t REG_SZ /d "%USRDIR%\Wcx_ftp.ini" /f >nul
if errorlevel 1 goto failed
"%SYS%\reg.exe" add "HKCU\Software\Ghisler\Total Commander" /v InstallDir /t REG_SZ /d "%TCROOT%" /f >nul
if errorlevel 1 goto failed

echo.
echo 已启用本配置（HKCU\Software\Ghisler\Total Commander）：
echo   IniFileName = "%USRDIR%\WinCMD.ini"
echo   FtpIniName  = "%USRDIR%\Wcx_ftp.ini"
echo   InstallDir  = "%TCROOT%"
echo.
echo 3 秒后启动 Total Commander……
ping -n 4 127.0.0.1 >nul
start "" "%TCEXE%"
exit /b 0

:failed
echo.
echo 写入注册表失败（HKCU\Software\Ghisler\Total Commander），配置未启用。
echo 请确认当前用户能写入 HKCU 后重试。
echo 请按任意键退出…
pause >nul
exit /b 1
