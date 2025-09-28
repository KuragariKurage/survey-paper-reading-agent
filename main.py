from src.utils.logger import setup_logger, get_logger


def main():
    setup_logger()
    logger = get_logger(__name__)

    logger.info("🚀 Starting paper-reading-ai-agent")
    print("Hello from paper-reading-ai-agent!")
    logger.info("✅ Application started successfully")


if __name__ == "__main__":
    main()
