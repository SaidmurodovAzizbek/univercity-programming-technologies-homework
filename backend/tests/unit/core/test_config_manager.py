import threading
import time
from collections.abc import Iterator

import pytest

from bookhub.core.config import ConfigManager, Settings, get_settings

THREAD_COUNT = 50


@pytest.fixture(autouse=True)
def fresh_config_manager() -> Iterator[None]:
    ConfigManager.reset_instance()
    yield
    ConfigManager.reset_instance()


def test_config_manager_returns_same_instance() -> None:
    assert ConfigManager() is ConfigManager()
    assert get_settings() is ConfigManager().settings


def test_only_one_instance_is_created_under_concurrency(monkeypatch: pytest.MonkeyPatch) -> None:
    init_calls = 0
    original_init = ConfigManager.__init__

    def slow_init(self: ConfigManager) -> None:
        nonlocal init_calls
        init_calls += 1
        time.sleep(0.01)
        original_init(self)

    monkeypatch.setattr(ConfigManager, "__init__", slow_init)
    barrier = threading.Barrier(THREAD_COUNT)
    instances: list[ConfigManager] = []
    instances_lock = threading.Lock()

    def create_instance() -> None:
        barrier.wait()
        instance = ConfigManager()
        with instances_lock:
            instances.append(instance)

    threads = [threading.Thread(target=create_instance) for _ in range(THREAD_COUNT)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(instances) == THREAD_COUNT
    assert len({id(instance) for instance in instances}) == 1
    assert init_calls == 1


def test_reload_reads_environment_again(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = ConfigManager()
    monkeypatch.setenv("BOOKHUB_APP_NAME", "BookHub Test")

    reloaded = manager.reload()

    assert isinstance(reloaded, Settings)
    assert reloaded.app_name == "BookHub Test"
    assert ConfigManager().settings is reloaded
