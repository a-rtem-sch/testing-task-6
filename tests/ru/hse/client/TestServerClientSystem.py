import os
import time
from pathlib import Path
from shutil import which
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired
from uuid import uuid4

import pytest
import requests

from ru.hse.client.Client import Client


LOCAL_URL = "http://127.0.0.1:7000"


def _wait_for_server(url, process, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and process.poll() is None:
        try:
            response = requests.get(url, timeout=0.5)
            if response.ok and "Possible routes are:" in response.text:
                return
        except requests.RequestException:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Java server did not become ready at {url}")


@pytest.fixture(scope="module")
def server_url(tmp_path_factory):
    external_url = os.getenv("SERVER_URL")
    if external_url:
        yield external_url
        return

    project_root = Path(__file__).resolve().parents[4]
    server_dir = project_root / "server"
    java = which("java")
    if java is None:
        raise RuntimeError("Java 21 must be available on PATH")
    log_path = tmp_path_factory.mktemp("java") / "server.log"
    with log_path.open("w", encoding="utf-8") as log:
        process = Popen(
            [str(Path(java).resolve()), "-jar", str(server_dir / "HomeTask04Java.jar")],
            cwd=log_path.parent,
            stdin=PIPE,
            stdout=log,
            stderr=STDOUT,
            text=True,
        )
        try:
            _wait_for_server(LOCAL_URL, process)
            yield LOCAL_URL
        except RuntimeError as error:
            raise RuntimeError(
                f"{error}. Java log: {log_path}\n{log_path.read_text(encoding='utf-8', errors='replace')}"
            ) from error
        finally:
            _stop_server(process)


def _stop_server(process):
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.wait()


class TestServerClientSystem:
    def test_client_register_success(self, server_url):
        client = Client(server_url, None)
        account = client.register(f"register_{uuid4().hex}", "somePassword")

        assert account is not None
        assert isinstance(account.active_session, int)
        assert client.logout(account)

    def test_client_login_success(self, server_url):
        client = Client(server_url, None)
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, "somePassword")
        assert account is not None
        assert client.logout(account)

        account = client.login(login, "somePassword")

        assert account is not None
        assert isinstance(account.active_session, int)
        assert client.logout(account)

    def test_client_balance_after_deposit_and_withdraw(self, server_url):
        client = Client(server_url, None)
        account = client.register(f"balance_{uuid4().hex}", "somePassword")
        assert account is not None

        initial = client.get_balance(account)
        assert client.deposit(account, 20.0) == initial + 20.0
        assert client.withdraw(account, 5.0) == initial + 15.0
        assert client.get_balance(account) == initial + 15.0
        assert client.logout(account)
