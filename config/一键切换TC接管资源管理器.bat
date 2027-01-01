@echo off
rem mode con cols=48 lines=20
title 请按键选择相应的操作
rem color 2F
color 0e
SetLocal EnableDelayedExpansion
for %%I in ("%~dp0..") do set "TCROOT=%%~fI"
if not exist "%TCROOT%\TOTALCMD.INC" (echo 请将本Bat放在TC配置目录 User 中执行，Win7以上系统右键管理员权限运行！&&echo 请按任意键退出…&&Pause >nul&&Exit)
rd "%SystemRoot%\System32\Test_permissions" >NUL 2>NUL
md "%SystemRoot%\System32\Test_permissions" 2>NUL||(echo 系统为Win7以上系统，请使用右键管理员权限运行！&&echo 请按任意键退出…&&Pause >nul&&Exit)
rd "%SystemRoot%\System32\Test_permissions" 2>NUL
goto Menu

:Menu
(ver|find /i "5.1" >NUL 2>NUL)&&(goto MenuXp)
rem echo >NUL
echo ;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
echo 菜单选项:
echo >NUL
echo 1.资源管理器默认用Total Commaner打开  【请按t键】
rem echo >NUL
echo 2.恢复资源管理器系统默认打开方式  【请按e键】
rem echo >NUL
echo 3.直接退出本Bat  【请按x键】
echo 说明：如未做任何选择或按键，本Bat将不做任何操作，默认在30秒后自动退出
rem echo >NUL
echo ;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
choice /c:tex /t:30 /d:x /m:请选择
if errorlevel 3 goto end
if errorlevel 2 goto Restore
if errorlevel 1 goto Replace

:Restore
rem reg delete HKCR\Directory\shell /ve /f
reg add HKCR\Directory\shell /ve /d none /f >NUL 2>NUL
rem reg delete HKCR\Drive\shell /ve /f
reg add HKCR\Drive\shell /ve /d none /f >NUL 2>NUL
reg delete HKCR\Folder\shell /ve /f >NUL 2>NUL
reg add HKCR\Folder\shell\open\command /v DelegateExecute /d {11dbb47c-a525-400b-9e80-a54615a090c0} /f >NUL 2>NUL
reg add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "%%SystemRoot%%\Explorer.exe" /f >NUL 2>NUL
rem 
rem echo 还原完成
rem ping -n 2 10 >nul
rem goto menu
rem 
echo 已恢复资源管理器系统默认打开方式！
echo 请按任意键退出&&pause >NUL
goto end

:RestoreXp
rem 必须将Directory\shell和Drive\shell的默认值设为none，然后，将Folder\shell的默认值删除，这是系统的默认
rem 同时，已添加在Directory\shell\command和Drive\shell\command的TC相关数据无需删除即可
reg add HKCR\Directory\shell /ve /d none /f >NUL 2>NUL
reg add HKCR\Drive\shell /ve /d none /f >NUL 2>NUL
reg delete HKCR\Folder\shell /ve /f >NUL 2>NUL
rem 下行为系统默认数值，如系统未作更动，无需设置、执行亦可
reg add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "%%SystemRoot%%\Explorer.exe /idlist,%%I,%%L" /f >NUL 2>NUL
echo 已恢复资源管理器系统默认打开方式！
echo 请按任意键退出&&pause >NUL
goto end

:Replace
reg add HKCR\Directory\shell /ve /d none /f >NUL 2>NUL
reg add HKCR\Drive\shell /ve /d none /f >NUL 2>NUL
reg delete HKCR\Folder\shell /ve /f >NUL 2>NUL
reg delete HKCR\Folder\shell\open\command /v DelegateExecute /f >NUL 2>NUL
rem 
rem 下面两行注释的为本作者自己使用，使用者可根据情况修改使用
rem NirCMD.EXE elevatecmd execmd %SystemRoot%\System32\reg.exe delete HKCR\Folder\shell\open\command /v DelegateExecute /f
rem if exist "%Windir%\SysWOW64" (NirCMD.EXE elevatecmd execmd %SystemRoot%\System32\reg.exe add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "%%ncdir%%\x64\NirCMD.EXE elevate %%tcdir%%\TOTALCMD.EXE /O /T \"%%1\"" /f) else (NirCMD.EXE elevatecmd execmd %SystemRoot%\System32\reg.exe add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "%%ncdir%%\x32\NirCMD.EXE elevate %%tcdir%%\TOTALCMD.EXE /O /T \"%%1\"" /f)
rem
if exist "%TCROOT%\TOTALCMD64.EXE" (reg add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "\"%TCROOT%\TOTALCMD64.EXE\" /O /T \"%%1\"" /f >NUL 2>NUL) else (reg add HKCR\Folder\shell\open\command /ve /t REG_EXPAND_SZ /d "\"%TCROOT%\TOTALCMD.EXE\" /O /T \"%%1\"" /f >NUL 2>NUL)
rem 
rem echo 替换完成
rem ping -n 2 10 >nul
rem goto menu
rem 
echo 已将Total Commaner设置为资源管理器默认打开程序！
echo 请按任意键退出&&pause >NUL
goto end

:ReplaceXp
rem Xp系统下，Directory比Folder主键更有优先级，仅更改和添加Directory的相应主键即可，无需再更改Folder主键，保留系统默认即可
rem 同时，Drive的相应主键亦需添加
rem 综上所述，就是要删除Directory和Drive的系统原默认的none键值，并添加TC打开命令
reg delete HKCR\Directory\shell /ve /f >NUL 2>NUL
reg add HKCR\Directory\shell\open\command /ve /t REG_EXPAND_SZ /d "\"%TCROOT%\TOTALCMD.EXE\" /O /T \"%%1\"" /f >NUL 2>NUL
reg delete HKCR\Drive\shell /ve /f >NUL 2>NUL
reg add HKCR\Drive\shell\open\command /ve /t REG_EXPAND_SZ /d "\"%TCROOT%\TOTALCMD.EXE\" /O /T \"%%1\"" /f >NUL 2>NUL
reg delete HKCR\Folder\shell /ve /f >NUL 2>NUL
echo 已将Total Commaner设置为资源管理器默认打开程序！
echo 请按任意键退出&&pause >NUL
goto end

:MenuXp
rem 因为Xp系统没有choice.exe的cmd程序，故使用Set /p命令替代
cls
echo ;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
echo 菜单选项
rem echo >NUL
echo 1.资源管理器默认用Total Commaner打开  【请按t键】
rem echo >NUL
echo 2.恢复资源管理器系统默认打开方式  【请按e键】
rem echo >NUL
echo 3.直接退出本Bat  【请按x键】
rem echo >NUL
echo ;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
set /p st=请输入选项并回车：
if /i "%st%"=="t" goto ReplaceXp
if /i "%st%"=="e" goto RestoreXp
if /i "%st%"=="x" goto end

:end
