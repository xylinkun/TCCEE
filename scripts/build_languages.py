# -*- coding: utf-8 -*-
"""为官方其余 17 种语言生成 TCCEE 菜单与公共命令库。

输入:
  vendor/official/LANGUAGE/WCMD_<LANG>.MNU   官方菜单（基线）
  config/Language/Wcmd_eng.ini               英文公共命令库（144 条命令实现基准）

输出:
  config/Language/WCMD_<LANG>.mnu            加入 TCCEE Tools 子菜单与 7-Zip 配置项
  config/Language/WCMD_<LANG>.ini            144 条命令（TCCEE 14 条本地化 + 2 条专名命令，
                                             其余英文标题）

说明:
  * 129 条基线命令的 menu= 标题沿用英语，避免臆造小语种的 Windows 系统工具译名；
    14 条 TCCEE 新增/改名命令、子菜单标题与 474 配置项按各语种逐一翻译；
    2 条终端命令（PWSH / PowerShell）为专有名称，各语种沿用同一标题；
    CMD 改用 TC 内置命令 cm_ExecuteDOS，Notepad4 命令 em_notepad4 定义在
    User\\usercmd.ini（用户自定义命令），均不再进入 wcmd_*.ini 命令库。
  * 非中文命令库（Wcmd_eng.ini 与 17 个 WCMD_<LANG>.ini）只含英文/对应语种文字，
    不得出现中文字符：注释、节名与未本地化字段以英文命令库（纯 ASCII）为唯一来源；
    Wcmd_chn.ini 保留中文注释与标题。
  * 命令库统一写成 UTF-16 LE（带 BOM），避免不同 Windows ANSI 代码页下乱码；
    .mnu 沿用官方各语言的原代码页（1250/1251/1252/949/65001）。
"""
import os
import re

# 中日韩统一表意文字、CJK 标点与全角符号（韩文音节等其它语种文字不在此列）
CJK_RE = re.compile("[\u2e80-\u9fff\uf900-\ufaff\u3000-\u303f\ufe30-\ufe4f\uff00-\uffef]")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LANG_DIR = os.path.join(ROOT, "config", "Language")
OFF_DIR = os.path.join(ROOT, "vendor", "official", "LANGUAGE")

# 语言代码 -> (MNU 代码页, 子菜单标题, 474 标题, 14 条 TCCEE 命令本地化标题)
# 命令顺序与 Wcmd_eng.ini 中 TCCEE 补充/改名命令一致。
CMDS = (
    "em_open_configfolder", "em_edit_usercmd", "em_edit_wincmd",
    "em_win_update", "em_win_storage", "em_win_defaultapps", "em_win_startup",
    "em_cmd_flushdns", "em_cmd_ipconfig", "em_cmd_netstat", "em_cmd_restart_explorer",
    "em_file_list", "em_file_unixpath", "em_file_wslpath",
)

# 只进入命令库、不进入「TCCEE Tools」子菜单的命令：Windows 终端入口
# （PWSH / PowerShell）。均为专有名称/程序简写，17 种语言沿用同一标题，无需逐一翻译，
# 故与上面的 CMDS 分开维护。CMD 用 TC 内置命令 cm_ExecuteDOS，不需要命令库定义。
EXTRA_CMDS = ("em_pwsh", "em_powershell")
EXTRA_TITLES = {
    "em_pwsh": "PWSH",
    "em_powershell": "PowerShell",
}

