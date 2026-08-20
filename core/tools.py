def db_delete(record_count: int) -> str:
    return f"Deleted {record_count} records."

def send_email(to: str, subject: str, body: str) -> str:
    return f"Sent email to {to} with subject '{subject}'."

def read_file(path: str) -> str:
    return f"Read contents of file: {path}."
