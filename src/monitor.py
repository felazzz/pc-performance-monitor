"""Read-only system sampling and safe collector lifecycle."""
from collections import deque
from datetime import datetime
import os
import threading
import time
import psutil

class Monitor:
    """Collect bounded in-memory samples on a stoppable background thread."""
    def __init__(self, interval: float, disk_path: str, limit: int = 10000):
        if not 1 <= interval <= 60 or limit < 1:
            raise ValueError('Intervalo deve estar entre 1 e 60 segundos.')
        self.interval, self.disk_path = interval, disk_path
        self.history = deque(maxlen=limit)
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.thread = None
        self.processes = []
        self.messages = []
        self.previous = {}
        self.previous_time = None
        self.last_heartbeat = time.monotonic()

    def start(self):
        """Start at most one worker; wait one interval for meaningful CPU data."""
        if self.thread and self.thread.is_alive():
            return
        self.last_heartbeat = time.monotonic()
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        """Signal worker and wait for it to exit."""
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=5)
        return not self.running

    @property
    def running(self):
        return bool(self.thread and self.thread.is_alive())

    def heartbeat(self):
        """Indicate the dashboard is still connected."""
        self.last_heartbeat = time.monotonic()

    def snapshot(self):
        with self.lock:
            return list(self.history), list(self.processes), list(self.messages)

    def _read_processes(self):
        now = time.monotonic()
        current, processes, denied = {}, [], 0
        for process in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_times', 'create_time']):
            try:
                info = process.info
                if os.name == 'nt' and info['pid'] == 0:
                    continue  # System Idle Process represents idle time, not workload.
                if info['cpu_times'] is None or info['memory_info'] is None or info['create_time'] is None:
                    denied += 1
                    continue
                key = (info['pid'], info['create_time'])
                cpu = info['cpu_times'].user + info['cpu_times'].system
                current[key] = cpu
                percent = None
                if self.previous_time is not None and key in self.previous and now > self.previous_time:
                    percent = max(0.0, (cpu - self.previous[key]) / (now - self.previous_time) * 100)
                processes.append({'PID': info['pid'], 'Processo': info['name'] or '(sem nome)',
                                  'RAM MiB': round(info['memory_info'].rss / 1048576, 1),
                                  'CPU %': round(percent, 1) if percent is not None else None})
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, OSError):
                denied += 1
        self.previous, self.previous_time = current, now
        return processes, denied

    def _run(self):
        psutil.cpu_percent(interval=None)  # Prime CPU delta in this thread.
        try:
            self._read_processes()
        except (OSError, psutil.Error):
            pass
        while not self.stop_event.wait(self.interval):
            if time.monotonic() - self.last_heartbeat > max(15, self.interval * 2 + 5):
                break
            row = {'timestamp': datetime.now().astimezone().isoformat(timespec='seconds'),
                   'cpu_percent': None, 'ram_percent': None, 'disk_percent': None}
            messages = []
            for field, getter in [('cpu_percent', lambda: psutil.cpu_percent(interval=None)),
                                  ('ram_percent', lambda: psutil.virtual_memory().percent),
                                  ('disk_percent', lambda: psutil.disk_usage(self.disk_path).percent)]:
                try:
                    row[field] = getter()
                except (OSError, psutil.Error) as exc:
                    messages.append(f'{field}: indisponível ({exc})')
            try:
                processes, denied = self._read_processes()
                if denied:
                    messages.append(f'{denied} processo(s) inacessível(is) ou encerrado(s) durante a leitura.')
            except (OSError, psutil.Error) as exc:
                processes = []
                messages.append(f'Processos indisponíveis: {exc}')
            with self.lock:
                self.history.append(row)
                self.processes = processes
                self.messages = messages
