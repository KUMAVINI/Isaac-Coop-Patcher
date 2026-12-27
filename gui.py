import os
import re
import subprocess
import winreg
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                               QLabel, QPushButton, QFileDialog, QMessageBox, QLineEdit)

CORE = Path(__file__).with_name("core.exe")
SILVER = Path("mods/isaac_coop_silver/main.lua")
MOD = Path("mods/coop_enhanced_3711103859/CoopEnhanced/CoopTreasure/main.lua")


def steam_roots():
    for hive, key, value in [
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Valve\Steam", "InstallPath")
    ]:
        try:
            with winreg.OpenKey(hive, key) as handle:
                yield Path(winreg.QueryValueEx(handle, value)[0])
        except OSError:
            pass
    yield Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam"


def fields(file, key):
    try:
        text = file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return []
    return [v.replace("\\\\", "\\") for v in re.findall(rf'"{key}"\s+"([^"]+)"', text, re.I)]


def find_game(roots):
    for root in dict.fromkeys(roots):
        libraries = fields(root / "steamapps/libraryfolders.vdf", "path")
        for library in [root, *map(Path, libraries)]:
            apps = library / "steamapps"
            dirs = fields(apps / "appmanifest_250900.acf", "installdir")
            for folder in dirs + ["The Binding of Isaac Rebirth"]:
                exe = apps / "common" / folder / "isaac-ng.exe"
                if exe.is_file():
                    return exe


def core(action, exe):
    result = subprocess.run([CORE, action, exe], capture_output=True, encoding="utf-8",
                            errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise OSError(result.stdout.strip() or result.stderr.strip() or "패처를 실행하지 못했습니다.")
    return result.stdout.strip()


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Isaac Coop")
        self.setWindowIcon(QIcon(str(Path(__file__).with_name("assets") / "icon.ico")))
        self.setMinimumWidth(530)
        self.setStyleSheet("""
            QWidget {background:#171a24; color:#f4f5fb; font:10pt 'Malgun Gothic'}
            QLabel#title {font: bold 23pt 'Segoe UI'}
            QLabel#muted {color:#b9bfd1}
            QLabel#state {font-weight:bold;color:#80dfce}
            QLineEdit, QPushButton {background:#292e40;border:1px solid #394057;
                border-radius:8px;padding:10px}
            QPushButton {font-weight:bold;padding:10px 17px}
            QPushButton:hover {background:#394057}
            QPushButton#apply {background:#81e1ce;color:#102823}
            QPushButton#apply:hover {background:#a2f4e5}
            QPushButton:disabled, QPushButton#apply:disabled {background:#242838;color:#9198ad}
            QPushButton:focus {border:2px solid white}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 25)
        layout.setSpacing(13)
        header = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(self.windowIcon().pixmap(44))
        header.addWidget(logo)
        header.addWidget(QLabel("Isaac Coop", objectName="title"), 1)
        layout.addLayout(header)
        layout.addWidget(QLabel("두 PC의 모드와 설정을 맞춘 뒤 친구 전용 로비에서 사용하세요.", objectName="muted"))
        layout.addSpacing(6)
        self.location = QLineEdit(readOnly=True, placeholderText="isaac-ng.exe를 직접 선택하세요.")
        self.location.setAccessibleName("게임 경로")
        row = QHBoxLayout()
        row.addWidget(self.location)
        browse = QPushButton("찾아보기")
        browse.clicked.connect(self.browse)
        row.addWidget(browse)
        layout.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(QLabel("전체 패치 상태"), 1)
        self.state = QLabel(objectName="state")
        row.addWidget(self.state)
        layout.addLayout(row)
        self.info = QLabel(objectName="muted", wordWrap=True)
        layout.addWidget(self.info)
        row = QHBoxLayout()
        self.restore = QPushButton("백업 복원")
        self.apply = QPushButton("전체 패치", objectName="apply")
        self.restore.clicked.connect(lambda: self.execute("restore"))
        self.apply.clicked.connect(lambda: self.execute("apply"))
        row.addWidget(self.restore)
        row.addWidget(self.apply, 2)
        layout.addLayout(row)
        self.refresh(find_game(steam_roots()))

    def browse(self):
        file, _ = QFileDialog.getOpenFileName(self, "게임 실행 파일 선택", self.location.text(), "Isaac (isaac-ng.exe)")
        if file:
            self.refresh(Path(file))

    def refresh(self, exe):
        self.exe = exe
        self.location.setText(str(exe) if exe else "")
        self.location.setToolTip(self.location.text())
        self.apply.setEnabled(False)
        self.restore.setEnabled(False)
        self.state.setText("—")
        if not exe:
            self.info.setText("Steam에서 아이작을 찾지 못했습니다.")
            return
        self.restore.setEnabled((exe.parent / SILVER).is_file() or any(
            Path(str(p) + ".isaaccoop.orig").is_file() for p in (exe, exe.parent / MOD)))
        try:
            state = core("check", exe)
        except OSError as err:
            self.info.setText(str(err))
            return
        self.state.setText(state)
        self.apply.setEnabled(state == "패치 필요")
        if self.apply.isEnabled():
            self.info.setText("게임을 종료한 뒤 두 PC 모두 전체 패치를 적용하세요.")
        elif (exe.parent / SILVER).is_file():
            self.info.setText("양쪽 PC에서 Isaac Coop Silver Room 모드가 켜져 있는지 확인하세요.")
        else:
            self.info.setText("온라인 패치 적용 완료 · Co-op Enhanced 미설치")

    def execute(self, action):
        if action == "restore" and QMessageBox.question(self, "백업 복원", "패치 전 파일로 복원할까요?") != QMessageBox.Yes:
            return
        try:
            QMessageBox.information(self, "Isaac Coop", core(action, self.exe))
        except OSError as err:
            QMessageBox.warning(self, "작업 중단", str(err) + "\n패치 상태를 확인하세요.")
        self.refresh(self.exe)


if __name__ == "__main__":
    app = QApplication([])
    window = Window()
    window.show()
    app.exec()