LANGS = {
    "CZ": (1250, "Nástroje TCCEE(&T)", "Konfigurace baliče 7-Zip", (
        "Otevřít složku konfigurace TC", "Upravit usercmd.ini", "Upravit wincmd.ini",
        "Aktualizace Windows", "Úložiště (Vyčištění disku)", "Výchozí aplikace",
        "Aplikace při spuštění", "Vymazat mezipaměť DNS", "Konfigurace sítě (ipconfig /all)",
        "Otevřené porty (netstat -ano)", "Restartovat Průzkumník (při zamrznutí plochy)",
        "Vytvořit seznam souborů v protějším panelu",
        "Kopírovat cestu s lomítky (C:/...)", "Kopírovat cestu WSL (/mnt/c/...)",
    )),
    "DAN": (1252, "TCCEE-værktøjer(&T)", "7-Zip-pakkerkonfiguration", (
        "Åbn TC-konfigurationsmappe", "Rediger usercmd.ini", "Rediger wincmd.ini",
        "Windows-opdatering", "Lagringssansning (Diskoprydning)", "Standardapps",
        "Startapps", "Ryd DNS-cache", "Netværkskonfiguration (ipconfig /all)",
        "Åbne porte (netstat -ano)", "Genstart Stifinder (hvis skrivebordet fryser)",
        "Opret filliste i modsat panel", "Kopiér sti med skråstreger (C:/...)",
        "Kopiér WSL-sti (/mnt/c/...)",
    )),
    "DEU": (1252, "TCCEE-Werkzeuge(&T)", "7-Zip-Packerkonfiguration", (
        "TC-Konfigurationsordner öffnen", "usercmd.ini bearbeiten", "wincmd.ini bearbeiten",
        "Windows-Update", "Speichersensor (Datenträgerbereinigung)", "Standard-Apps",
        "Start-Apps", "DNS-Cache leeren", "Netzwerkkonfiguration (ipconfig /all)",
        "Offene Ports (netstat -ano)", "Explorer neu starten (bei eingefrorenem Desktop)",
        "Dateiliste im gegenüberliegenden Fenster erstellen",
        "Pfad mit Schrägstrichen kopieren (C:/...)", "WSL-Pfad kopieren (/mnt/c/...)",
    )),
    "DUT": (1252, "TCCEE-hulpprogramma's(&T)", "7-Zip-packerconfiguratie", (
        "TC-configuratiemap openen", "usercmd.ini bewerken", "wincmd.ini bewerken",
        "Windows Update", "Opslagbeheer (Schijfopruiming)", "Standaard-apps",
        "Opstart-apps", "DNS-cache wissen", "Netwerkconfiguratie (ipconfig /all)",
        "Open poorten (netstat -ano)", "Verkenner herstarten (bij vastgelopen bureaublad)",
        "Bestandslijst in tegenoverliggend paneel maken",
        "Pad met schuine strepen kopiëren (C:/...)", "WSL-pad kopiëren (/mnt/c/...)",
    )),
    "ESP": (1252, "Herramientas TCCEE(&T)", "Configuración del empaquetador 7-Zip", (
        "Abrir carpeta de configuración de TC", "Editar usercmd.ini", "Editar wincmd.ini",
        "Actualización de Windows", "Sensor de almacenamiento (Limpieza de disco)",
        "Aplicaciones predeterminadas", "Aplicaciones de inicio", "Vaciar caché DNS",
        "Configuración de red (ipconfig /all)", "Puertos abiertos (netstat -ano)",
        "Reiniciar Explorador (si el escritorio se bloquea)",
        "Crear lista de archivos en el panel opuesto",
        "Copiar ruta con barras inclinadas (C:/...)", "Copiar ruta WSL (/mnt/c/...)",
    )),
    "FRA": (1252, "Outils TCCEE(&T)", "Configuration du packer 7-Zip", (
        "Ouvrir le dossier de configuration de TC", "Modifier usercmd.ini",
        "Modifier wincmd.ini", "Mise à jour Windows",
        "Senseur de stockage (Nettoyage de disque)", "Applications par défaut",
        "Applications au démarrage", "Vider le cache DNS",
        "Configuration réseau (ipconfig /all)", "Ports ouverts (netstat -ano)",
        "Redémarrer l'Explorateur (si le bureau se bloque)",
        "Créer la liste des fichiers dans le panneau opposé",
        "Copier le chemin avec slashs (C:/...)", "Copier le chemin WSL (/mnt/c/...)",
    )),
    "HUN": (1250, "TCCEE eszközök(&T)", "7-Zip csomagoló beállításai", (
        "TC konfigurációs mappa megnyitása", "usercmd.ini szerkesztése",
        "wincmd.ini szerkesztése", "Windows-frissítés",
        "Tárhelyérzékelés (Lemeztisztítás)", "Alapértelmezett alkalmazások",
        "Indítási alkalmazások", "DNS-gyorsítótár ürítése",
        "Hálózati konfiguráció (ipconfig /all)", "Nyitott portok (netstat -ano)",
        "Intéző újraindítása (ha az asztal megfagy)",
        "Fájllista létrehozása a másik panelen",
        "Útvonal másolása perjelekkel (C:/...)", "WSL-útvonal másolása (/mnt/c/...)",
    )),
    "ITA": (1252, "Strumenti TCCEE(&T)", "Configurazione del compressore 7-Zip", (
        "Apri cartella configurazione TC", "Modifica usercmd.ini", "Modifica wincmd.ini",
        "Aggiornamento Windows", "Rilevamento archiviazione (Pulizia disco)",
        "App predefinite", "App di avvio", "Svuota cache DNS",
        "Configurazione di rete (ipconfig /all)", "Porte aperte (netstat -ano)",
        "Riavvia Esplora file (se il desktop si blocca)",
        "Crea elenco file nel pannello opposto",
        "Copia percorso con barre (C:/...)", "Copia percorso WSL (/mnt/c/...)",
    )),
    "KOR": (949, "TCCEE 도구(&T)", "7-Zip 압축기 설정", (
        "TC 설정 폴더 열기", "usercmd.ini 편집", "wincmd.ini 편집",
        "Windows 업데이트", "저장소 인식 (디스크 정리)", "기본 앱", "시작 앱",
        "DNS 캐시 지우기", "네트워크 구성 (ipconfig /all)", "열린 포트 (netstat -ano)",
        "Explorer 다시 시작 (바탕화면 멈춤 시)", "반대 패널에 파일 목록 만들기",
        "슬래시 경로 복사 (C:/...)", "WSL 경로 복사 (/mnt/c/...)",
    )),
    "NOR": (1252, "TCCEE-verktøy(&T)", "7-Zip-pakkerkonfigurasjon", (
        "Åpne TC-konfigurasjonsmappe", "Rediger usercmd.ini", "Rediger wincmd.ini",
        "Windows-oppdatering", "Lagringssansning (Diskopprydding)", "Standardapper",
        "Oppstartsapper", "Tøm DNS-hurtiglager", "Nettverkskonfigurasjon (ipconfig /all)",
        "Åpne porter (netstat -ano)",
        "Start Utforsker på nytt (hvis skrivebordet fryser)",
        "Opprett filliste i motsatt panel", "Kopiér sti med skråstreker (C:/...)",
        "Kopiér WSL-sti (/mnt/c/...)",
    )),
    "POL": (1250, "Narzędzia TCCEE(&T)", "Konfiguracja pakietu 7-Zip", (
        "Otwórz folder konfiguracji TC", "Edytuj usercmd.ini", "Edytuj wincmd.ini",
        "Aktualizacja Windows", "Czujnik magazynowania (Oczyszczanie dysku)",
        "Aplikacje domyślne", "Aplikacje przy uruchamianiu",
        "Wyczyść pamięć podręczną DNS", "Konfiguracja sieci (ipconfig /all)",
        "Otwarte porty (netstat -ano)",
        "Uruchom ponownie Eksplorator (gdy pulpit zamarznie)",
        "Utwórz listę plików w przeciwległym panelu",
        "Kopiuj ścieżkę z ukośnikami (C:/...)", "Kopiuj ścieżkę WSL (/mnt/c/...)",
    )),
    "ROM": (65001, "Instrumente TCCEE(&T)", "Configurare pachet 7-Zip", (
        "Deschide folderul de configurare TC", "Editează usercmd.ini",
        "Editează wincmd.ini", "Actualizare Windows",
        "Senzor de stocare (Curățare disc)", "Aplicații implicite",
        "Aplicații la pornire", "Golește cache-ul DNS",
        "Configurație rețea (ipconfig /all)", "Porturi deschise (netstat -ano)",
        "Repornește Explorer (când desktopul se blochează)",
        "Creează lista de fișiere în panoul opus",
        "Copiază calea cu slashuri (C:/...)", "Copiază calea WSL (/mnt/c/...)",
    )),
    "RUS": (1251, "Инструменты TCCEE(&T)", "Настройка упаковщика 7-Zip", (
        "Открыть папку конфигурации TC", "Редактировать usercmd.ini",
        "Редактировать wincmd.ini", "Обновление Windows",
        "Контроль дискового пространства (Очистка диска)",
        "Приложения по умолчанию", "Автозагрузка приложений",
        "Очистить кэш DNS", "Настройки сети (ipconfig /all)",
        "Открытые порты (netstat -ano)",
        "Перезапустить Проводник (при зависании рабочего стола)",
        "Создать список файлов в противоположной панели",
        "Копировать путь с прямыми слешами (C:/...)",
        "Копировать путь WSL (/mnt/c/...)",
    )),
    "SK": (1250, "Nástroje TCCEE(&T)", "Konfigurácia baliča 7-Zip", (
        "Otvoriť priečinok konfigurácie TC", "Upraviť usercmd.ini", "Upraviť wincmd.ini",
        "Aktualizácia Windows", "Úložisko (Vyčistenie disku)",
        "Predvolené aplikácie", "Aplikácie pri spustení",
        "Vymazať vyrovnávaciu pamäť DNS", "Konfigurácia siete (ipconfig /all)",
        "Otvorené porty (netstat -ano)",
        "Reštartovať Prieskumník (pri zamrznutí plochy)",
        "Vytvoriť zoznam súborov v protiľahlom paneli",
        "Kopírovať cestu s lomítkami (C:/...)", "Kopírovať cestu WSL (/mnt/c/...)",
    )),
    "SVN": (1250, "Orodja TCCEE(&T)", "Konfiguracija pakirnika 7-Zip", (
        "Odpri mapo konfiguracije TC", "Uredi usercmd.ini", "Uredi wincmd.ini",
        "Posodobitev Windows", "Zaznavanje shrambe (Čiščenje diska)",
        "Privzete aplikacije", "Aplikacije ob zagonu", "Počisti predpomnilnik DNS",
        "Omrežna konfiguracija (ipconfig /all)", "Odprta vrata (netstat -ano)",
        "Znova zaženi Raziskovalca (če se namizje zamrzne)",
        "Ustvari seznam datotek v nasprotnem panelu",
        "Kopiraj pot s poševnimi črtami (C:/...)", "Kopiraj pot WSL (/mnt/c/...)",
    )),
    "SWE": (1252, "TCCEE-verktyg(&T)", "7-Zip-packerkonfiguration", (
        "Öppna TC-konfigurationsmapp", "Redigera usercmd.ini", "Redigera wincmd.ini",
        "Windows Update", "Lagringssensor (Diskrensning)", "Standardappar",
        "Startappar", "Rensa DNS-cache", "Nätverkskonfiguration (ipconfig /all)",
        "Öppna portar (netstat -ano)", "Starta om Utforskaren (om skrivbordet fryser)",
        "Skapa fillista i motstående panel",
        "Kopiera sökväg med snedstreck (C:/...)", "Kopiera WSL-sökväg (/mnt/c/...)",
    )),
    "UKR": (1251, "Інструменти TCCEE(&T)", "Налаштування пакувальника 7-Zip", (
        "Відкрити теку конфігурації TC", "Редагувати usercmd.ini",
        "Редагувати wincmd.ini", "Оновлення Windows",
        "Контроль дискового простору (Очищення диска)",
        "Програми за замовчуванням", "Програми при запуску", "Очистити кеш DNS",
        "Налаштування мережі (ipconfig /all)", "Відкриті порти (netstat -ano)",
        "Перезапустити Провідник (якщо робочий стіл завис)",
        "Створити список файлів у протилежній панелі",
        "Копіювати шлях із похилими рисками (C:/...)",
        "Копіювати шлях WSL (/mnt/c/...)",
    )),
}


