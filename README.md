# TCCEE — Total Commander 中文增强版（第三方整合包）

> **项目主页**：<https://github.com/xylinkun/TCCEE>
> 署名：中县百姓作品 · 在「飞扬时空 TCCEE 9.3」基础上改进 · 主程序为 Ghisler 官方 Total Commander（未做二进制修改）

基于官方 Total Commander 的**开箱即用中文美化整合包**：装完即是扁平化界面、
中文菜单、精选插件与工具，全部配置集中在一个目录，方便备份、迁移与自定义。

## 整合内容

| 项目 | 版本 |
| --- | --- |
| 官方主程序 | Total Commander **11.58.1** x64（全部官方组件随官方更新） |
| 中文 | 官方 11.58.1 简体中文语言；TCCEE 定制中文菜单（含新增命令） |
| 图标 | 扁平图标库 `wcmiconFlat.dll` 默认启用；`User\Icons\Win11Icons.dll` 提供 128 个 Win11 常用图标；`User\Icons\*.ico` 为 Windows 终端（wt）与 PWSH / PowerShell / CMD 的程序自带图标 |
| 字体 | Cascadia Mono 官方 v2407.024（Regular + Italic，SIL OFL 1.1）：随包安装到用户字体目录，文件列表默认采用该等宽字体 |
| 内置工具 | Everything 1.5.0.1427b、Notepad4 v26.12 r6496（含 matepath，中文界面）、MyHash64、Swoff，按软件分目录存放于 `User\Tools\` |
| 查看插件 | TCSumatraPDF 1.23.0.0 + SumatraPDF 3.6.1、Imagine、uLister、AKFont 2.8.1、ICLView、IniEd 2.0 等 |
| 编辑器选择 | F4Menu 0.59：F4/Alt+F3 弹出菜单，默认 Notepad4（文本）/ SumatraPDF（PDF/EPUB） |
| 压缩 | Total7Zip（内置 7-Zip 26.07）、ISO、DiskDir、TotalRSZ、RAR 7.23 |
| 内容/文件系统 | Exif 2.8、ShellDetails、FileDiz、CDocProp、SFTP 3.10 |

完整组件清单与选型依据见 [`docs/兼容性矩阵.md`](docs/兼容性矩阵.md)。

## 安装

1. 从 [Releases](https://github.com/xylinkun/TCCEE/releases) 下载
   `TCCEE_x64_日期(11.58).exe`（版本号为 8 位构建日期，如 `20270101`；
   GitHub 会把 Release 附件名里的括号替换为 `.`，即下载到的文件名为
   `TCCEE_x64_20270101.11.58.exe`）。
2. 双击运行，默认安装到 `%LOCALAPPDATA%\TotalCMD64`（可修改），可选开始菜单/桌面快捷方式。
3. 完成页可直接启动 Total Commander、查看配置说明或打开项目主页。

升级安装不会覆盖 `User\` 中已有的配置；历史记录、FTP 站点等运行时数据由
Total Commander 首次使用时自行生成，安装包不预置任何使用数据。

安装目录另含 `Fonts\`（Cascadia Mono 字体文件与 `OFL.txt` 许可证）：安装包以用户级方式
把该字体安装到 `%LOCALAPPDATA%\Microsoft\Windows\Fonts` 并注册，无需管理员权限。

## 配置集中化

安装程序把注册表 `HKCU\Software\Ghisler\Total Commander\IniFileName` 指向
`安装目录\User\WinCMD.ini`（TC 读取主配置时该注册表值的优先级高于程序目录），
因此**安装目录根下没有任何配置文件**，所有可修改配置集中在：

```
安装目录\User\
├─ WinCMD.ini        主配置（界面/插件注册；默认图标库=扁平 wcmiconFlat.dll；文件列表字体 Cascadia Mono 11）
├─ usercmd.ini       自定义命令（含随包命令 em_notepad4：Notepad4 文本编辑器；另有注释示例）
├─ User.ini          目录菜单、开始菜单、默认面板与锁定标签（RedirectSection 目标；
│                    左：家目录/Desktop/Documents 三个锁定标签，右：Downloads 锁定标签）
├─ TCIgnore.ini      忽略列表
├─ 一键切换TC接管资源管理器.bat
│                    可选工具：管理员运行，切换文件夹默认打开方式 / 恢复系统默认
├─ 一键启用本配置.bat
│                    还原/移植配置后双击：把注册表配置入口指向本目录并启动 TC（无需管理员）
├─ Bars\             工具栏（默认工具栏含「编辑自定义命令」按钮，记事本按钮为自带 Notepad4，
│                    默认不显示 FTP 连接与「比较文件内容」；「复制路径」左侧有分隔线、右侧紧邻「复制名称」；
│                    压缩/解压与选择/比较文件按钮在竖直工具栏；Shell 工具栏提供
│                    PWSH / PowerShell / CMD，CMD 为 TC 内置命令 cm_ExecuteDOS，均用程序自带图标）
├─ Icons\            Win11Icons.dll：128 个 Windows 11 常用图标；另有 wt.ico、
│                    PowerShell_Core.ico、Windows_PowerShell.ico、cmd.ico（终端/Shell 程序图标）
├─ History\          操作历史（CommandLine / Directories / Search / Rename / Misc）
├─ Language\         中文定制 5 文件 + 英文菜单/命令库 + 官方 17 种语言（均含 TCCEE 菜单与命令库）
├─ Tools\            内置工具及其私有 ini（Everything / F4Menu / MyHash64 / Notepad4 / Swoff）
└─ Wincmd.key        授权文件（主配置 KeyPath=%COMMANDER_PATH%\User 指向本目录）
```

`usercmd.ini` 与主配置同目录（TC 要求）；FTP 配置文件 `Wcx_ftp.ini` 由注册表
`FtpIniName` 指向 `User\`，首次使用 FTP 时生成。主配置的 `LanguageIni=` /
`Mainmenu=` 以 `%COMMANDER_PATH%\User\Language\` 完整路径加载语言与菜单，
`KeyPath=` 指向 `User\Wincmd.key`，程序根目录无需 `Language` 目录与授权文件。
升级安装时 `User\`、`User\Language`、授权文件及各工具私有 ini 使用
`SetOverwrite off`，不会覆盖已有配置；工具程序随包更新。
详情见 [`docs/配置目录结构.md`](docs/配置目录结构.md)。

**备份与还原**：`User\` 就是配置的全部，复制这一个目录即完成备份。重装/换机后把
`User\` 放回安装目录（与 `TotalCMD64.exe` 同级）：用本安装包装的，安装程序已把注册表
`IniFileName` 指向 `安装目录\User\WinCMD.ini`，直接启动即可；只装官方 TC 或换了
位置/机器时，双击 `User\一键启用本配置.bat` 把注册表三项（`IniFileName` /
`FtpIniName` / `InstallDir`）指向该目录并启动 TC（只写 HKCU，无需管理员）。
配置内引用全部是 `%COMMANDER_PATH%` 相对路径，换盘符不用改任何文件。

## 仓库结构

```
config/          集中式配置源（唯一需要人工维护的配置目录）
  Bars/          工具栏 Default / Vertical / Sysapp / Conpanel / Shell / No
  Icons/         Win11Icons.dll、wt.ico、PowerShell_Core.ico、Windows_PowerShell.ico、cmd.ico
  Language/      中文定制文件 + 官方 17 种语言与英文菜单/命令库（安装到 User\Language\）
  History/       操作历史空区段模板（安装到 User\History\）
  Tools/         内置工具私有 ini（安装到 User\Tools\ 对应子目录）
  WinCMD.ini, usercmd.ini, User.ini, TCIgnore.ini, README.txt, 一键切换TC接管资源管理器.bat, 一键启用本配置.bat
