"""Per-user, per-installation standalone IPC; no network listener or pickle."""
import hashlib
import os
import queue
import secrets
import threading
import time
from pathlib import Path
from multiprocessing.connection import Client, Listener

class StandaloneInstance:
    def __init__(self):
        import msvcrt
        self._msvcrt = msvcrt
        identity = hashlib.sha256(str(Path(__file__).resolve()).lower().encode()).hexdigest()[:24]
        root = Path(os.environ['LOCALAPPDATA']) / 'MarkdownStudio' / 'Standalone' / identity
        root.mkdir(parents=True, exist_ok=True)
        self.address = r'\\.\pipe\MarkdownStudio-' + hashlib.sha256(str(root).lower().encode()).hexdigest()
        self.key_path = root / 'ipc.key'
        self.lock = open(root / 'instance.lock', 'a+b')
        self.lock.seek(0)
        try:
            msvcrt.locking(self.lock.fileno(), msvcrt.LK_NBLCK, 1)
            self.primary = True
        except OSError:
            self.primary = False
        self.requests = queue.Queue(maxsize=32)
        if self.primary:
            key = secrets.token_bytes(32)
            tmp = root / ('key-' + secrets.token_hex(8))
            tmp.write_bytes(key)
            os.replace(tmp, self.key_path)
            self.listener = Listener(self.address, family='AF_PIPE', authkey=key)
            threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        while True:
            try:
                with self.listener.accept() as conn:
                    raw = conn.recv_bytes(65536)
                    self.requests.put_nowait(raw.decode('utf-8'))
                    conn.send_bytes(b'OK')
            except Exception:
                continue

    def forward(self, path):
        for _ in range(30):
            try:
                with Client(self.address, family='AF_PIPE', authkey=self.key_path.read_bytes()) as conn:
                    conn.send_bytes(str(path).encode('utf-8'))
                    if conn.poll(2) and conn.recv_bytes(16) == b'OK':
                        return
                    raise RuntimeError('Existing window did not acknowledge request')
            except (OSError, EOFError, FileNotFoundError):
                time.sleep(.1)
        raise RuntimeError('Existing Markdown Studio window is unavailable. Try again.')