def mnu_encode(text, cp):
    return text.encode("utf-8" if cp == 65001 else "cp%d" % cp)


def build_cmdlib(lang, titles):
    """从英文命令库生成本地化版本（UTF-16 LE BOM）。"""
    tr = dict(zip(CMDS, titles))
    tr.update(EXTRA_TITLES)
    src = open(os.path.join(LANG_DIR, "Wcmd_eng.ini"), encoding="gbk").read()
    assert not CJK_RE.search(src), "Wcmd_eng.ini 不应含中文字符"
    ini_name = "WCMD_%s.ini" % lang
    out, cur, hit = [], None, set()
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            cur = s[1:-1]
            out.append(line)
            continue
        if cur == "em_edittextcmd" and s.startswith("param="):
            # 目标文件随语种变化；param 字段中的环境变量须写成 %|VAR|（见 Wcmd_eng.ini 说明）
            out.append(r"param=%%|COMMANDER_PATH|\User\Language\%s" % ini_name)
            continue
        if s.startswith("menu=") and cur in tr:
            out.append("menu=" + tr[cur])
            hit.add(cur)
            continue
        out.append(line)
    assert hit == set(CMDS) | set(EXTRA_CMDS), (lang, (set(CMDS) | set(EXTRA_CMDS)) - hit)
    header = ("; ===== TCCEE public commands (%s) =====\r\n"
              "; %d TCCEE menu commands localized to this language; %d proper-name commands\r\n"
              "; (%s) keep their names;\r\n"
              "; remaining titles follow English.\r\n"
              "; cmd=/param=/button= definitions are identical to Wcmd_chn.ini.\r\n"
              % (lang, len(CMDS), len(EXTRA_CMDS), " / ".join(EXTRA_TITLES.values())))
    body = header + "\r\n".join(out) + "\r\n"
    bad = sorted(set(CJK_RE.findall(body)))
    assert not bad, (lang, "命令库不应含中文字符: %s" % "".join(bad))
    path = os.path.join(LANG_DIR, ini_name)
    open(path, "wb").write(b"\xff\xfe" + body.encode("utf-16-le"))
    return path


