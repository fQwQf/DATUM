"""Exercise both directions of the Box RS-485 fixture with two local Linux TTYs."""
import argparse
from contextlib import contextmanager, ExitStack
import fcntl
import json
import os
import random
import select
import struct
import sys
import termios
import time
import tty
import zlib

# Linux uapi: struct serial_rs485, SER_RS485_ENABLED and SER_RS485_RTS_ON_SEND.
GET_RS485 = 0x542E
SET_RS485 = 0x542F


@contextmanager
def port(path, speed, mode):
    fd = os.open(path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    original = None
    rs485 = None
    try:
        original = termios.tcgetattr(fd)
        tty.setraw(fd, termios.TCSANOW)
        raw = termios.tcgetattr(fd)
        raw[2] = (raw[2] | termios.CLOCAL | termios.CREAD) & ~termios.CRTSCTS
        raw[4] = raw[5] = getattr(termios, f"B{speed}")
        termios.tcsetattr(fd, termios.TCSANOW, raw)
        if mode == "kernel-rts":
            rs485 = fcntl.ioctl(fd, GET_RS485, bytes(32))
            fcntl.ioctl(fd, SET_RS485, struct.pack("=8I", 3, 0, 0, 0, 0, 0, 0, 0))
            flags, = struct.unpack_from("=I", fcntl.ioctl(fd, GET_RS485, bytes(32)))
            if flags & 7 != 3:
                raise OSError("driver did not enable active-high transmit direction")
        termios.tcflush(fd, termios.TCIOFLUSH)
        yield fd
    finally:
        try:
            if rs485 is not None:
                fcntl.ioctl(fd, SET_RS485, rs485)
        finally:
            try:
                if original is not None:
                    termios.tcsetattr(fd, termios.TCSANOW, original)
            finally:
                os.close(fd)


def exchange(sender, receiver, frame, timeout):
    deadline = time.monotonic() + timeout
    pending = memoryview(frame)
    while pending:
        if not select.select([], [sender], [], max(0, deadline - time.monotonic()))[1]:
            return "write_timeout"
        pending = pending[os.write(sender, pending):]
    received = bytearray()
    while len(received) < len(frame):
        if not select.select([receiver], [], [], max(0, deadline - time.monotonic()))[0]:
            return "read_timeout"
        data = os.read(receiver, len(frame) - len(received))
        if not data:
            raise OSError("serial endpoint disconnected")
        received.extend(data)
    return "ok" if received == frame else "mismatch"


def test(args, speed):
    result = {"baud": speed, "requested_rounds": args.rounds, "box_to_peer": 0,
              "peer_to_box": 0, "status": "ok"}
    try:
        with ExitStack() as stack:
            a = stack.enter_context(port(args.box, speed, args.box_direction))
            b = stack.enter_context(port(args.peer, speed, args.peer_direction))
            for sequence in range(args.rounds):
                for direction, (sender, receiver, key) in enumerate(
                        [(a, b, "box_to_peer"), (b, a, "peer_to_box")]):
                    seed = sequence * 2 + direction
                    body = struct.pack(">2sBI", b"BX", direction, sequence)
                    body += random.Random(seed).randbytes(64)
                    frame = body + struct.pack(">I", zlib.crc32(body))
                    status = exchange(sender, receiver, frame, 1.0)
                    if status != "ok":
                        result.update(status=status, direction=key, failed_sequence=sequence)
                        return result
                    result[key] += 1
                    time.sleep(0.002)
    except (OSError, termios.error) as error:
        result.update(status="port_error", detail=str(error))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("box", help="3.3 V UART wired to bench J1")
    parser.add_argument("peer", help="independent isolated RS-485 peer adapter")
    parser.add_argument("--box-direction", choices=["kernel-rts", "auto"], default="kernel-rts")
    parser.add_argument("--peer-direction", choices=["kernel-rts", "auto"], default="auto")
    parser.add_argument("--rounds", type=int, default=100)
    args = parser.parse_args()
    if not 1 <= args.rounds <= 1000000:
        parser.error("--rounds must be in 1..1000000")
    if os.path.exists(args.box) and os.path.exists(args.peer) and os.path.samefile(args.box, args.peer):
        parser.error("select two distinct serial ports")
    results = [test(args, speed) for speed in (115200, 500000)]
    print(json.dumps(results, indent=2))
    return int(any(row["status"] != "ok" for row in results))


if __name__ == "__main__":
    sys.exit(main())
