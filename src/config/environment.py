from pathlib import Path

# Directory Locations
HOME_DIR = Path(Path(__file__).resolve()).parent.parent.parent
SRC_DIR = Path(Path(__file__).resolve()).parent.parent
SCRIPT_DIR = Path(SRC_DIR, "scripts")
DATA_DIR = Path(SCRIPT_DIR, "data")
TRAINED_MODEL_DIR = Path(SCRIPT_DIR, "trained_model")
ASSETS_DIR = Path(SRC_DIR, "assets")
CSS_DIR = Path(SRC_DIR, "css")
PAGE_DIR = Path(SRC_DIR, "pages")
