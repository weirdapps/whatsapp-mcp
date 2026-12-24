"""list_chats(include_last_message=False) returns the chats.

It used to select message columns without joining messages, so SQLite answered "no such
column: messages.content", the error was printed and swallowed, and the call returned [].
"""

import sqlite3

import whatsapp


def _db(path):
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE chats (jid TEXT PRIMARY KEY, name TEXT, last_message_time TIMESTAMP);
        CREATE TABLE messages (id TEXT, chat_jid TEXT, sender TEXT, content TEXT,
            timestamp TIMESTAMP, is_from_me BOOLEAN, PRIMARY KEY (id, chat_jid));
        INSERT INTO chats VALUES ('1@s.whatsapp.net', 'One', '2026-12-24 10:00:00+00:00');
        INSERT INTO chats VALUES ('2@s.whatsapp.net', 'Two', '2026-12-24 11:00:00+00:00');
        INSERT INTO messages VALUES ('m1', '2@s.whatsapp.net', '2', 'hi',
            '2026-12-24 11:00:00+00:00', 0);
        """
    )
    con.commit()
    con.close()


def test_chats_come_back_without_their_last_message(tmp_path, monkeypatch):
    db = tmp_path / "messages.db"
    _db(db)
    monkeypatch.setattr(whatsapp, "MESSAGES_DB_PATH", str(db))
    chats = whatsapp.list_chats(include_last_message=False)
    assert [c.name for c in chats] == ["Two", "One"]
    assert all(c.last_message is None for c in chats)


def test_chats_come_back_with_their_last_message(tmp_path, monkeypatch):
    db = tmp_path / "messages.db"
    _db(db)
    monkeypatch.setattr(whatsapp, "MESSAGES_DB_PATH", str(db))
    chats = whatsapp.list_chats()
    assert chats[0].last_message == "hi"