src/
  TCCEE.nsi      NSIS 安装脚本
  assets/        向导品牌位图（沿用 TCCEE 原版）
  bars/          Default.bar / Vertical.bar 工具栏定稿母本（build_config.py 原样复制到 config/Bars/）
  icons/         icon_manifest.json、Win11Icons.rc、dllstub.c、generated/
scripts/
  build_icon_dll.py   从 Win11 系统资源提取图标并编译 DLL
  build_shell_icons.py 从官方程序导出终端/Shell 的 4 个 .ico（按需运行，结果已入库）
  build_config.py     生成集中式配置
  merge_menu.py       合并官方菜单新命令到定制菜单
  build_payload.py    组装打包内容
  sync_official.py    查询/下载官方 TC 最新版并解包
  build.py            一键重建全流程
  verify.py           构建校验（版本/路径/隐私/工具栏/图标数）
docs/            修改清单、配置目录结构、图标清单、兼容性矩阵、更新指南
vendor/          构建输入（官方 CAB 解包、工具/插件包、原配置副本）
payload/         打包内容工作树（脚本生成）
dist/            最终安装包
```

## 从源码构建

```bash
python scripts/sync_official.py --check     # 查询官方最新版
python scripts/sync_official.py --download  # 下载官方 TC 并解包到 vendor/official
python scripts/build.py                     # 图标 DLL → 配置 → 菜单合并 → payload → 安装包 → 校验
python scripts/verify.py                    # 独立校验现有 payload
```

构建依赖：Python 3.10+（`pefile`、`Pillow`）、MinGW（`windres`、`gcc`）、7-Zip、
NSIS 3.13、curl。首次全量重建需用 7-Zip 解开 TCCEE 9.3 原安装包，
完整步骤见 [`docs/更新指南.md`](docs/更新指南.md)。

## 许可

Total Commander 为 Ghisler Software GmbH 的共享软件；各插件与工具遵循其各自作者
的许可。本仓库维护整合脚本、配置与构建流程，不主张对上游二进制的权利。
