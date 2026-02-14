import logging
import os
from typing import Optional


def setup_logging(
    log_file: Optional[str] = None,
    log_level: str = "INFO",
    console_logging: bool = True,
    file_logging: bool = False,
) -> logging.Logger:
    """
    Sets up a custom logger for the project.

    Args:
        log_file (str, optional): Path to the log file. Defaults to None.
        log_level (str, optional): Logging level (e.g., "INFO", "DEBUG", "ERROR").
                                   Defaults to "INFO".
        console_logging (bool, optional): Whether to output logs to console.
                                         Defaults to True.
        file_logging (bool, optional): Whether to output logs to a file.
                                      Defaults to False.

    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger("factor_alpha")
    logger.setLevel(log_level.upper())

    # Prevent duplicate handlers if called multiple times
    if logger.handlers:
        for handler in list(logger.handlers):
            logger.removeHandler(handler)

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if console_logging:
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)

    if file_logging and log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        fh = logging.FileHandler(log_file)
        fh.setFormatter(formatter)
        logger.addHandler(fh)

    return logger


# Example usage (can be called in config.py or main entry points)
# if __name__ == "__main__":
#     log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../logs")
#     os.makedirs(log_path, exist_ok=True)
#     current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
#     logger = setup_logging(
#         log_file=os.path.join(log_path, f"app_{current_time}.log"),
#         log_level="DEBUG",
#         console_logging=True,
#         file_logging=True
#     )
#     logger.info("Logging setup complete.")
#     logger.debug("This is a debug message.")
#     logger.error("This is an error message.")
