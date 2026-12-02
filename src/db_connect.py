"""Open a connection to the team's SQL Server database ("Spirit").

Settings come from environment variables so that no server name or password is stored in the code:

    SPIRIT_SQL_SERVER    server name or address shown in SSMS (required)
    SPIRIT_SQL_DATABASE  database name (default: Spirit)
    SPIRIT_SQL_USER      SQL Server login; leave unset to use Windows authentication
    SPIRIT_SQL_PASSWORD  optional; if unset you are prompted for it

The Utah Tech SQL Server is only reachable on the campus network or the Utah Tech VPN.
"""
import os
from getpass import getpass

import pyodbc


def pick_driver() -> str:
    drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
    if not drivers:
        raise RuntimeError(
            "No SQL Server ODBC driver found. Install 'ODBC Driver 18 for SQL Server' and try again."
        )
    return next((d for d in reversed(drivers) if "ODBC Driver 18" in d), drivers[-1])


def get_connection(autocommit: bool = False) -> pyodbc.Connection:
    server = os.environ.get("SPIRIT_SQL_SERVER")
    if not server:
        raise RuntimeError("Set the SPIRIT_SQL_SERVER environment variable to your SQL Server name.")
    database = os.environ.get("SPIRIT_SQL_DATABASE", "Spirit")
    parts = [
        f"DRIVER={{{pick_driver()}}}",
        f"SERVER={server}",
        f"DATABASE={database}",
        "Encrypt=yes",
        "TrustServerCertificate=yes",
        "Connection Timeout=10",
    ]
    user = os.environ.get("SPIRIT_SQL_USER")
    if user:
        password = os.environ.get("SPIRIT_SQL_PASSWORD") or getpass("SQL password: ")
        parts += [f"UID={{{user}}}", f"PWD={{{password}}}"]
    else:
        parts.append("Trusted_Connection=yes")
    return pyodbc.connect(";".join(parts) + ";", autocommit=autocommit)


if __name__ == "__main__":
    with get_connection() as conn:
        row = conn.cursor().execute("SELECT DB_NAME(), @@VERSION").fetchone()
        print("Connected to", row[0])
        print(row[1].splitlines()[0])
