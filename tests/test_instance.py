import ctypes
import sys
from unittest.mock import Mock
from uuid import uuid4

import pytest

from core.platform import instance_event


def test_instance_notification(monkeypatch):
    kernel = Mock()
    monkeypatch.setattr(ctypes, "WinDLL", Mock(return_value=kernel), raising=False)
    monkeypatch.setattr(ctypes, "get_last_error", Mock(side_effect=[0, 183]), raising=False)
    kernel.CreateEventW.side_effect = [123, 456]
    kernel.WaitForSingleObject.side_effect = [258, 0]

    with instance_event() as requested:
        assert not requested()
        with instance_event() as other:
            assert other is None
            kernel.SetEvent.assert_called_once_with(456)
        kernel.CloseHandle.assert_called_once_with(456)
        assert requested()
        kernel.WaitForSingleObject.assert_called_with(123, 0)
    kernel.CloseHandle.assert_called_with(123)


@pytest.mark.skipif(sys.platform != "win32", reason="Requires Windows kernel events")
def test_windows_event_resets_and_releases():
    name = rf"Local\LOLauncher.Test.{uuid4()}"
    with instance_event(name) as requested:
        assert not requested()
        with instance_event(name) as other:
            assert other is None
        assert requested()
        assert not requested()
    with instance_event(name) as fresh:
        assert not fresh()
