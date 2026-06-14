"""
Scheduler
=========
A simple background thread that periodically checks for:
  - Due reminders (and prints/notifies them)
  - Any other registered periodic tasks

Uses only the standard library (threading, time) -- no extra dependencies.
"""

import threading
import time
import logging

logger = logging.getLogger("Scheduler")


class Scheduler:
    def __init__(self, kernel, interval: int = 30):
        self.kernel = kernel
        self.interval = interval
        self._stop_event = threading.Event()
        self._thread = None
        self._periodic_tasks = []

    def register_periodic(self, func, every_seconds: int):
        """Register a function to be called every `every_seconds` seconds."""
        self._periodic_tasks.append({"func": func, "every": every_seconds, "last_run": 0})

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info("Scheduler started.")

    def _run(self):
        while not self._stop_event.is_set():
            try:
                self._check_reminders()
                self._run_periodic_tasks()
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
            self._stop_event.wait(self.interval)

    def _check_reminders(self):
        due = self.kernel.memory.due_reminders()
        for rid, message, due_at in due:
            logger.info(f"⏰ REMINDER: {message}")
            print(f"\n⏰ Reminder: {message}\n")

    def _run_periodic_tasks(self):
        now = time.time()
        for task in self._periodic_tasks:
            if now - task["last_run"] >= task["every"]:
                try:
                    task["func"]()
                except Exception as e:
                    logger.error(f"Periodic task error: {e}")
                task["last_run"] = now

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)
        logger.info("Scheduler stopped.")
