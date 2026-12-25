# -*- coding: utf-8 -*-
"""独立弹窗：编辑设备名称/类型、管理已添加的外置协议。"""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)

import profiles
from model import GAMEPAD, HEADSET, KEYBOARD, MOUSE, TYPE_LABEL, UNKNOWN, Device
from ui.rows import clear_layout, scroll_list, setup_dialog

_KIND_ORDER = (MOUSE, KEYBOARD, HEADSET, GAMEPAD, UNKNOWN)


class DeviceEditDialog(QDialog):
    """修改单台设备的显示名与类型，或恢复默认。"""

    def __init__(self, device: Device, current_override: dict | None = None, parent=None):
        super().__init__(parent)
        self.device = device
        self._override = dict(current_override or {})
        self.action = ""  # "save" | "reset" | ""
        self.chosen_name = ""
        self.chosen_kind = ""

        self.setWindowTitle("编辑设备")
        setup_dialog(self, (340, 220))

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(12)

        title = QLabel("编辑设备")
        title.setObjectName("DiagTitle")
        root.addWidget(title)

        name_label = QLabel("显示名称")
        name_label.setObjectName("DiagStatus")
        root.addWidget(name_label)

        self.name_edit = QLineEdit(self._override.get("name") or device.name)
        self.name_edit.setPlaceholderText("输入自定义名称")
        self.name_edit.setFixedHeight(32)
        root.addWidget(self.name_edit)

        kind_label = QLabel("设备类型")
        kind_label.setObjectName("DiagStatus")
        root.addWidget(kind_label)

        self.kind_combo = QComboBox()
        self.kind_combo.setFixedHeight(32)
        for kind in _KIND_ORDER:
            self.kind_combo.addItem(TYPE_LABEL[kind], kind)
        target_kind = self._override.get("kind") or device.kind or UNKNOWN
        idx = self.kind_combo.findData(target_kind)
        if idx >= 0:
            self.kind_combo.setCurrentIndex(idx)
        root.addWidget(self.kind_combo)

        root.addStretch(1)

        bottom = QHBoxLayout()
        bottom.setSpacing(8)
        self.reset_btn = QPushButton("恢复默认")
        self.reset_btn.setObjectName("Link")
        self.reset_btn.setCursor(Qt.PointingHandCursor)
        self.reset_btn.setEnabled(bool(self._override))
        self.reset_btn.clicked.connect(self._on_reset)
        bottom.addWidget(self.reset_btn)
        bottom.addStretch(1)

        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("Link")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        bottom.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setObjectName("Primary")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setFixedHeight(32)
        save_btn.clicked.connect(self._on_save)
        bottom.addWidget(save_btn)
        root.addLayout(bottom)

    def _on_save(self) -> None:
        self.action = "save"
        self.chosen_name = self.name_edit.text().strip()
        self.chosen_kind = str(self.kind_combo.currentData() or UNKNOWN)
        self.accept()

    def _on_reset(self) -> None:
        self.action = "reset"
        self.accept()


class ExternalProfilesDialog(QDialog):
    """查看并删除「添加设备」写入的外置协议。"""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("已添加管理")
        setup_dialog(self, (420, 320))

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(12)

        title = QLabel("已添加的外置协议")
        title.setObjectName("DiagTitle")
        root.addWidget(title)

        self.scroll, self.list_lay = scroll_list(spacing=6)
        root.addWidget(self.scroll, 1)

        bottom = QHBoxLayout()
        bottom.addStretch(1)
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("Primary")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedHeight(30)
        close_btn.clicked.connect(self.accept)
        bottom.addWidget(close_btn)
        root.addLayout(bottom)

        self.reload()

    def reload(self) -> None:
        clear_layout(self.list_lay)
        items = profiles.list_external()
        if not items:
            empty = QLabel("还没有手动添加的外置协议")
            empty.setObjectName("DiagEmpty")
            empty.setAlignment(Qt.AlignCenter)
            self.list_lay.addStretch(1)
            self.list_lay.addWidget(empty)
            self.list_lay.addStretch(1)
            return

        for entry in items:
            row = QWidget()
            row.setObjectName("PickRow")
            lay = QHBoxLayout(row)
            lay.setContentsMargins(12, 8, 10, 8)
            lay.setSpacing(8)

            texts = QVBoxLayout()
            texts.setSpacing(2)
            name = QLabel(f"{entry['vendor']} · {entry['label']}")
            name.setObjectName("RowName")
            sub_parts = [entry["id"]]
            if entry["vid_pid"]:
                sub_parts.append(entry["vid_pid"])
            sub = QLabel("  ".join(sub_parts))
            sub.setObjectName("RowSub")
            texts.addWidget(name)
            texts.addWidget(sub)
            lay.addLayout(texts, 1)

            del_btn = QPushButton("删除")
            del_btn.setObjectName("Link")
            del_btn.setCursor(Qt.PointingHandCursor)
            pid = entry["id"]
            label = entry["label"]
            del_btn.clicked.connect(lambda _=False, p=pid, lb=label: self._delete(p, lb))
            lay.addWidget(del_btn, 0, Qt.AlignVCenter)

            self.list_lay.addWidget(row)
        self.list_lay.addStretch(1)

    def _delete(self, profile_id: str, label: str) -> None:
        answer = QMessageBox.question(
            self,
            "删除外置协议",
            f"确定删除「{label}」({profile_id}) 吗？\n删除后下次刷新将不再使用这条协议。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        if profiles.delete_external(profile_id):
            self.changed.emit()
            self.reload()
        else:
            QMessageBox.warning(self, "删除失败", "无法删除该协议文件。")
