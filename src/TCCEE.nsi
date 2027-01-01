; TCCEE - Total Commander 中文增强版（第三方整合包）安装脚本
; 基于官方 Total Commander 11.58.1 x64 + 飞扬时空中文增强版 9.3 的公开整合资源
; 构建: makensis.exe src\TCCEE.nsi  (路径均相对脚本自身目录)

Unicode true
Name "Total Commander 中文增强版 20270101 (11.58)"
Caption "Total Commander 中文增强版 20270101 (11.58) 安装"
BrandingText "中县百姓作品 · 基于飞扬时空 TCCEE 9.3 改进 · github.com/xylinkun/TCCEE"
OutFile "${__FILEDIR__}\..\dist\TCCEE_x64_20270101(11.58).exe"
!define PAYLOAD "${__FILEDIR__}\..\payload"
InstallDir "$LOCALAPPDATA\TotalCMD64"
InstallDirRegKey HKCU "Software\Ghisler\Total Commander" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
XPStyle on
ShowInstDetails show
AutoCloseWindow false

VIProductVersion "2027.01.01.0"
VIAddVersionKey /LANG=2052 "ProductName" "Total Commander 中文增强版"
VIAddVersionKey /LANG=2052 "CompanyName" "中县百姓"
VIAddVersionKey /LANG=2052 "LegalTrademarks" "基于飞扬时空 TCCEE 9.3 改进，主程序为 Ghisler 官方 Total Commander"
VIAddVersionKey /LANG=2052 "FileDescription" "TCCEE 20270101 (Total Commander 11.58.1 x64) 安装包"
VIAddVersionKey /LANG=2052 "FileVersion" "20270101"
VIAddVersionKey /LANG=2052 "LegalCopyright" "基于 Ghisler Software GmbH 官方 Total Commander 的第三方整合包"
VIAddVersionKey /LANG=2052 "Comments" "官方主程序 + 中文语言 + 精选插件/工具 + 集中式配置 + 扁平图标"
VIAddVersionKey /LANG=2052 "ProductVersion" "20270101"

!include "MUI2.nsh"
!define ASSETS "${__FILEDIR__}\assets"
!define MUI_WELCOMEBITMAP "${ASSETS}\modern-wizard.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP "${ASSETS}\modern-header.bmp"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\TotalCMD64.exe"
!define MUI_FINISHPAGE_RUN_TEXT "立即运行 Total Commander"
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\User\README.txt"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "查看配置目录说明"
!define MUI_FINISHPAGE_LINK "GitHub 项目主页：github.com/xylinkun/TCCEE"
!define MUI_FINISHPAGE_LINK_LOCATION "https://github.com/xylinkun/TCCEE"
!insertmacro MUI_PAGE_WELCOME
!define LICENSE_FILE "${__FILEDIR__}\..\docs\安装说明.txt"
!insertmacro MUI_PAGE_LICENSE "${LICENSE_FILE}"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "SimpChinese"

; ---------------- 主程序与内置组件 ----------------
Section "Total Commander 11.58.1 主程序及整合组件 (必需)" SEC_CORE
  SectionIn RO
  SetOutPath "$INSTDIR"
  SetOverwrite on
  ; 先安装除 User\（集中配置，不覆盖）与 Fonts\（字体区段自行安装）外的全部文件
  File /r /x "User" /x "Fonts" "${PAYLOAD}\*.*"
  ; 集中配置目录：升级安装时不覆盖用户已有配置
  SetOutPath "$INSTDIR\User"
  SetOverwrite off
  File "${PAYLOAD}\User\WinCMD.ini"
  File "${PAYLOAD}\User\usercmd.ini"
  File "${PAYLOAD}\User\User.ini"
  File "${PAYLOAD}\User\TCIgnore.ini"
  File "${PAYLOAD}\User\README.txt"
  File "${PAYLOAD}\User\Wincmd.key"
  File "${PAYLOAD}\User\一键切换TC接管资源管理器.bat"
  File "${PAYLOAD}\User\一键启用本配置.bat"
  SetOutPath "$INSTDIR\User\Bars"
  File "${PAYLOAD}\User\Bars\*.bar"
  SetOutPath "$INSTDIR\User\Icons"
  File "${PAYLOAD}\User\Icons\Win11Icons.dll"
  File "${PAYLOAD}\User\Icons\*.ico"
  SetOutPath "$INSTDIR\User\History"
  File "${PAYLOAD}\User\History\*.ini"

  ; 语言与菜单资源集中到 User\Language\。TC 10.50 起将 .lng/.mnu/.inc/.ini/.chm
  ; 作为一组从任意目录加载，主配置 LanguageIni / Mainmenu 已用完整路径指向此处，
  ; 因此程序根目录无需保留 Language 目录，升级安装也不会覆盖使用者修改过的菜单。
  SetOutPath "$INSTDIR\User\Language"
  SetOverwrite off
  File "${PAYLOAD}\User\Language\*.*"
  ; 内置工具与私有 ini 集中在 User\Tools\：程序文件随包更新，私有 ini 不覆盖用户修改
  SetOutPath "$INSTDIR\User\Tools"
  SetOverwrite on
  File /r /x "*.ini" "${PAYLOAD}\User\Tools\*.*"
  SetOverwrite off
  SetOutPath "$INSTDIR\User\Tools\F4Menu"
  File "${PAYLOAD}\User\Tools\F4Menu\F4Menu.ini"
  SetOutPath "$INSTDIR\User\Tools\MyHash64"
  File "${PAYLOAD}\User\Tools\MyHash64\MyHash64.ini"
  SetOutPath "$INSTDIR\User\Tools\Notepad4"
  File "${PAYLOAD}\User\Tools\Notepad4\Notepad4.ini"
  File "${PAYLOAD}\User\Tools\Notepad4\Notepad4 DarkTheme.ini"
  File "${PAYLOAD}\User\Tools\Notepad4\matepath.ini"
  SetOverwrite on

  ; 注册表：主配置与 FTP 配置均指向 User\，覆盖旧版残留的注册表路径。
  ; Wcx_ftp.ini 由 TC 首次使用 FTP 时生成，安装包不预置。
  WriteRegStr HKCU "Software\Ghisler\Total Commander" "IniFileName" "$INSTDIR\User\WinCMD.ini"
  WriteRegStr HKCU "Software\Ghisler\Total Commander" "FtpIniName" "$INSTDIR\User\Wcx_ftp.ini"
  WriteRegStr HKCU "Software\Ghisler\Total Commander" "InstallDir" "$INSTDIR"

  ; 版本信息文件（TCCEE 9.3 安装器原有格式，供卸载/检测使用）
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "TCVersion" "11.58"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "TCHexVersion" "0x0b3a0100"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "TCCEEVersion" "20270101"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "TCCEEHexVersion" "0x20270101"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "VersionType" "x64"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "InstallDir" "$LOCALAPPDATA\TotalCMD64"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "InstFlag1" "17768207"
  WriteINIStr "$INSTDIR\TCCEE.ini" "Install" "InstFlag2" "1376767"
