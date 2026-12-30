import subprocess

from pymongo_inmemory.mongod import Mongod
import pymongo_inmemory.downloader as downloader


class Popen:
    def __init__(self, cmd):
        self.cmd = cmd
        self.terminated = False

    def terminate(self):
        self.terminated = True

    def poll(self):
        return True


def returns_true():
    return True


def download():
    return ""


def test_mongod_data_folder_config(monkeypatch):
    monkeypatch.setattr(subprocess, "Popen", Popen)
    monkeypatch.setattr(Mongod, "is_healthy", returns_true)
    monkeypatch.setattr(downloader, "download", download)

    monkeypatch.setenv("PYMONGOIM__MONGOD_DATA_FOLDER", "TEST")

    with Mongod(None) as md:
        assert md.data_folder == "TEST"


def test_dbname_config(monkeypatch):
    monkeypatch.setattr(subprocess, "Popen", Popen)
    monkeypatch.setattr(Mongod, "is_healthy", returns_true)
    monkeypatch.setattr(downloader, "download", download)

    monkeypatch.setenv("PYMONGOIM__DBNAME", "TEST")

    with Mongod(None) as md:
        assert md.config.connection_string.endswith("TEST")


def test_mongo_client_host_config(monkeypatch):
    monkeypatch.setattr(subprocess, "Popen", Popen)
    monkeypatch.setattr(Mongod, "is_healthy", returns_true)
    monkeypatch.setattr(downloader, "download", download)
    monkeypatch.setenv("PYMONGOIM__MONGO_CLIENT_HOST", "mongodb://test")

    with Mongod(None) as md:
        assert md.config.connection_string == "mongodb://test"


def test_is_locked_absent_empty_and_nonempty(monkeypatch, tmp_path):
    monkeypatch.setattr(subprocess, "Popen", Popen)
    monkeypatch.setattr(Mongod, "is_healthy", returns_true)
    monkeypatch.setattr(downloader, "download", download)
    monkeypatch.setenv("PYMONGOIM__MONGOD_DATA_FOLDER", str(tmp_path))

    md = Mongod(None)
    lock_file = tmp_path / "mongod.lock"

    # No lock file -> not locked
    assert not md.is_locked

    # Empty lock file left after clean mongod shutdown -> not locked
    lock_file.write_text("")
    assert not md.is_locked

    # Starting with an empty lock file in a persistent folder should succeed
    with Mongod(None) as started:
        assert started.data_folder == str(tmp_path)

    # Non-empty lock file (running mongod PID) -> locked
    lock_file.write_text("12345\n")
    assert md.is_locked
