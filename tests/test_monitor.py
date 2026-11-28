import time
import pytest
from src.monitor import Monitor

def wait_for_sample(monitor, timeout=12):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if monitor.snapshot()[0]:
            return
        time.sleep(0.1)
    pytest.fail('Amostra não recebida dentro do prazo')

def test_interval_validation():
    with pytest.raises(ValueError): Monitor(0, '/')
    with pytest.raises(ValueError): Monitor(61, '/')

def test_start_stop_and_history(tmp_path):
    monitor = Monitor(1, str(tmp_path), limit=2)
    monitor.start()
    monitor.start()
    wait_for_sample(monitor)
    history, processes, messages = monitor.snapshot()
    assert len(history) >= 1
    assert set(history[0]) == {'timestamp', 'cpu_percent', 'ram_percent', 'disk_percent'}
    assert all(history[0][key] is None or 0 <= history[0][key] <= 100 for key in ['cpu_percent','ram_percent','disk_percent'])
    assert monitor.stop() and not monitor.running
    count = len(monitor.snapshot()[0])
    time.sleep(0.1)
    assert len(monitor.snapshot()[0]) == count

def test_disk_error_is_not_fabricated(tmp_path):
    monitor = Monitor(1, str(tmp_path / 'missing'))
    monitor.start()
    wait_for_sample(monitor)
    assert monitor.stop()
    history, _, messages = monitor.snapshot()
    assert history[0]['disk_percent'] is None
    assert any('disk_percent' in item for item in messages)