SectionEnd

; ---------------- Cascadia Mono 等宽字体 ----------------
Section "安装 Cascadia Mono 等宽字体（文件列表默认字体）" SEC_FONT
  SetOutPath "$INSTDIR\Fonts"
  SetOverwrite on
  File "${PAYLOAD}\Fonts\CascadiaMono.ttf"
  File "${PAYLOAD}\Fonts\CascadiaMonoItalic.ttf"
  File "${PAYLOAD}\Fonts\OFL.txt"

  ; 用户级安装（无需管理员权限）：字体复制到 %LOCALAPPDATA%\Microsoft\Windows\Fonts，
  ; 写入 HKCU 字体注册项（Windows 10 1809 起支持），再广播 WM_FONTCHANGE 立即生效。
  ; 用户字体目录已存在同名字体时跳过，避免覆盖使用者自行安装的更新版本。
  CreateDirectory "$LOCALAPPDATA\Microsoft\Windows\Fonts"
  IfFileExists "$LOCALAPPDATA\Microsoft\Windows\Fonts\CascadiaMono.ttf" font_skip
  CopyFiles /SILENT "$INSTDIR\Fonts\CascadiaMono.ttf" "$LOCALAPPDATA\Microsoft\Windows\Fonts\"
  CopyFiles /SILENT "$INSTDIR\Fonts\CascadiaMonoItalic.ttf" "$LOCALAPPDATA\Microsoft\Windows\Fonts\"
  WriteRegStr HKCU "Software\Microsoft\Windows NT\CurrentVersion\Fonts" "Cascadia Mono (TrueType)" "$LOCALAPPDATA\Microsoft\Windows\Fonts\CascadiaMono.ttf"
  WriteRegStr HKCU "Software\Microsoft\Windows NT\CurrentVersion\Fonts" "Cascadia Mono Italic (TrueType)" "$LOCALAPPDATA\Microsoft\Windows\Fonts\CascadiaMonoItalic.ttf"
  System::Call 'gdi32::AddFontResourceExW(w "$LOCALAPPDATA\Microsoft\Windows\Fonts\CascadiaMono.ttf", i 0, p 0)'
  System::Call 'gdi32::AddFontResourceExW(w "$LOCALAPPDATA\Microsoft\Windows\Fonts\CascadiaMonoItalic.ttf", i 0, p 0)'
  SendMessage 65535 0x001D 0 0
  font_skip:
SectionEnd

; ---------------- 快捷方式 ----------------
Section "创建开始菜单快捷方式" SEC_STARTMENU
  CreateDirectory "$SMPROGRAMS\Total Commander x64"
  CreateShortCut "$SMPROGRAMS\Total Commander x64\Total Commander x64.lnk" "$INSTDIR\TotalCMD64.exe"
  CreateShortCut "$SMPROGRAMS\Total Commander x64\卸载 Total Commander x64.lnk" "$INSTDIR\TCUnin64.exe"
SectionEnd

Section /o "创建桌面快捷方式" SEC_DESKTOP
  CreateShortCut "$DESKTOP\Total Commander x64.lnk" "$INSTDIR\TotalCMD64.exe"
SectionEnd

LangString DESC_SEC_CORE ${LANG_SIMPCHINESE} "官方 Total Commander 11.58.1 x64 主程序、中文语言文件、精选插件与工具，以及集中式配置目录。"
LangString DESC_SEC_FONT ${LANG_SIMPCHINESE} "安装 Cascadia Mono 等宽字体（SIL OFL 1.1，官方 v2407.024）：用户级安装到字体目录并注册，无需管理员权限；文件列表默认字体即为此字体。"
LangString DESC_SEC_STARTMENU ${LANG_SIMPCHINESE} "在「开始菜单 → Total Commander x64」中创建程序与卸载快捷方式。"
LangString DESC_SEC_DESKTOP ${LANG_SIMPCHINESE} "在桌面创建 Total Commander x64 快捷方式。"
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_CORE} $(DESC_SEC_CORE)
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_FONT} $(DESC_SEC_FONT)
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_STARTMENU} $(DESC_SEC_STARTMENU)
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_DESKTOP} $(DESC_SEC_DESKTOP)
!insertmacro MUI_FUNCTION_DESCRIPTION_END
