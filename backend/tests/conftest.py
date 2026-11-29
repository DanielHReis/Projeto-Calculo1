import os
import tempfile

# Use a temp DB for tests, set before importing app
_tmp = tempfile.mkdtemp()
os.environ["EOQ_DB_PATH"] = os.path.join(_tmp, "test_eoq.db")

from app.db import init_db  # noqa: E402

init_db()
