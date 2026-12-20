"""Windows tests. No network, inference or real desktop input required."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
import desktop as d
import engine

class TestLocal(unittest.TestCase):
    def test_model_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            names=['chat-00001-of-00002.gguf','chat-00002-of-00002.gguf',
                   'mmproj-chat.gguf','embedding.gguf','tiny.gguf','draft.gguf']
            for name in names:
                (Path(tmp)/name).touch()
            real=Path.stat
            def size(path,*args,**kw):
                stat=real(path,*args,**kw)
                if path.name.endswith('.gguf') and path.name!='tiny.gguf':
                    fake=Mock(wraps=stat)
                    fake.st_mode=stat.st_mode
                    fake.st_size=260_000_000
                    return fake
                return stat
            with patch.object(Path,'stat',size):
                self.assertEqual([p.name for p in engine.models([Path(tmp)])],names[:1])

    def test_bad_model_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            model=Path(tmp)/'test.gguf'
            server=Path(tmp)/'llama-server.exe'
            server.touch()
            model.write_bytes(b'fake')
            with self.assertRaises(ValueError):engine.validate(model,server)

    def test_unexpected_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            model=Path(tmp)/'test.gguf'
            model.write_bytes(b'GGUF')
            with self.assertRaises(ValueError):engine.validate(model,Path('wrong.exe'))

    def test_focus_requires_stability(self):
        with patch.object(d,'U') as u, patch.object(d.time,'sleep'):
            u.IsIconic.return_value=False
            u.GetForegroundWindow.side_effect=[8,2,2,8,2,2,2,2]
            d.focus(2)
            self.assertEqual(u.GetForegroundWindow.call_count,8)

    def test_no_focus_no_action(self):
        with patch.object(d,'U') as u, patch.object(d.time,'sleep'):
            u.GetForegroundWindow.return_value=9
            with self.assertRaises(RuntimeError):d.focus(2)
            u.mouse_event.assert_not_called()

    def driver(self):
        return d.Driver(None,{2:(5,'example','Window')},Mock(),Mock(return_value=False))

    def test_cancel(self):
        driver=self.driver()
        driver.cancel.set()
        with self.assertRaises(RuntimeError):driver.check(False)

    def test_reused_window(self):
        with patch.object(d,'pid',return_value=6):
            with self.assertRaises(RuntimeError):self.driver().check(False)

    def test_review_denied(self):
        driver=self.driver()
        self.assertTrue(driver.review)
        rows=[dict(kind='Button',name='Preview',handle=9,enabled=True,focus=False)]
        with patch.object(d,'pid',return_value=5),patch.object(d,'title',return_value='Window'), \
             patch.object(d,'native_rows',return_value=rows),patch.object(d,'message') as send, \
             patch.object(d,'decide',return_value=dict(action='click',id=1,text='')):
            self.assertIn('Stopped',d.direct(driver,'Click Preview'))
            driver.approve.assert_called_once()
            send.assert_not_called()

if __name__=='__main__':unittest.main()
