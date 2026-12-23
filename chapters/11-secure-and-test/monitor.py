# monitor.py: python monitor.py mcp_server.log 60
import sys
from datetime import datetime, timedelta


def check_recent_errors(log_file: str, minutes: int = 60) -> list[str]:
    cutoff = datetime.now() - timedelta(minutes=minutes)
    errors = []
    with open(log_file, encoding="utf-8") as f:
        for line in f:
            parts = line.split(" | ")
            if len(parts) < 3 or parts[1] != "ERROR":
                continue
            try:
                timestamp = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S,%f")
            except ValueError:
                continue
            if timestamp > cutoff:
                errors.append(line.strip())
    return errors


if __name__ == "__main__":
    found = check_recent_errors(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60)
    print(f"{len(found)} errors")
    print("\n".join(found[-10:]))
    sys.exit(1 if found else 0)
