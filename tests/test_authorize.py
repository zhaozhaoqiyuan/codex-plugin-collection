import importlib.util
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('authorize', Path(__file__).parents[1] / 'scripts/authorize.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AuthorizationTests(unittest.TestCase):
    def test_connection_urls_accept_only_official_https_host(self):
        self.assertEqual(module.connection_url('https://chatgpt.com/apps/a/id'), 'https://chatgpt.com/apps/a/id')
        for url in ['http://chatgpt.com/apps/a', 'https://chatgpt.com.evil.test/a', 'file:///tmp/a',
                    'https://user:password@chatgpt.com/a', 'https://chatgpt.com:444/a']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                module.connection_url(url)

    def test_pages_open_sequentially_and_completion_is_checked(self):
        client = Mock()
        client.call.side_effect = [
            {'apps': [{'id': 'a', 'name': 'Original A', 'installUrl': 'https://chatgpt.com/apps/a/a'},
                      {'id': 'b', 'name': 'Original B', 'installUrl': 'https://chatgpt.com/apps/b/b'}]},
            {'apps': []},
            {'apps': [{'id': 'a', 'callable': True}]},
            {'apps': [{'id': 'a', 'callable': True}, {'id': 'b', 'callable': True}]},
        ]
        catalog = [{'displayName': 'Package', 'authorizationAppIds': ['a', 'b']}]
        with patch.object(module, 'AppServer', return_value=client), patch.object(module, 'open_connection') as browser:
            def complete(_):
                self.assertEqual(browser.call_count, 1 if client.call.call_count == 2 else 2)
                return ''
            with patch('builtins.input', side_effect=complete):
                result = module.authorize(catalog, 'codex')
        self.assertEqual([row['status'] for row in result], ['available', 'available'])
        self.assertEqual(browser.call_count, 2)
        client.close.assert_called_once()

    def test_available_app_does_not_open_browser(self):
        client = Mock()
        client.call.side_effect = [{'apps': [{'id': 'a', 'name': 'A'}]}, {'apps': [{'id': 'a', 'callable': True}]}]
        with patch.object(module, 'AppServer', return_value=client), patch.object(module, 'open_connection') as browser:
            result = module.authorize([{'displayName': 'A', 'authorizationAppIds': ['a']}], 'codex')
        browser.assert_not_called()
        self.assertEqual(result[0]['status'], 'available')

    def test_stop_closes_client_without_opening_next_page(self):
        client = Mock()
        client.call.side_effect = [{'apps': [{'id': 'a', 'name': 'A', 'installUrl': 'https://chatgpt.com/apps/a/a'},
                                               {'id': 'b', 'name': 'B', 'installUrl': 'https://chatgpt.com/apps/b/b'}]},
                                   {'apps': []}]
        with patch.object(module, 'AppServer', return_value=client), patch.object(module, 'open_connection') as browser, patch('builtins.input', return_value='q'):
            result = module.authorize([{'displayName': 'Package', 'authorizationAppIds': ['a', 'b']}], 'codex')
        self.assertEqual(browser.call_count, 1)
        self.assertEqual(result[0]['status'], 'stopped')
        client.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
