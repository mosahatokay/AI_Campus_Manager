"""Verify ODBC statement timeout on all SQL read/write operations, without SQL Server."""
from types import SimpleNamespace

from src.sql_backend import SQLServerBackend, ODBC_TIMEOUT_SECONDS


class FakeCursor:
    def __init__(self):
        self.timeout = 0
        self.statement = None

    def execute(self, statement, *params):
        self.statement = statement
        return self

    def fetchone(self):
        return None


class FakeConnection:
    def __init__(self):
        self.cursors = []

    def cursor(self):
        cursor = FakeCursor()
        self.cursors.append(cursor)
        return cursor

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def backend_without_connection():
    backend = SQLServerBackend.__new__(SQLServerBackend)
    backend.connection = FakeConnection()
    backend.pyodbc = SimpleNamespace(Error=Exception)
    return backend


def test_read_query_uses_odbc_statement_timeout():
    backend = backend_without_connection()
    backend.query('SELECT 1')
    cursor = backend.connection.cursors[0]
    assert cursor.statement == 'SELECT 1'
    assert cursor.timeout == ODBC_TIMEOUT_SECONDS == 5


def test_create_uses_odbc_statement_timeout():
    from datetime import datetime
    backend = backend_without_connection()
    assert backend.create_reservation_atomic(room_id=1, event_name='Demo',
        event_type='Exam', start=datetime(2026,12,2,10),
        end=datetime(2026,12,2,11), student_count=20) is None
    assert backend.connection.cursors[0].timeout == 5


def test_cancel_uses_odbc_statement_timeout():
    backend = backend_without_connection()
    assert backend.cancel_reservation_atomic(42) is None
    assert backend.connection.cursors[0].timeout == 5


def test_update_uses_odbc_statement_timeout():
    from datetime import datetime
    backend = backend_without_connection()
    expected = dict(RoomID=1, EventName='Demo', EventType='Exam',
        StartTime=datetime(2026,12,2,10), EndTime=datetime(2026,12,2,11), StudentCount=20)
    assert backend.update_reservation_atomic(reservation_id=42, expected=expected,
        room_id=1, event_name='Demo', event_type='Exam',
        start=datetime(2026,12,2,11), end=datetime(2026,12,2,12), student_count=20) is None
    assert backend.connection.cursors[0].timeout == 5
