#!/usr/bin/env python3
"""Fake ELM327 OBD2 adapter listening on TCP (WiFi-style, port 35000).

Purpose: exercise the receiver app's fuel overlay (OBD client) on an emulator
or device without a vehicle or a physical adapter. The bike deployment uses a
BLE adapter; TCP exists here only for reproducible development tests.

Stdlib only. See README.md in this directory.
"""

import argparse
import socket
import threading
import time

DEFAULT_PORT = 35000
PROMPT = ">"

# PIDs answered by this simulator, grouped by SAE J1979 support-mask block.
SUPPORTED_PIDS = {0x04, 0x0C, 0x0D, 0x0F, 0x11, 0x1F, 0x2F, 0x5C, 0x5E}


def block_mask(low, high):
    """Support-mask 32-bit value for PID block [low, high] (low = 0x00/0x20/0x40)."""
    mask = 0
    for pid in SUPPORTED_PIDS:
        if low < pid <= high:
            mask |= 0x80000000 >> (pid - low - 1)
    return mask


class VehicleState:
    """Mutable live values, shared across clients."""

    def __init__(self):
        self.lock = threading.Lock()
        self.fuel_pct = 63.0
        self.speed_kmh = 0
        self.rpm = 0
        self.load_pct = 25.0
        self.throttle_pct = 15.0
        self.intake_temp_c = 35.0
        self.oil_temp_c = 75.0
        self.fuel_rate_lph = 0.0
        self.fuel_cycle_seconds = None
        self._cycle_start = None

    def set_fuel(self, pct):
        self.fuel_cycle_seconds = None
        self._cycle_start = None
        with self.lock:
            self.fuel_pct = max(0.0, min(100.0, pct))

    def start_cycle(self, seconds):
        self._cycle_start = time.monotonic()
        self.fuel_cycle_seconds = max(1.0, float(seconds))

    def current_fuel(self):
        if self.fuel_cycle_seconds and self._cycle_start:
            elapsed = (time.monotonic() - self._cycle_start) % self.fuel_cycle_seconds
            with self.lock:
                return max(0.0, min(100.0, 100.0 * (1.0 - elapsed / self.fuel_cycle_seconds)))
        with self.lock:
            return self.fuel_pct


STATE = VehicleState()


def data_bytes(pid):
    """Return list of data byte values for a Mode 01 PID, or None if unsupported."""
    if pid == 0x04:
        return [int(round(STATE.load_pct * 255 / 100))]
    if pid == 0x0C:
        return [b for b in int.to_bytes(int(round(STATE.rpm * 4)), 2, "big")]
    if pid == 0x0D:
        return [int(STATE.speed_kmh) & 0xFF]
    if pid == 0x0F:
        return [int(STATE.intake_temp_c + 40) & 0xFF]
    if pid == 0x11:
        return [int(round(STATE.throttle_pct * 255 / 100))]
    if pid == 0x1F:
        uptime = int(time.monotonic() - _PROCESS_START)
        return [b for b in uptime.to_bytes(2, "big")]
    if pid == 0x2F:
        return [int(round(STATE.current_fuel() * 255 / 100))]
    if pid == 0x5C:
        return [int(STATE.oil_temp_c + 40) & 0xFF]
    if pid == 0x5E:
        return [b for b in int.to_bytes(int(round(STATE.fuel_rate_lph * 20)), 2, "big")]
    if pid == 0x00 or pid == 0x20 or pid == 0x40:
        return [b for b in block_mask(pid, pid + 0x20).to_bytes(4, "big")]
    return None


def handle_command(cmd, echo_on, searching_sent):
    """Return (reply_lines, new_echo_on, new_searching_sent). cmd is upper/trimmed."""
    lines = []

    if cmd.startswith("AT"):
        if cmd == "ATZ":
            lines.append("ELM327 v1.5")
        elif cmd == "ATI":
            lines.append("ELM327 v1.5")
        elif cmd == "AT@1":
            lines.append("OBDII to RS232 Interpreter")
        elif cmd == "ATRV":
            lines.append("12.3V")
        elif cmd == "ATE0":
            echo_on = False
            lines.append("OK")
        elif cmd == "ATE1":
            echo_on = True
            lines.append("OK")
        else:
            lines.append("OK")
        return lines, echo_on, searching_sent

    if len(cmd) == 4 and cmd[:2] == "01":
        try:
            pid = int(cmd[2:], 16)
        except ValueError:
            return ["?"], echo_on, searching_sent
        body = data_bytes(pid)
        if body is None:
            return ["NO DATA"], echo_on, searching_sent
        out = []
        if not searching_sent:
            out.append("SEARCHING...")
            searching_sent = True
        out.append(" ".join("%02X" % b for b in [0x41, pid] + body))
        return out, echo_on, searching_sent

    if cmd:
        return ["?"], echo_on, searching_sent
    return [], echo_on, searching_sent


