"""
Logging configuration for the trading bot.
Sets up both file and console logging with structured formatting.
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from colorama import Fore, Style


# ──────────────────────────────────────────────────────────────
# Custom colored formatter for console output
# ──────────────────────────────────────────────────────────────
class ColoredFormatter(logging.Formatter):
    """Adds color codes to log levels for console readability."""

    LEVEL_COLORS = {
        logging.DEBUG: Fore.CYAN,
        logging.INFO: Fore.GREEN,
        logging.WARNING: Fore.YELLOW,
        logging.ERROR: Fore.RED,
        logging.CRITICAL: Fore.RED + Style.BRIGHT,
    }

    def format(self, record):
        color = self.LEVEL_COLORS.get(record.levelno, "")
        record.levelname = f"{color}{record.levelname:<8}{Style.RESET_ALL}"
        return super().format(record)


# ──────────────────────────────────────────────────────────────
# Setup function
# ──────────────────────────────────────────────────────────────
def setup_logging(log_dir: str = "logs", log_file: str = "trading_bot.log") -> logging.Logger:
    """
    Configure and return the application logger.

    - File handler  : DEBUG level, rotating (5 MB, 3 backups)
    - Console handler: INFO level, colored output

    Args:
        log_dir:  Directory where log files are stored.
        log_file: Name of the log file.

    Returns:
        Configured root logger instance.
    """
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, log_file)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    # ── File handler (detailed) ─────────────────────────────
    file_fmt = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] [%(name)s.%(module)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = RotatingFileHandler(
        log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_fmt)

    # ── Console handler (concise + colored) ─────────────────
    console_fmt = ColoredFormatter(
        fmt="[%(asctime)s] %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.debug("Logging initialised  →  %s", log_path)
    return logger
