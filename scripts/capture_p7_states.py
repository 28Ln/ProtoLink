"""Capture P7 component-state screenshots (empty / fault) offscreen.

These are *component-state* captures of the shared EmptyState primitive, used to
document the five-state grammar. They are NOT full-window production shots and
are labelled ``component-state`` in the manifest so they are never confused with
the page screenshots produced by ``capture_p7_pages.py``.

Usage:
    .venv/Scripts/python.exe scripts/capture_p7_states.py
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if font_dir.exists():
        os.environ["QT_QPA_FONTDIR"] = str(font_dir)

from PySide6.QtWidgets import QApplication

from protolink.ui.theme_qt import ThemeManager
from protolink.ui.widgets.p7_primitives import EmptyState

STATES = (
    ("empty", "还没有打开连接", "选择一个链路或从模板恢复；本机打开，不会上传。", "新建连接", "查看帮助"),
    ("waiting", "正在等待响应", "请求已写入，但暂无回包；可取消或重试一次。", "取消等待", "重试"),
    ("processing", "正在解析接收帧", "只处理已保留的原始帧；取消只丢派生索引。", "后台继续", "取消"),
    ("fault", "链路异常", "端口被占用；本会话未写入，接收缓冲保留。", "修复并重试", "复制证据"),
)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    out = root / "design" / "a-ultimate-v9" / "p7-production-shots" / "states"
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv)
    themes = ThemeManager(app, "dark", persist=False)
    manifest = []
    for theme in ("dark", "light"):
        themes.apply(theme)
        for state, title, detail, primary, secondary in STATES:
            widget = EmptyState()
            widget.set_state(state, title, detail, primary_text=primary, secondary_text=secondary)
            widget.resize(520, 200)
            widget.show()
            app.processEvents()
            name = f"state-{state}-{theme}.png"
            path = out / name
            widget.grab().save(str(path))
            manifest.append(
                {
                    "file": f"states/{name}",
                    "page": "component",
                    "key": "empty_state",
                    "theme": theme,
                    "state": state,
                    "size": "520x200",
                    "kind": "component-state",
                    "captured_at": datetime.now().isoformat(timespec="seconds"),
                    "evidence": str(path.relative_to(root)).replace("\\", "/"),
                    "notes": "Shared EmptyState primitive; component-state, not a full-window shot.",
                }
            )
            widget.close()
            print(path)
    (out / "manifest.json").write_text(
        json.dumps({"generated_at": datetime.now().isoformat(timespec="seconds"), "shots": manifest}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"manifest -> {out / 'manifest.json'} ({len(manifest)} state shots)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
