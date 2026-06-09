import hid
import time

# Vendor/Product IDs for RCDAT‐6000‐110
VID = 0x20CE
PID = 0x0023

class RCDAT:
    def __init__(self):
        # Open the HID device
        self.dev = hid.device()
        self.dev.open(VID, PID)
        # Non‐blocking reads
        self.dev.set_nonblocking(1)

        # Flush any stale data on open
        time.sleep(0.05)
        while True:
            buf = self.dev.read(64, 50)  # (length=64, timeout_ms=50)
            if not buf:
                break

    def _send(self, opcode: int, ascii_payload: bytes) -> bytes:
        """
        Build a 65‐byte HID report:
          • report[0] = 0x00 (Report ID)
          • report[1] = opcode (0x29=SN?, 0x28=MN?, 0x2A=SCPI)
          • report[2:] = ascii_payload (e.g. b":SETATT 12.75\r"), padded to 65 bytes total
        Write it, wait ~100 ms, then read up to 64 bytes back.
        """
        report = bytearray([0x00, opcode]) + bytearray(ascii_payload)
        report += bytearray([0x00] * (65 - len(report)))
        self.dev.write(report)

        time.sleep(0.1)  # give device time to respond

        buf = self.dev.read(64, 500)  # (length=64, timeout_ms=500)
        return bytes(buf) if buf else b""

    def get_serial(self) -> str:
        """
        SN? → opcode 0x29, no payload.
        Response: [0x00, ASCII digits..., 0x00...]
        Extract ASCII from raw[1:] until first 0x00.
        """
        raw = self._send(0x29, b"")
        if not raw or len(raw) < 2:
            return ""
        out = []
        for b in raw[1:]:
            if b == 0:
                break
            out.append(chr(b))
        return "".join(out)

    def get_model(self) -> str:
        """
        MN? → opcode 0x28, no payload.
        Response: [0x00, ASCII letters..., 0x00...]
        Extract ASCII from raw[1:] until first 0x00.
        """
        raw = self._send(0x28, b"")
        if not raw or len(raw) < 2:
            return ""
        out = []
        for b in raw[1:]:
            if b == 0:
                break
            out.append(chr(b))
        return "".join(out)

    def set_attenuation(self, db: float) -> str:
        """
        SCPI: ":SETATT <value>\r"  (e.g. b":SETATT 12.75\r")
        → opcode 0x2A + ascii_payload.

        On success, the RCDAT may reply "SN" (or just "1" under USB‐interrupt); 
        on error it replies "ER..." or similar. We treat either "SN" or "1" as OK.
        Return "" on success; otherwise return the full text.
        """
        if db < 0 or db > 110 or (db * 4) % 1 != 0:
            return "ERROR: Atten must be 0.00–110.00 in 0.25 dB steps"

        scpi = f":SETATT {db:.2f}\r".encode("ascii")
        raw = self._send(0x2A, scpi)
        if not raw or len(raw) < 2:
            return "No response"

        txt = raw[1:].decode("ascii", errors="ignore").split("\x00", 1)[0].strip()
        if txt.upper().startswith("SN") or txt == "1":
            return ""  # success
        return txt     # real error

    def get_attenuation(self) -> str:
        """
        SCPI: ":ATT?\r"
        → opcode 0x2A + ascii_payload b":ATT?\r"

        Response: b"GNxx.xx" (plus padding). We drop "GN" and return "xx.xx".
        """
        scpi = b":ATT?\r"
        raw = self._send(0x2A, scpi)
        if not raw or len(raw) < 2:
            return ""
        txt = raw[1:].decode("ascii", errors="ignore").split("\x00", 1)[0]
        if txt.upper().startswith("GN"):
            return txt[2:]
        return txt

    def close(self):
        self.dev.close()

