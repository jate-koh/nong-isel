from pathlib import Path


RUNTIME_DIR = Path("runtime")
MESSAGE_ID_FILE = RUNTIME_DIR / "message_id.txt"
TICKET_ID_FILE = RUNTIME_DIR / "ticket_id.txt"


def ensure_runtime_file(file_path: Path) -> Path:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.touch(exist_ok=True)
    return file_path


def read_message_txt(dict: bool = False):
    message_file = ensure_runtime_file(MESSAGE_ID_FILE)
    with message_file.open("r", encoding="utf-8") as f:
        string = f.read()

    if dict:
        if not string:
            return {
                "message_id": None,
                "channel_id": None,
                "current_role_num": None,
            }
        return {
            "message_id": [
                int(string.split("\n")[0].split(",")[i])
                for i in range(len(string.split("\n")[0].split(",")))
            ],
            "channel_id": int(string.split("\n")[1]),
            "current_role_num": int(string.split("\n")[2]),
        }
    else:
        if not string:
            return (None, None, None)
        return (
            [
                int(string.split("\n")[0].split(",")[i])
                for i in range(len(string.split("\n")[0].split(",")))
            ],
            int(string.split("\n")[1]),
            int(string.split("\n")[2]),
        )
