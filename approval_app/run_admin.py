"""Admin-only launcher. Existing application source files remain unchanged."""
from pathlib import Path
import runpy
import sys
import streamlit as st

ADMIN_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ADMIN_DIR.parent
MAIN_FILE = PROJECT_DIR / "main_file.py"

if not MAIN_FILE.is_file():
    raise FileNotFoundError(f"Cannot find the existing Admin entry point: {MAIN_FILE}")

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

_original_set_page_config = st.set_page_config
_theme_applied = False

def _set_page_config_then_theme(*args, **kwargs):
    global _theme_applied
    result = _original_set_page_config(*args, **kwargs)
    if not _theme_applied:
        from theme import apply_admin_theme
        apply_admin_theme()
        _theme_applied = True
    return result

st.set_page_config = _set_page_config_then_theme
runpy.run_path(str(MAIN_FILE), run_name="__main__")
