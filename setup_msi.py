"""
Збірка Windows MSI інсталера.

Використання:
    python setup_msi.py bdist_msi

Результат: dist/SaveIndia-1.0.0-win64.msi
"""
import sys
from cx_Freeze import setup, Executable

# pygame потребує всю папку з ресурсами
build_exe_options = {
    "packages": ["pygame", "src"],
    "include_files": [
        ("objekts/", "objekts/"),
        ("musik/", "musik/"),
        ("src/", "src/"),
    ],
    "excludes": ["tkinter", "unittest", "test", "pydoc_data"],
    "optimize": 2,
}

bdist_msi_options = {
    "upgrade_code": "{8B7E4A2C-3D9F-4F8B-A7F1-2D1C3B5A6E9F}",
    "add_to_path": False,
    "initial_target_dir": r"[ProgramFiles64Folder]\SaveIndia",
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="SaveIndia",
    version="1.0.0",
    description="Save India — аркадна гра на pygame",
    author="Vadim",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": bdist_msi_options,
    },
    executables=[
        Executable(
            "main.py",
            base=base,
            target_name="SaveIndia.exe",
            shortcut_name="Save India",
            shortcut_dir="DesktopFolder",
        )
    ],
)
