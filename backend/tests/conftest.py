import os
import sys
from pathlib import Path

os.environ["LLM_PROVIDER"] = "mock"            # tests never call a real AI provider
os.environ["DB_PATH"] = "/tmp/vp_tests.db"
for k in ("FIREBASE_SERVICE_ACCOUNT", "OPENAI_API_KEY", "GROQ_API_KEY", "TAVILY_API_KEY"):
    os.environ.pop(k, None)
if os.path.exists("/tmp/vp_tests.db"):
    os.remove("/tmp/vp_tests.db")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import llm  # noqa: E402
import sample_data  # noqa: E402

llm.register_mock(sample_data.fill, sample_data.chat_answer)
