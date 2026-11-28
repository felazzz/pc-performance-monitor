# PC Performance Monitor

[Português](README.pt-BR.md)

A local, read-only Streamlit dashboard for observing CPU, memory, disk capacity and resource-intensive processes. Designed first for Windows, it uses `psutil` rather than administrator commands and does not change system settings or terminate processes.


![Initial screen](assets/start.jpg)

## Features

- Explicit start and stop; sampling interval from 1 to 60 seconds and selectable disk path.
- CPU and RAM use, used disk capacity, top processes by resident memory and CPU, and an in-memory history chart.
- Configurable visual thresholds and CSV export.
- Unavailable metrics are marked unavailable; inaccessible processes are reported and omitted, never simulated.

## Windows setup

Install Python 3.12 or later and run inside this folder in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. Run tests using `.\.venv\Scripts\python.exe -m pytest`.

## How to use

Select a disk path and interval, set alert thresholds, and press **Iniciar**. The first reading arrives after one interval. Review the charts and tables, download the history and press **Parar**. Data comes from the computer running the server, not necessarily the browser's computer. No demo metrics are fabricated.

## Limitations

History is in memory, limited to the latest 10,000 samples and lost when the session ends. Changing interval or disk creates a new history; export first. The worker stops after dashboard heartbeats cease, or on explicit stop/server exit; browser suspension may stop collection. Alerts are visual, reflect the latest reading only, and do not generate system notifications. Disk percentage measures occupied capacity, not I/O speed. Per-process CPU is calculated from CPU time changes; it can exceed 100% across cores and new or inaccessible processes may have no comparable reading. Process names and system metrics may be sensitive; inspect the CSV before sharing. GPU, temperature and hardware sensors are not included. Some metrics may be unavailable due to permissions or OS support. Sampling itself consumes a small amount of resources.

## Structure

`app.py`: interface; `src/monitor.py`: collector, synchronization and lifecycle; `tests/`: validation and lifecycle tests; `docs/LEARNING_GUIDE.md`: educational explanation.

## Future work

Persistent local storage, richer process histories and optional notifications.

## License

No license is currently provided. Contact the repository owner for permission to reuse the code.

The System Idle Process (PID 0) is excluded on Windows; collection time can make actual intervals longer than configured.
