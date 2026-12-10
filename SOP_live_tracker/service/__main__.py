"""python -m service  -> runs the API with uvicorn (one process; the engine runs in its own thread pool)."""
import logging

import uvicorn

from service.settings import load_settings


def main() -> None:
    s = load_settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    # One process on purpose: in-flight de-duplication and the waiting checks live in memory.
    # Scale with SOP_TRACKER_FULL_WORKERS (threads), not with uvicorn workers.
    uvicorn.run("service.app:app", host=s.host, port=s.port, workers=1, log_level="info",
                proxy_headers=True, timeout_keep_alive=30)


if __name__ == "__main__":
    main()
