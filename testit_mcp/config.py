import os

from dotenv import load_dotenv

load_dotenv()

TESTIT_URL = os.getenv("TESTIT_URL", "").rstrip("/")
TESTIT_PRIVATE_TOKEN = os.getenv("TESTIT_PRIVATE_TOKEN", "")

if not TESTIT_URL:
    raise RuntimeError(
        "testit-mcp: missing required env var: TESTIT_URL (e.g. https://your-instance.testit.software)"
    )

if not TESTIT_PRIVATE_TOKEN:
    raise RuntimeError("testit-mcp: missing required env var: TESTIT_PRIVATE_TOKEN")
