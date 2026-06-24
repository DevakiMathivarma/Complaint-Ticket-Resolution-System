# logger configuration

import os
import logging

os.makedirs("logs",exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",

)

logger=logging.getLogger("complaint_system")