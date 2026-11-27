import sys
import traceback
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

print("Python version:", sys.version)

try:
    print("Testing app.config...")
    import app.config
    print("app.config OK")

    print("Testing app.compliance...")
    import app.compliance
    print("app.compliance OK")

    print("Testing app.verify.records...")
    import app.verify.records
    print("app.verify.records OK")

    print("Testing app.verify.verifier...")
    import app.verify.verifier
    print("app.verify.verifier OK")

    print("Testing app.verify.search...")
    import app.verify.search
    print("app.verify.search OK")

    print("Testing app.rag.embed...")
    import app.rag.embed
    print("app.rag.embed OK")

    print("Testing app.main...")
    import app.main
    print("app.main OK")

    print("All modules imported successfully!")
except Exception as e:
    print("IMPORT FAILED:")
    traceback.print_exc()
