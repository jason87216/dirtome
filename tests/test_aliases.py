"""TDD tests for the Chinese display alias pack (schema, OpenCC tw2sp, build, desktop parity)."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

from validator.aliases import (
    AliasPack,
    convert_zh_tw_to_zh_cn,
    load_aliases_from_dir,
)
from validator.builder import build_dist
from validator.cli import main as cli_main

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = REPO_ROOT / "rules" / "windows"
ALIASES_DIR = REPO_ROOT / "aliases"

# Exact 93 folders + 49 files (142 total) parity baseline from dirtome-desktop ChineseDisplayNameMapper.cs
DESKTOP_PARITY_FOLDERS: dict[str, tuple[str, str]] = {
    "Desktop": ("桌面", "桌面"),
    "Downloads": ("下載", "下载"),
    "Documents": ("文件", "文档"),
    "Pictures": ("圖片", "图片"),
    "Music": ("音樂", "音乐"),
    "Videos": ("影片", "视频"),
    "Favorites": ("我的最愛", "收藏夹"),
    "Links": ("連結", "链接"),
    "Contacts": ("聯絡人", "联系人"),
    "Saved Games": ("遊戲存檔", "保存的游戏"),
    "Searches": ("搜尋紀錄", "搜索记录"),
    "Users": ("使用者", "用户"),
    "Public": ("公用", "公用"),
    "Program Files": ("已安裝程式", "已安装程序"),
    "Program Files (x86)": ("已安裝程式（32 位元）", "已安装程序（32 位）"),
    "ProgramData": ("程式共用資料", "程序共享数据"),
    "AppData": ("軟體資料", "软件数据"),
    "Local": ("本機資料", "本地数据"),
    "LocalLow": ("本機資料（低權限）", "本地数据（低权限）"),
    "Roaming": ("漫遊設定", "漫游设置"),
    "Temp": ("暫存檔", "临时文件"),
    "Tmp": ("暫存檔", "临时文件"),
    "Cache": ("快取", "缓存"),
    "Caches": ("快取", "缓存"),
    "Logs": ("記錄檔", "日志"),
    "Log": ("記錄檔", "日志"),
    "Config": ("組態", "配置"),
    "Configs": ("組態", "配置"),
    "Settings": ("設定", "设置"),
    "Backup": ("備份", "备份"),
    "Backups": ("備份", "备份"),
    "Archive": ("封存", "归档"),
    "Archives": ("封存", "归档"),
    "Trash": ("垃圾桶", "废纸篓"),
    "Notes": ("筆記", "笔记"),
    "Projects": ("專案", "项目"),
    "Work": ("工作", "工作"),
    "Personal": ("個人", "个人"),
    "Assets": ("素材", "素材"),
    "Images": ("圖片素材", "图片素材"),
    "Icons": ("圖示", "图标"),
    "Fonts": ("字型", "字体"),
    "Themes": ("佈景主題", "主题"),
    "Plugins": ("外掛程式", "插件"),
    "Extensions": ("擴充功能", "扩展"),
    "Templates": ("範本", "模板"),
    "Resources": ("資源", "资源"),
    "Scripts": ("腳本", "脚本"),
    "Tools": ("工具", "工具"),
    "Docs": ("說明文件", "说明文档"),
    "Documentation": ("說明文件", "说明文档"),
    "Src": ("原始碼", "源代码"),
    "Source": ("原始碼", "源代码"),
    "Tests": ("測試", "测试"),
    "Test": ("測試", "测试"),
    "Build": ("建置產物", "构建产物"),
    "Dist": ("發佈成品", "发布成品"),
    "Output": ("輸出", "输出"),
    "Out": ("輸出", "输出"),
    "Bin": ("執行檔", "可执行文件"),
    "Obj": ("建置中繼檔", "构建中间文件"),
    "Lib": ("函式庫", "函数库"),
    "Libs": ("函式庫", "函数库"),
    "Packages": ("套件", "软件包"),
    "Modules": ("模組", "模块"),
    "Saves": ("存檔", "存档"),
    "Screenshots": ("螢幕截圖", "屏幕截图"),
    "Recordings": ("錄製內容", "录制内容"),
    "Mods": ("遊戲模組", "游戏模组"),
    "Uploads": ("上傳內容", "上传内容"),
    "Shared": ("共用", "共享"),
    "Common": ("通用", "通用"),
    "Data": ("資料", "数据"),
    "Database": ("資料庫", "数据库"),
    "Media": ("媒體", "媒体"),
    "Audio": ("音訊", "音频"),
    "Video": ("視訊", "视频素材"),
    "Photos": ("相片", "照片"),
    "Wallpapers": ("桌布", "壁纸"),
    "Drivers": ("驅動程式", "驱动程序"),
    "Updates": ("更新檔", "更新文件"),
    "Installers": ("安裝檔", "安装包"),
    "Portable": ("免安裝程式", "便携程序"),
    "CrashDumps": ("當機傾印檔", "崩溃转储"),
    "Reports": ("報告", "报告"),
    "Profiles": ("設定檔", "配置档案"),
    "Sessions": ("工作階段", "会话"),
    "Cookies": ("網站 Cookie", "网站 Cookie"),
    "Bookmarks": ("書籤", "书签"),
    "History": ("歷史紀錄", "历史记录"),
    "Start Menu": ("開始功能表", "开始菜单"),
    "Startup": ("開機啟動", "开机启动"),
    "SendTo": ("傳送到選單", "发送到菜单"),
}

DESKTOP_PARITY_FILES: dict[str, tuple[str, str]] = {
    "README.md": ("讀我說明.md", "自述说明.md"),
    "README.txt": ("讀我說明.txt", "自述说明.txt"),
    "README": ("讀我說明", "自述说明"),
    "LICENSE": ("授權條款", "许可证"),
    "LICENSE.txt": ("授權條款.txt", "许可证.txt"),
    "LICENSE.md": ("授權條款.md", "许可证.md"),
    "CHANGELOG.md": ("更新紀錄.md", "更新日志.md"),
    "CONTRIBUTING.md": ("貢獻指南.md", "贡献指南.md"),
    "CODE_OF_CONDUCT.md": ("行為準則.md", "行为准则.md"),
    "SECURITY.md": ("安全政策.md", "安全政策.md"),
    "NOTICE": ("法律聲明", "法律声明"),
    "AUTHORS": ("作者名單", "作者名单"),
    "TODO.md": ("待辦事項.md", "待办事项.md"),
    "PLAN.md": ("規劃文件.md", "规划文档.md"),
    "HANDOFF.md": ("交接文件.md", "交接文档.md"),
    "AGENTS.md": ("AI 代理規則.md", "AI 代理规则.md"),
    "CLAUDE.md": ("Claude 指示.md", "Claude 指示.md"),
    "SKILL.md": ("AI 技能說明.md", "AI 技能说明.md"),
    "desktop.ini": ("資料夾外觀設定.ini", "文件夹外观设置.ini"),
    "thumbs.db": ("縮圖快取.db", "缩略图缓存.db"),
    ".DS_Store": ("Mac 資料夾顯示設定", "Mac 文件夹显示设置"),
    ".gitignore": ("Git 忽略清單", "Git 忽略列表"),
    ".gitattributes": ("Git 檔案屬性設定", "Git 文件属性设置"),
    ".editorconfig": ("編輯器格式設定", "编辑器格式设置"),
    ".env": ("環境變數設定", "环境变量配置"),
    ".env.local": ("本機環境變數設定", "本地环境变量配置"),
    ".env.example": ("環境變數範例", "环境变量示例"),
    "settings.json": ("程式設定.json", "程序设置.json"),
    "config.json": ("組態設定.json", "配置文件.json"),
    "manifest.json": ("資訊清單.json", "清单文件.json"),
    "package.json": ("套件設定.json", "包配置.json"),
    "package-lock.json": ("套件版本鎖定.json", "包版本锁定.json"),
    "pnpm-lock.yaml": ("pnpm 版本鎖定.yaml", "pnpm 版本锁定.yaml"),
    "yarn.lock": ("Yarn 版本鎖定.lock", "Yarn 版本锁定.lock"),
    "tsconfig.json": ("TypeScript 設定.json", "TypeScript 配置.json"),
    "Dockerfile": ("容器建置檔", "容器构建文件"),
    "docker-compose.yml": ("容器組合設定.yml", "容器编排配置.yml"),
    "docker-compose.yaml": ("容器組合設定.yaml", "容器编排配置.yaml"),
    "Makefile": ("建置腳本", "构建脚本"),
    "CMakeLists.txt": ("CMake 建置設定.txt", "CMake 构建配置.txt"),
    "requirements.txt": ("Python 套件清單.txt", "Python 依赖列表.txt"),
    "pyproject.toml": ("Python 專案設定.toml", "Python 项目配置.toml"),
    "Cargo.toml": ("Rust 專案設定.toml", "Rust 项目配置.toml"),
    "go.mod": ("Go 模組設定.mod", "Go 模块配置.mod"),
    "index.html": ("首頁網頁.html", "首页网页.html"),
    "robots.txt": ("搜尋爬蟲規則.txt", "搜索爬虫规则.txt"),
    "favicon.ico": ("網站小圖示.ico", "网站图标.ico"),
    "setup.exe": ("安裝程式.exe", "安装程序.exe"),
    "uninstall.exe": ("解除安裝程式.exe", "卸载程序.exe"),
}


def test_alias_schema_rejects_invalid_entries(tmp_path: Path) -> None:
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text(
        """schema: 1
