"""New version on the header and /upgrade, without ever touching the user's own changes."""
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from vekor_cli.chat import __version__, updates
from vekor_cli.chat.history import ChatStore
from vekor_cli.chat.terminal import Terminal
from test_terminal_settings import Screen


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def terminal(self):
        return Terminal(self.root, 'main', ChatStore(self.root), None)

    def submit(self, terminal, text):
        terminal.draft = text
        return terminal.submit()

    def git(self, folder, *arguments):
        subprocess.run(['git', '-C', str(folder), '-c', 'user.name=t', '-c', 'user.email=t@t', *arguments],
                       check=True, capture_output=True)

    def clone(self):
        """A published vekor at 1.0.0, a clone of it, and then 1.1.0 published."""
        origin, copy = self.root / 'origin', self.root / 'copy'
        (origin / 'vekor_cli').mkdir(parents=True)
        (origin / 'pyproject.toml').write_text('')
        (origin / 'vekor_cli/__init__.py').write_text('__version__ = "1.0.0"\n')
        self.git(self.root, 'init', '-q', '-b', 'main', str(origin))
        self.git(origin, 'add', '.')
        self.git(origin, 'commit', '-qm', 'a')
        self.git(self.root, 'clone', '-q', str(origin), str(copy))
        (origin / 'vekor_cli/__init__.py').write_text('__version__ = "1.1.0"\n')
        self.git(origin, 'commit', '-qam', 'b')
        return copy

    def test_versions_compare_by_number_and_reject_anything_else(self):
        self.assertTrue(updates.newer('0.10.0', '0.9.9'))
        self.assertFalse(updates.newer('0.13', '0.13.0'))
        self.assertFalse(updates.newer('0.12.9', '0.13.0'))
        self.assertFalse(updates.newer('1.0; rm', '0.13.0'))

    def test_the_newest_version_comes_from_the_published_code(self):
        real = (Path(updates.__file__).parents[2] / updates.VERSION_FILE).read_bytes()
        with patch('vekor_cli.chat.updates.urlopen', return_value=io.BytesIO(real)) as request:
            self.assertEqual(updates.latest_version(), __version__)
        self.assertIn('Dalistor/vekor-driven/main/', request.call_args.args[0].full_url)
        for answer in ({'return_value': io.BytesIO(b'<html>')}, {'side_effect': OSError('sem rede')}):
            with patch('vekor_cli.chat.updates.urlopen', **answer), self.assertRaises(RuntimeError):
                updates.latest_version()

    def test_a_clean_clone_is_updated(self):
        copy = self.clone()
        current = updates.installation(copy)
        self.assertEqual((current.kind, updates.obstacle(current)), ('git', ''))
        updates.install('1.1.0', current)
        self.assertEqual(updates.installed_version(current), '1.1.0')
        with self.assertRaisesRegex(RuntimeError, 'versão anterior'):
            updates.install('9.0.0', current)

    def test_changes_and_other_branches_are_left_alone(self):
        copy = self.clone()
        current = updates.installation(copy)
        self.git(copy, 'switch', '-qc', 'minha')
        self.assertIn('ramo main', updates.obstacle(current))
        self.git(copy, 'switch', '-q', 'main')
        (copy / 'pyproject.toml').write_text('meu')
        self.assertIn('não salvas', updates.obstacle(current))
        with self.assertRaises(RuntimeError):
            updates.install('1.1.0', current)
        self.assertEqual((copy / 'pyproject.toml').read_text(), 'meu')
        self.assertEqual(updates.installed_version(current), '1.0.0')

    def test_uv_and_pipx_copies_use_their_own_tool(self):
        for receipt, kind in (('uv-receipt.toml', 'uv'), ('pipx_metadata.json', 'pipx')):
            prefix = self.root / kind
            prefix.mkdir()
            self.assertEqual(updates.installation(prefix, prefix).kind, '')
            (prefix / receipt).write_text('')
            current = updates.installation(prefix, prefix)
            self.assertEqual((current.kind, updates.obstacle(current)), (kind, ''))
            with patch('vekor_cli.chat.updates.subprocess.run', side_effect=[Mock(returncode=0), Mock(stdout='9.9.9\n')]) as run:
                updates.install('9.9.9', current)
            self.assertEqual(run.call_args_list[0].args[0], updates.TOOLS[kind])
        self.assertTrue(updates.obstacle(updates.Installation()))

    def test_header_shows_the_version_and_the_available_update(self):
        terminal = self.terminal()
        for size in ((30, 100), (24, 80), (14, 44)):
            for available in ('', '9.9.9'):
                terminal.update_available = available
                screen = Screen(size)
                terminal.view.draw(screen, terminal)
                self.assertIn(f'v{__version__}', screen.text())
                shown = f'v{__version__} → 9.9.9' + (' · /upgrade' if size[1] >= 80 else '')
                (self.assertIn if available else self.assertNotIn)(shown, screen.text())

    def test_command_checks_then_updates_only_when_it_is_safe(self):
        terminal = self.terminal()
        with patch('vekor_cli.chat.terminal.threading.Thread') as thread:
            self.assertIsNone(self.submit(terminal, '/upgrade'))
            thread.assert_called_once()
        for event, text in (((__version__, '', True), 'mais recente'), (('', 'sem rede', True), 'sem rede'),
                            (('9.9.9', '', False), '/upgrade instala')):
            terminal.ui_events.put(('update_checked', event))
            terminal.drain_events()
            self.assertIn(text, terminal.notice)
        with patch('vekor_cli.chat.terminal.updates.obstacle', return_value='há mudanças'):
            self.assertIsNone(self.submit(terminal, '/upgrade'))
            self.assertIn('há mudanças', terminal.notice)
        with patch('vekor_cli.chat.terminal.updates.obstacle', return_value=''):
            terminal.busy = True
            self.assertIsNone(self.submit(terminal, '/upgrade'))
            self.assertIn('Aguarde', terminal.notice)
            terminal.busy = False
            self.assertEqual(self.submit(terminal, '/upgrade'), 'upgrade')
        self.assertIsNone(self.submit(terminal, '/upgrade já'))
        self.assertIn('sem texto', terminal.notice)
        self.assertFalse(terminal.chat['messages'])

    def test_failure_returns_to_the_chat_and_success_says_how_to_reopen(self):
        terminal = self.terminal()
        terminal.update_available = '9.9.9'
        with patch('vekor_cli.chat.terminal.curses'), patch('vekor_cli.chat.terminal.keyboard_protocol'), \
                patch('builtins.print'), patch('builtins.input', return_value=''), \
                patch('vekor_cli.chat.terminal.updates.install') as install:
            farewell = terminal.run_upgrade(Mock())
            install.side_effect = RuntimeError('git falhou')
            self.assertIsNone(terminal.run_upgrade(Mock()))
        self.assertIn('vekor chat ' + str(self.root), farewell)
        self.assertIn('Erro na atualização: git falhou', terminal.notice)

    def test_automatic_check_can_be_turned_off_and_does_not_repeat(self):
        terminal = self.terminal()
        with patch('vekor_cli.chat.terminal.threading.Thread') as thread:
            with patch.dict(os.environ, {'VEKOR_UPDATE_CHECK': 'off'}):
                terminal.request_update_check()
                thread.assert_not_called()
            with patch.dict(os.environ, {'VEKOR_UPDATE_CHECK': ''}):
                terminal.request_update_check()
                terminal.update_checking = False
                terminal.request_update_check()
                thread.assert_called_once()


if __name__ == '__main__':
    unittest.main()
