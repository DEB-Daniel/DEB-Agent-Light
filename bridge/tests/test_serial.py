"""Lampe per USB-Kabel, mit einem nachgemachten Anschluss statt echter Hardware."""
import asyncio
import json

from agent_light import sinks_serial
from agent_light.engine import Engine
from agent_light.server import Hub


class FakePort:
    def __init__(self, answer=b'{"type":"hello","device":"esp32","id":"agent-light-ab12","leds":20}\n'):
        self.answer, self.sent, self.closed, self.in_waiting = answer, [], False, 0
        self.unplugged = False

    def write(self, data):
        if self.unplugged:
            raise OSError("Kabel gezogen")
        self.sent.append(data)

    def readline(self):
        return self.answer

    def close(self):
        self.closed = True


def states(port):
    return [json.loads(m)["light"]["state"] for m in port.sent if b'"frame"' in m]


def test_lamp_gets_state_changes_and_no_project_names():
    async def run():
        hub, port = Hub(Engine()), FakePort()
        lamp = sinks_serial.SerialLamp(hub, opener=lambda name: port)
        task = asyncio.create_task(lamp.try_once("COM6"))
        await asyncio.sleep(0.3)
        assert [d["port"] for d in hub.devices.values()] == ["COM6"]
        hub.engine.set("agent:claude:1", "agent_waiting", "geheimes-projekt")
        await asyncio.sleep(0.3)
        assert states(port) == ["idle", "agent_waiting"]
        assert not any(b"geheimes" in m for m in port.sent)
        port.unplugged = True
        hub.engine.set("agent:claude:1", "agent_working")
        try:
            await asyncio.wait_for(task, 2)
        except OSError:
            pass
        assert port.closed and not hub.devices
    asyncio.run(run())


def test_other_devices_are_left_alone(monkeypatch):
    monkeypatch.setattr(sinks_serial, "HELLO_S", 0.01)
    monkeypatch.setattr(sinks_serial.time, "monotonic", iter(x / 2 for x in range(1000)).__next__)
    lamp = sinks_serial.SerialLamp(Hub(Engine()))
    assert lamp._handshake(FakePort(answer=b"G-Code ok\n")) is None


def test_busy_port_does_not_block_the_next_one():
    async def run():
        hub, port = Hub(Engine()), FakePort()

        def opener(name):
            if name == "COM3":
                raise OSError("Zugriff verweigert")
            return port
        lamp = sinks_serial.SerialLamp(hub, opener=opener, finder=lambda s: ["COM3", "COM6"])
        task = asyncio.create_task(lamp.round())
        await asyncio.sleep(0.3)
        assert [d["port"] for d in hub.devices.values()] == ["COM6"]
        task.cancel()
    asyncio.run(run())


def test_port_without_lamp_is_asked_again(monkeypatch):
    """Erst die Bridge starten, dann das Board flashen: die Lampe muss trotzdem gefunden werden."""
    monkeypatch.setattr(sinks_serial, "ASK_AGAIN_S", 0)
    asked = []
    lamp = sinks_serial.SerialLamp(Hub(Engine()), opener=lambda n: asked.append(n) or FakePort(),
                                   finder=lambda s: ["COM6"])
    monkeypatch.setattr(lamp, "_handshake", lambda port: None)

    async def run():
        await lamp.round()
        await lamp.round()
    asyncio.run(run())
    assert asked == ["COM6", "COM6"]


def test_parse_hello():
    assert sinks_serial.parse_hello(b"Agent Light 0.2.0\r\n") is None
    assert sinks_serial.parse_hello(b"5\n") is None
    assert sinks_serial.parse_hello(b'{"type":"hello","device":"esp32"}\n')["device"] == "esp32"