folders:
  "bad/slash":
    zh-TW: "斜線資料夾"
  "bad*glob":
    zh-TW: "星號資料夾"
  "EnglishOnly":
    zh-TW: "No Chinese Here"
  "SameName":
    zh-TW: "SameName"
  "Cache":
    zh-TW: "快取"
  "cache":
    zh-TW: "重複快取"
files:
  "README.md":
    zh-TW: "少了副檔名"
  "bad.txt":
    zh-TW: "rm -rf 快取.txt"
""",
        encoding="utf-8",
    )
    pack, errors = load_aliases_from_dir(tmp_path)
    assert isinstance(pack, AliasPack)
    assert len(errors) >= 7
    joined = "\n".join(errors)
    assert "bad/slash" in joined
    assert "bad*glob" in joined
    assert "EnglishOnly" in joined
    assert "SameName" in joined
    assert "duplicate" in joined.lower()
    assert "README.md" in joined
    assert "bad.txt" in joined


def test_opencc_tw2sp_and_glossary_conversion() -> None:
    glossary = {
        "記錄檔": "日志",
        "預設": "默认",
        "專案": "项目",
        "函式庫": "函数库",
        "解除安裝程式": "卸载程序",
    }
    assert convert_zh_tw_to_zh_cn("資料夾快取", glossary) == "文件夹缓存"
    assert convert_zh_tw_to_zh_cn("專案記錄檔", glossary) == "项目日志"
    assert convert_zh_tw_to_zh_cn("預設函式庫", glossary) == "默认函数库"
    assert convert_zh_tw_to_zh_cn("解除安裝程式.exe", glossary) == "卸载程序.exe"


def test_real_aliases_dir_valid_and_desktop_parity(tmp_path: Path) -> None:
    assert ALIASES_DIR.is_dir(), "aliases/ directory must exist"
    pack, errors = load_aliases_from_dir(ALIASES_DIR)
    assert errors == [], f"alias validation errors: {errors[:10]}"
    assert len(pack.folders) + len(pack.files) >= 500

    # Build both rule packs and alias packs deterministically
    manifest_path, bundles = build_dist(
        RULES_DIR, tmp_path / "run1", revision=8, aliases_dir=ALIASES_DIR
    )
    _, bundles_2 = build_dist(
        RULES_DIR, tmp_path / "run2", revision=8, aliases_dir=ALIASES_DIR
    )

    assert len(bundles) == 4
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert len(manifest["artifacts"]) == 4

    # Every artifact MUST keep platform/locale/file/gzip_bytes/raw_bytes/sha256
    # so existing dirtome-desktop RuleBundleUpdater.cs skips alias entries cleanly.
    by_file = {a["file"]: a for a in manifest["artifacts"]}
    assert "aliases.zh-TW.v1.json.gz" in by_file
    assert "aliases.zh-CN.v1.json.gz" in by_file

    for b1, b2, art in zip(bundles, bundles_2, manifest["artifacts"]):
        raw_gz_1 = b1.read_bytes()
        raw_gz_2 = b2.read_bytes()
        assert raw_gz_1 == raw_gz_2
        assert len(raw_gz_1) == art["gzip_bytes"]
        assert hashlib.sha256(raw_gz_1).hexdigest() == art["sha256"]
        assert isinstance(art["platform"], str)
        assert isinstance(art["locale"], str)
        assert isinstance(art["file"], str)

    # Verify alias bundle structure and 100% parity with dirtome-desktop ChineseDisplayNameMapper.cs
    alias_docs: dict[str, dict] = {}
    for loc in ("zh-TW", "zh-CN"):
        art = by_file[f"aliases.{loc}.v1.json.gz"]
        assert art["kind"] == "aliases"
        assert art["platform"] == "common"
        assert art["locale"] == loc
        p = tmp_path / "run1" / art["file"]
        raw = gzip.decompress(p.read_bytes())
        assert len(raw) == art["raw_bytes"]
        doc = json.loads(raw.decode("utf-8"))
        assert doc["schema"] == 1
        assert doc["kind"] == "aliases"
        assert doc["revision"] == 8
        assert doc["locale"] == loc
        assert isinstance(doc["folders"], dict)
        assert isinstance(doc["files"], dict)
        alias_docs[loc] = doc

    tw_folders = {k.casefold(): v for k, v in alias_docs["zh-TW"]["folders"].items()}
    cn_folders = {k.casefold(): v for k, v in alias_docs["zh-CN"]["folders"].items()}
    for raw_name, (exp_tw, exp_cn) in DESKTOP_PARITY_FOLDERS.items():
        assert tw_folders.get(raw_name.casefold()) == exp_tw, f"zh-TW folder mismatch: {raw_name}"
        assert cn_folders.get(raw_name.casefold()) == exp_cn, f"zh-CN folder mismatch: {raw_name}"

    tw_files = {k.casefold(): v for k, v in alias_docs["zh-TW"]["files"].items()}
    cn_files = {k.casefold(): v for k, v in alias_docs["zh-CN"]["files"].items()}
    for raw_name, (exp_tw, exp_cn) in DESKTOP_PARITY_FILES.items():
        assert tw_files.get(raw_name.casefold()) == exp_tw, f"zh-TW file mismatch: {raw_name}"
        assert cn_files.get(raw_name.casefold()) == exp_cn, f"zh-CN file mismatch: {raw_name}"


def test_cli_validate_aliases_and_build_with_aliases(tmp_path: Path) -> None:
    rc = cli_main(["validate-aliases", "--aliases-dir", str(ALIASES_DIR)])
    assert rc == 0

    out_dir = tmp_path / "dist"
    rc_build = cli_main(
        [
            "build",
            "--rules-dir",
            str(RULES_DIR),
            "--aliases-dir",
            str(ALIASES_DIR),
            "--out-dir",
            str(out_dir),
            "--revision",
            "9",
        ]
    )
    assert rc_build == 0
    assert (out_dir / "aliases.zh-TW.v1.json.gz").is_file()
    assert (out_dir / "aliases.zh-CN.v1.json.gz").is_file()
    assert (out_dir / "rules.windows.zh-TW.v1.json.gz").is_file()
    assert (out_dir / "rules.windows.en.v1.json.gz").is_file()


def test_alias_hardening_duplicate_yaml_keys_bidi_nulls_and_ascii(tmp_path: Path) -> None:
    # 1. Exact duplicate YAML key in the same file must be rejected
    dup_dir = tmp_path / "dup"
    dup_dir.mkdir()
    (dup_dir / "dup.yaml").write_text(
        'schema: 1\nfolders:\n  "Cache": "快取"\n  "Cache": "另一個快取"\n',
        encoding="utf-8",
    )
    _, errs = load_aliases_from_dir(dup_dir)
    assert any("duplicate YAML key" in e for e in errs), errs

    # 2. Control chars, bidi spoofing chars, schema: true, explicit null, mixed keys, non-ASCII keys
    bad_dir = tmp_path / "hardening"
    bad_dir.mkdir()
    (bad_dir / "bad.yaml").write_text(
        'schema: true\n123: "int-key"\nextra_key: "str-key"\nfolders: null\nfiles:\n'
        '  "demo.ß": "範本.ss"\n'
        '  "bidi.txt": "假名\\u202etxt.exe"\n'
        '  "nl.txt": "第一行\\n第二行.txt"\n'
        '  "nullcn.txt":\n    zh-TW: "測試.txt"\n    zh-CN: null\n',
        encoding="utf-8",
    )
    _, errs = load_aliases_from_dir(bad_dir)
    joined = "\n".join(errs)
    assert "integer 1" in joined
    assert "unknown top-level keys" in joined
    assert "'folders' must be a mapping" in joined
    assert "ASCII" in joined
    assert "bidirectional" in joined
    assert "nl.txt" in joined
    assert "nullcn.txt" in joined

    # 3. Empty alias pack (0 folders and 0 files) must be rejected
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    (empty_dir / "empty.yaml").write_text("schema: 1\nfolders: {}\nfiles: {}\n", encoding="utf-8")
    _, errs = load_aliases_from_dir(empty_dir)
    assert any("no folder or file entries" in e for e in errs), errs


def test_glossary_protects_compound_words() -> None:
    pack, errors = load_aliases_from_dir(ALIASES_DIR)
    assert errors == []
    assert convert_zh_tw_to_zh_cn("歸檔", pack.glossary) == "归档"
    assert convert_zh_tw_to_zh_cn("暫存檔案", pack.glossary) == "临时文件"
    assert convert_zh_tw_to_zh_cn("安裝檔案", pack.glossary) == "安装文件"
    assert convert_zh_tw_to_zh_cn("位元組", pack.glossary) == "字节"
    assert convert_zh_tw_to_zh_cn("登入憑證", pack.glossary) == "登录凭据"


def test_cli_missing_opencc_handling_and_default_build(tmp_path: Path, monkeypatch) -> None:
    # Default build from repo root auto-includes aliases/
    monkeypatch.chdir(REPO_ROOT)
    out_auto = tmp_path / "auto"
    assert cli_main(["build", "--out-dir", str(out_auto), "--revision", "10"]) == 0
    assert (out_auto / "aliases.zh-TW.v1.json.gz").is_file()
    assert (out_auto / "aliases.zh-CN.v1.json.gz").is_file()

    # Simulate missing OpenCC
    import validator.aliases as aliases_mod

    def _raise_missing():
        raise ImportError("simulated missing opencc")

    monkeypatch.setattr(aliases_mod, "_get_tw2sp_converter", _raise_missing)
    # validate-aliases returns exit code 1 cleanly without crashing
    assert cli_main(["validate-aliases", "--aliases-dir", str(ALIASES_DIR)]) == 1
    # Explicit --aliases-dir fails cleanly
    assert (
        cli_main(
            [
                "build",
                "--aliases-dir",
                str(ALIASES_DIR),
                "--out-dir",
                str(tmp_path / "fail"),
                "--revision",
                "10",
            ]
        )
        == 1
    )
    # Default build without --aliases-dir gracefully builds rule packs only (PyYAML-only CI fallback)
    out_fallback = tmp_path / "fallback"
    assert cli_main(["build", "--out-dir", str(out_fallback), "--revision", "10"]) == 0
    assert (out_fallback / "rules.windows.zh-TW.v1.json.gz").is_file()
    assert not (out_fallback / "aliases.zh-CN.v1.json.gz").exists()
