"""Tests for one-file-everything."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from everything import DB, Model, Formatter, PackageManager, DataPoint


class TestDB:
    def test_create_and_query(self):
        db = DB()
        db.q("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
        db.q("INSERT INTO test VALUES (1, 'hello')")
        r = db.fetch("SELECT * FROM test")
        assert len(r) == 1
        assert r[0]["name"] == "hello"
        db.close()

    def test_insert_or_replace(self):
        db = DB()
        db.q("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
        db.q("INSERT INTO test VALUES (1, 'first')")
        db.q("INSERT OR REPLACE INTO test VALUES (1, 'second')")
        r = db.fetch("SELECT * FROM test")
        assert len(r) == 1
        assert r[0]["name"] == "second"
        db.close()

    def test_empty_table(self):
        db = DB()
        db.q("CREATE TABLE empty (id INTEGER PRIMARY KEY)")
        r = db.fetch("SELECT * FROM empty")
        assert r == []
        db.close()

    def test_file_database(self, tmp_path):
        db_path = str(tmp_path / "test.db")
        db = DB(db_path)
        db.q("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
        db.q("INSERT INTO test VALUES (1, 'persisted')")
        db.close()

        db2 = DB(db_path)
        r = db2.fetch("SELECT * FROM test")
        assert len(r) == 1
        assert r[0]["name"] == "persisted"
        db2.close()


class TestORM:
    def test_create_table_and_crud(self):
        class Item(Model):
            _table = "items"
            id: int
            name: str
            value: int

        db = DB()
        Item.create_table(db)

        item = Item(id=1, name="test", value=42)
        item.save(db)

        items = Item.all(db)
        assert len(items) == 1
        assert items[0].name == "test"
        assert int(items[0].value) == 42
        db.close()

    def test_update_existing(self):
        class Item(Model):
            _table = "items2"
            id: int
            name: str

        db = DB()
        Item.create_table(db)

        Item(id=1, name="original").save(db)
        Item(id=1, name="updated").save(db)

        items = Item.all(db)
        assert len(items) == 1
        assert items[0].name == "updated"
        db.close()

    def test_multiple_rows(self):
        class Item(Model):
            _table = "multi"
            id: int
            name: str

        db = DB()
        Item.create_table(db)

        for i in range(5):
            Item(id=i, name=f"item_{i}").save(db)

        items = Item.all(db)
        assert len(items) == 5
        db.close()


class TestFormatter:
    def test_indent_def(self):
        code = "def foo():\nprint('hi')\n"
        fmt = Formatter.format(code)
        assert "    print" in fmt

    def test_preserves_blank_lines(self):
        code = "x = 1\n\ny = 2\n"
        fmt = Formatter.format(code)
        assert "\n\n" in fmt

    def test_dedent_after_closing(self):
        code = "def foo():\n    if True:\n        x = 1\n    return x\n"
        fmt = Formatter.format(code)
        assert "    return x" in fmt

    def test_nested_indent(self):
        code = "for i in range(10):\n    if i > 5:\n        print(i)\n"
        fmt = Formatter.format(code)
        assert "        print" in fmt


class TestPackageManager:
    def test_install_and_list(self):
        before = len(PackageManager.INSTALLED)
        PackageManager.handle("install", "flask")
        assert len(PackageManager.INSTALLED) == before + 1
        PackageManager.handle("remove", "flask")
        assert len(PackageManager.INSTALLED) == before

    def test_install_already_installed(self):
        PackageManager.handle("install", "numpy")
        PackageManager.handle("install", "numpy")  # Should not fail
        PackageManager.handle("remove", "numpy")

    def test_remove_not_installed(self):
        PackageManager.handle("remove", "nonexistent")  # Should not fail


class TestDataPoint:
    def test_datapoint_model(self):
        db = DB()
        DataPoint.create_table(db)
        dp = DataPoint(id=1, key="test", value="hello", created="2024-01-01")
        dp.save(db)
        rows = db.fetch("SELECT * FROM everything")
        assert len(rows) == 1
        assert rows[0]["key"] == "test"
        db.close()
