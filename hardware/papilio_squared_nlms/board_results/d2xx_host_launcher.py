"""Run papilio_sqnlms_host.py unchanged, but over the FTDI D2XX API on FT2232 channel B.

On HsmPc1 only FT2232 channel A (the JTAG channel) has a VCP COM port (COM9);
channel B (the Papilio Pro UART) has no COM port, so pyserial cannot reach it.
This launcher replaces serial.Serial with a minimal D2XX-backed port.
usage: python d2xx_host_launcher.py <host script> <host args...>
"""
import ctypes, sys, time, runpy
from ctypes import wintypes

_d = ctypes.WinDLL(r"C:\Windows\System32\ftd2xx.dll")

class D2xxSerial:
    def __init__(self, port, baud, timeout=5):
        self.timeout = timeout
        self.h = ctypes.c_void_p()
        st = _d.FT_OpenEx(b"Dual RS232 B", 2, ctypes.byref(self.h))
        if st != 0:
            raise SystemExit(f"FT_OpenEx('Dual RS232 B') failed, status {st}")
        _d.FT_ResetDevice(self.h)
        _d.FT_SetBaudRate(self.h, int(baud))
        _d.FT_SetDataCharacteristics(self.h, 8, 0, 0)
        _d.FT_SetFlowControl(self.h, 0, 0, 0)
        _d.FT_SetTimeouts(self.h, 100, 1000)
        self.port = "D2XX 'Dual RS232 B' (FT2232 channel B)"
    def reset_input_buffer(self):
        _d.FT_Purge(self.h, 1)
    def write(self, data):
        n = wintypes.DWORD()
        st = _d.FT_Write(self.h, bytes(data), len(data), ctypes.byref(n))
        if st != 0:
            raise IOError(f"FT_Write status {st}")
        return n.value
    def read(self, k):
        out = b""
        t_end = time.perf_counter() + (self.timeout or 0)
        while len(out) < k:
            q = wintypes.DWORD()
            _d.FT_GetQueueStatus(self.h, ctypes.byref(q))
            if q.value:
                want = min(q.value, k - len(out))
                buf = ctypes.create_string_buffer(want)
                got = wintypes.DWORD()
                _d.FT_Read(self.h, buf, want, ctypes.byref(got))
                out += buf.raw[:got.value]
                continue
            if time.perf_counter() > t_end:
                break
            time.sleep(0.0005)
        return out
    def close(self):
        _d.FT_Close(self.h)

class _SerialModule:
    Serial = D2xxSerial

sys.modules["serial"] = _SerialModule
script = sys.argv[1]
sys.argv = [script] + sys.argv[2:]
print(f"[launcher] host I/O via FTDI D2XX, device 'Dual RS232 B' (FT2232 channel B, Papilio UART); pyserial COM port not used")
runpy.run_path(script, run_name="__main__")
