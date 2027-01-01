TCCEE 配置目录（唯一的用户配置入口）
================================
本目录集中存放所有可修改的 Total Commander 配置；升级/替换程序文件不会覆盖这里。
主配置由安装程序写入的注册表值 IniFileName 指向本目录的 WinCMD.ini
（HKCU\Software\Ghisler\Total Commander），因此安装目录根下不需要任何配置文件。

WinCMD.ini        主配置（含插件注册；默认图标库为扁平 wcmiconFlat.dll）
usercmd.ini       自定义命令（含随包 Notepad4 命令 em_notepad4 及注释示例）
User.ini          目录菜单、用户区段等（RedirectSection 目标）
Wcx_ftp.ini       FTP 连接设置（首次使用 FTP 时生成，注册表 FtpIniName 指向本目录）
TCIgnore.ini      忽略列表
一键切换TC接管资源管理器.bat
                  可选工具：以管理员身份运行时把文件夹默认打开方式切换为 TC，
                  或恢复系统默认；不随安装自动执行，需用户自行双击。
一键启用本配置.bat
                  还原/移植配置后双击：把注册表 IniFileName/FtpIniName/InstallDir
                  指向本目录（与安装程序写入的一致），并启动 TC；无需管理员。
History\          操作历史（仅含空区段文件，运行后由 TC 写入）
                  CommandLine.ini / Directories.ini / Search.ini /
                  Rename.ini / Misc.ini
Bars\             工具栏：Default / Vertical / Sysapp / Conpanel / Shell / No
                  （Shell = PWSH / PowerShell（wt 新标签页，wcmd_*.ini）+ CMD（cm_ExecuteDOS））
Icons\            Win11Icons.dll：128 个 Windows 11 常用图标，供自定义命令选用；
                  wt.ico / PowerShell_Core.ico / Windows_PowerShell.ico / cmd.ico：
                  Windows 终端与 PWSH / PowerShell / CMD 的程序图标（Shell 工具栏）
Language\         全部语言与菜单资源（73 个文件）：中文定制 Wcmd_chn.chm / .inc /
                  .lng / .mnu / .ini、英文 Wcmd_eng.ini 与 WCMD_ENG.mnu，
                  以及官方其余 17 种语言；详见 docs/配置目录结构.md
                  （主配置 LanguageIni / Mainmenu 用完整路径指向本目录）
Tools\            内置工具及其私有配置：Everything / F4Menu / MyHash64 /
                  Notepad4 / Swoff，引用统一使用 %COMMANDER_PATH%\User\Tools\
Wincmd.key        授权文件（主配置 KeyPath=%COMMANDER_PATH%\User 指向本目录）

留在程序目录的组件私有配置与资源：
  ..\TCMatch.ini / TCMatch.tbl、..\Plugins\*\*\*.ini、
  ..\wcmiconFlat.dll / wcmiconFlat.inc。
