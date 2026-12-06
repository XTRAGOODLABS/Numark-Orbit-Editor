import unittest
from unittest.mock import patch
from orbit_editor import protocol, presets, midi_mac, device, sequencer

class FakeHandle:
    def __init__(self): self.sent = []
    def get_ports(self): return ["Numark ORBIT", "IAC Driver Bus 1"]
    def ignore_types(self, **kw): self.filter = kw
    def open_port(self, index): self.index = index
    def set_callback(self, callback): self.callback = callback
    def cancel_callback(self): pass
    def close_port(self): pass
    def send_message(self, msg): self.sent.append(msg)

class FakeRtMidi:
    MidiIn = MidiOut = FakeHandle

class PortTests(unittest.TestCase):
    def test_ports_and_messages(self):
        with patch.object(midi_mac, "_backend", return_value=FakeRtMidi()):
            with midi_mac.open_orbit() as port:
                notes = []
                port.on_short = lambda *m: notes.append(m)
                port._callback(([0xf8], 0))
                port._callback(([0x90, 36, 100], 0))
                self.assertEqual(notes, [(0xf8, 0, 0), (0x90, 36, 100)])
                port.send(protocol.READ_REQUEST)
                self.assertEqual(port._out.sent[-1], list(protocol.READ_REQUEST))
                dump = protocol.build_dump_message(protocol.factory_config())
                port._callback((list(dump), 0))
                self.assertEqual(port.receive(0), dump)
                port.send_short(0xf8)
                self.assertEqual(port._out.sent[-1], [0xf8])
    def test_extra_flags(self):
        config = protocol.factory_config()
        config.banks[0].knobs[0].extra_flags = 0x20
        dump = protocol.build_dump_message(config)
        self.assertEqual(protocol.build_dump_message(protocol.parse_message(dump)), dump)
        self.assertEqual(protocol.build_dump_message(presets.from_dict(presets.to_dict(config))), dump)
    def test_sequencer(self):
        seq = sequencer.Sequencer()
        seq.toggle_step(0, 0)
        seq.clock_message(sequencer.START)
        actions = []
        for _ in range(7):
            actions += seq.clock_message(sequencer.CLOCK)
        self.assertTrue(any(a[0] == "out" and a[1] & 0xf0 == 0x90 for a in actions))

if __name__ == "__main__": unittest.main()

class DrumFeatureTests(unittest.TestCase):
    def test_volume_and_pattern(self):
        seq = sequencer.Sequencer()
        seq.set_note(0, 52)
        seq.set_volume(0, 50)
        seq.toggle_step(0,0)
        seq.clock_message(sequencer.START)
        actions = seq.clock_message(sequencer.CLOCK)
        self.assertIn(("out", 0x99, 52, 50), actions)
        restored = sequencer.Sequencer()
        self.assertTrue(restored.load_dict(seq.to_dict()))
        self.assertEqual(restored.volumes[0],50)
        self.assertEqual(restored.notes[0],52)
    def test_live_pads_do_not_edit_steps(self):
        seq = sequencer.Sequencer()
        seq.set_live_pads(True)
        self.assertIn(("out", 0x99, 36, 100), seq.device_message(0x90, 36, 100))
        seq.device_message(0x80,36,0)
        self.assertFalse(seq.steps[0][0])
        self.assertIn(("out", 0x90, 48, 100), seq.device_message(0x90,40,100))