def client_loop(conn, addr):
    conn.sendall(b"\r>")
    buffer = b""
    echo_on = True
    searching_sent = False
    try:
        while True:
            chunk = conn.recv(1024)
            if not chunk:
                break
            buffer += chunk
            while b"\r" in buffer or b"\n" in buffer:
                # Cut at the earliest terminator of either kind.
                idx_cr = buffer.find(b"\r")
                idx_lf = buffer.find(b"\n")
                idxs = [i for i in (idx_cr, idx_lf) if i != -1]
                cut = min(idxs)
                raw_cmd = buffer[:cut]
                buffer = buffer[cut + 1:]
                cmd = raw_cmd.decode("ascii", "ignore").strip().upper()
                lines, echo_on, searching_sent = handle_command(cmd, echo_on, searching_sent)
                reply = b""
                if echo_on and cmd:
                    reply += cmd.encode("ascii") + b"\r"
                for line in lines:
                    reply += line.encode("ascii") + b"\r"
                reply += b"\r" + PROMPT.encode("ascii")
                conn.sendall(reply)
                print("client %s: %r -> %r" % (addr, cmd, lines), flush=True)
    except (ConnectionError, OSError):
        pass
    finally:
        conn.close()
        print("client %s disconnected" % (addr,), flush=True)


def stdin_loop():
    """Live control: a number sets fuel %; `speed N`, `rpm N`, `rate N` set others."""
    for line in sys.stdin:
        text = line.strip()
        if not text:
            continue
        parts = text.split()
        try:
            if parts[0].lower() == "speed":
                STATE.speed_kmh = int(float(parts[1]))
            elif parts[0].lower() == "rpm":
                STATE.rpm = int(float(parts[1]))
            elif parts[0].lower() == "rate":
                STATE.fuel_rate_lph = float(parts[1])
            elif parts[0].lower() == "load":
                STATE.load_pct = float(parts[1])
            else:
                STATE.set_fuel(float(parts[0]))
            print("state: fuel=%.1f%% speed=%d rpm=%d rate=%.2fL/h" % (
                STATE.current_fuel(), STATE.speed_kmh, STATE.rpm, STATE.fuel_rate_lph),
                flush=True)
        except (ValueError, IndexError):
            print("ignored input: %r" % text, flush=True)


def main():
    parser = argparse.ArgumentParser(description="Fake ELM327 OBD2 adapter over TCP.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--fuel", type=float, default=63.0, help="static fuel %%")
    parser.add_argument("--speed", type=int, default=0)
    parser.add_argument("--rpm", type=int, default=0)
    parser.add_argument("--load", type=float, default=25.0)
    parser.add_argument("--throttle", type=float, default=15.0)
    parser.add_argument("--oil-temp", type=float, default=75.0)
    parser.add_argument("--intake-temp", type=float, default=35.0)
    parser.add_argument("--fuel-cycle", type=float, default=None, dest="fuel_cycle",
                        metavar="SECONDS", help="sawtooth fuel 100..0 over N seconds")
    parser.add_argument("--stdin", action="store_true",
                        help="read live values from stdin (number=fuel, speed/rpm/rate N)")
    args = parser.parse_args()

    global _PROCESS_START
    _PROCESS_START = time.monotonic()

    STATE.fuel_pct = max(0.0, min(100.0, args.fuel))
    STATE.speed_kmh = args.speed
    STATE.rpm = args.rpm
    STATE.load_pct = args.load
    STATE.throttle_pct = args.throttle
    STATE.oil_temp_c = args.oil_temp
    STATE.intake_temp_c = args.intake_temp
    if args.fuel_cycle:
        STATE.start_cycle(args.fuel_cycle)

    if args.stdin:
        threading.Thread(target=stdin_loop, daemon=True).start()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.host, args.port))
    server.listen(4)
    print("ELM327 simulator listening on %s:%d (fuel=%.1f%%)" % (
        args.host, args.port, STATE.current_fuel()), flush=True)

    try:
        while True:
            conn, addr = server.accept()
            print("client %s connected" % (addr,), flush=True)
            threading.Thread(target=client_loop, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("shutting down", flush=True)
    finally:
        server.close()


_PROCESS_START = time.monotonic()

if __name__ == "__main__":
    main()