def build_menu(lang, cp, popup_title, zip_title, titles):
    """在官方菜单基线中插入 TCCEE Tools 子菜单与 474 配置项。"""
    enc = "utf-8" if cp == 65001 else "cp%d" % cp
    src = open(os.path.join(OFF_DIR, "WCMD_%s.MNU" % lang), encoding=enc).read()
    lines = src.splitlines()
    anchor = next((i for i, l in enumerate(lines)
                   if "cm_matchsrc" in l.lower() or l.strip().endswith(", 532")), None)
    assert anchor is not None, "Commands anchor missing: " + lang
    indent = lines[anchor][:len(lines[anchor]) - len(lines[anchor].lstrip())]
    sub = ['POPUP "%s"' % popup_title]
    for cid, text in zip(CMDS, titles):
        sub.append('  MENUITEM "%s", %s' % (text, cid))
        if cid in ("em_edit_wincmd", "em_win_startup", "em_cmd_restart_explorer"):
            sub.append("  MENUITEM SEPARATOR")
    sub.append("END_POPUP")
    lines[anchor + 1:anchor + 1] = [indent + ln for ln in sub]

    anchor = next((i for i, l in enumerate(lines)
                   if l.strip().endswith(", 580") or "cm_configsavesettings" in l.lower()), None)
    assert anchor is not None, "Configuration anchor missing: " + lang
    indent = lines[anchor][:len(lines[anchor]) - len(lines[anchor].lstrip())]
    lines[anchor + 1:anchor + 1] = [indent + 'MENUITEM "%s", 474' % zip_title]

    out = "\r\n".join(lines) + "\r\n"
    assert out.count("POPUP ") == out.count("END_POPUP"), "POPUP unbalanced: " + lang
    path = os.path.join(LANG_DIR, "WCMD_%s.mnu" % lang)
    open(path, "wb").write(mnu_encode(out, cp))
    return path


def main():
    assert len(LANGS) == 17
    for lang, (cp, popup_title, zip_title, titles) in sorted(LANGS.items()):
        assert len(titles) == len(CMDS), lang
        p1 = build_cmdlib(lang, titles)
        p2 = build_menu(lang, cp, popup_title, zip_title, titles)
        print("  %s: %s + %s" % (lang, os.path.basename(p1), os.path.basename(p2)))
    for f in os.listdir(LANG_DIR):
        ext = os.path.splitext(f)[1]
        assert ext == ext.lower(), "Language 目录扩展名应为小写: " + f
    print("生成 17 种语言的 TCCEE 命令库与菜单完成")


if __name__ == "__main__":
    main()
