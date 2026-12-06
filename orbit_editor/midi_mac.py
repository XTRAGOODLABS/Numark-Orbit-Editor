"""CoreMIDI transport via python-rtmidi; same port interface as midi_win."""
import queue
import threading
import time

QUIET_AFTER_RECEIVE = 0.5
QUIET_AFTER_SHORT = 0.15
DEFAULT_PORT_NAME = "ORBIT"

class MidiError(Exception):
    pass

def _backend():
    import rtmidi
    return rtmidi

def list_ports(winmm=None):
    try:
        r = _backend()
        return r.MidiIn().get_ports(), r.MidiOut().get_ports()
    except Exception as e:
        raise MidiError(str(e)) from e

def find_port(names, needle=DEFAULT_PORT_NAME):
    return next((i for i,n in enumerate(names) if n and needle.upper() in n.upper()), None)

def open_orbit(winmm=None, needle=DEFAULT_PORT_NAME):
    ins, outs = list_ports()
    i, o = find_port(ins, needle), find_port(outs, needle)
    if i is None or o is None:
        raise MidiError(f"MIDI port '{needle}' not found")
    return MacMidiPort(i,o)

class MacMidiPort:
    def __init__(self, in_index, out_index, winmm=None):
        self._in = self._out = None
        self._messages = queue.Queue()
        self._lock = threading.Lock()
        self._last_receive = self._last_short = 0
        self.on_short = None
        self._closed = False
        try:
            r = _backend()
            if in_index is not None:
                self._in = r.MidiIn()
                self._in.ignore_types(sysex=False,timing=False,active_sense=True)
                self._in.open_port(in_index)
                self._in.set_callback(self._callback)
            if out_index is not None:
                self._out = r.MidiOut()
                self._out.open_port(out_index)
        except Exception as e:
            self.close()
            raise MidiError(str(e)) from e
    def _callback(self,event,unused=None):
        if self._closed:
            return
        data = bytes(event[0])
        if not data:
            return
        if data[0] == 0xf0 and data[-1] == 0xf7:
            self._last_receive = time.monotonic()
            self._messages.put(data)
        elif self.on_short and data[0] != 0xf0:
            padded = (list(data)+[0,0])[:3]
            self.on_short(*padded)
    def _send(self,data):
        if self._closed or self._out is None:
            raise MidiError("MIDI output unavailable")
        try:
            self._out.send_message(list(data))
        except Exception as e:
            raise MidiError(str(e)) from e
    def send(self,data):
        data = bytes(data)
        if len(data)<2 or data[0]!=0xf0 or data[-1]!=0xf7:
            raise MidiError("Expected complete SysEx")
        with self._lock:
            delay=max(self._last_receive+QUIET_AFTER_RECEIVE,self._last_short+QUIET_AFTER_SHORT)-time.monotonic()
            if delay>0:
                time.sleep(delay)
            self._send(data)
    def send_short(self,status,data1=0,data2=0):
        count=1 if status>=0xf8 or status in (0xf6,0xf7) else 2 if status in (0xf1,0xf3) or status&0xf0 in (0xc0,0xd0) else 3
        with self._lock:
            self._send([status,data1,data2][:count])
            self._last_short=time.monotonic()
    def receive(self,timeout):
        try:
            return self._messages.get(timeout=max(0,timeout))
        except queue.Empty:
            return None
    def drain(self):
        while True:
            try:self._messages.get_nowait()
            except queue.Empty:return
    def close(self):
        self._closed=True
        if self._in is not None:
            self._in.cancel_callback()
            self._in.close_port()
            self._in=None
        if self._out is not None:
            self._out.close_port()
            self._out=None
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()

WinMidiPort = MacMidiPort  # compatibility with existing sequencer's injection point
