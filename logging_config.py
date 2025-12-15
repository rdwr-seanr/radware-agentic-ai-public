import logging, os
from logging.handlers import RotatingFileHandler
from pathlib import Path

ROOT = Path(os.environ.get("AGENT_POC_ROOT", Path(__file__).resolve().parents[1]))
LOG_DIR  = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

FMT = "[%(asctime)s] %(levelname)-7s %(name)s: %(message)s"

def init_logger(name="app") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)              

    fh = RotatingFileHandler(LOG_FILE, maxBytes=2_000_000, backupCount=5)
    fh.setFormatter(logging.Formatter(FMT))
    logger.addHandler(fh)

    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter(FMT))
    logger.addHandler(ch)

    return logger
