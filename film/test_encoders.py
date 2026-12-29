"""Check the film commands without a GPU, Windows or FFmpeg."""
import sys
import unittest
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
from unittest.mock import Mock, patch


class EncoderTests(unittest.TestCase):
    @patch('time.time', side_effect=[0, 1])
    @patch('builtins.print')
    @patch('subprocess.Popen')
    def encode(self, script, args, status, start, report, clock):
        # Skip exposure samples for the banner and use one synthetic frame for the proxy.
        film = SimpleNamespace(
            Stage=Mock(), Track=Mock(), Bar=Mock(), frame=Mock(return_value=b''),
            J={}, TH={}, LAY='', open=Mock(), json=Mock(),
        )
        film.json.load.return_value = {'palette': {'top': [0] * 4, 'bottom': [0] * 4}}
        encoder = start.return_value
        encoder.wait.return_value = encoder.returncode = status
        path = Path(__file__).parent / 'src' / script
        with patch.dict(sys.modules, film=film, ctypes=Mock()), patch.object(sys, 'path', sys.path.copy()):
            with patch.object(sys, 'argv', [script, 'out.mp4', *args]):
                try:
                    run_path(str(path))
                    code = 0
                except SystemExit as exc:
                    code = exc.code
        encoder.stdin.close.assert_called_once()
        encoder.wait.assert_called_once()
        self.assertEqual(code, status)
        if status:
            report.assert_not_called()
        elif script == 'proxy.py':
            report.assert_called_once()

    def test_exit_status(self):
        for script, args in [('banner.py', ['0']), ('proxy.py', ['320', '1', '0', '0.02'])]:
            for status in (0, 7):
                with self.subTest(script=script, status=status):
                    self.encode(script, args, status)


if __name__ == '__main__':
    unittest.main()
