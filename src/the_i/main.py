"""Entry point for THE I service."""

import uvicorn

from the_i.config.loader import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "the_i.api.app:app",
        host=settings.app_host,
        port=settings.app_port,
        log_level=settings.log_level.lower(),
        reload=settings.app_env == "development",
    )


if __name__ == "__main__":
    main()
