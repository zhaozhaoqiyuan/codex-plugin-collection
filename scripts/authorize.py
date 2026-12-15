"""Open official app connection pages one at a time; never handle passwords."""
import argparse
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import threading
import time
from urllib.parse import urlparse
import webbrowser

ROOT = Path(__file__).resolve().parent.parent


class AppServer:
    def __init__(self, executable):
        self.process = subprocess.Popen([executable, 'app-server'], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                        text=True, encoding='utf-8')
        self.messages = queue.Queue()
        self.request_id = 0
        threading.Thread(target=self.read, daemon=True).start()
        try:
            self.call('initialize', {'clientInfo': {'name': 'plugin_collection_authorizer', 'version': '1.1.0'},
                                     'capabilities': {'experimentalApi': True}})
            self.process.stdin.write(json.dumps({'method': 'initialized'}) + '\n')
            self.process.stdin.flush()
        except BaseException:
            self.close()
            raise

    def read(self):
        for line in self.process.stdout:
            self.messages.put(line)
        self.messages.put(None)

    def call(self, method, params):
        self.request_id += 1
        self.process.stdin.write(json.dumps({'id': self.request_id, 'method': method, 'params': params}) + '\n')
        self.process.stdin.flush()
        deadline = time.monotonic() + 90
        while True:
            try:
                line = self.messages.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                raise RuntimeError('Official app metadata request timed out. Check login/network and retry.') from None
            if line is None:
                raise RuntimeError('Codex app-server closed before returning app metadata.')
            message = json.loads(line)
            if message.get('id') == self.request_id:
                if 'error' in message:
                    raise RuntimeError('Official app API returned an error; update/login to Codex and retry.')
                return message['result']

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()


def connection_url(url):
    parsed = urlparse(url or '')
    if parsed.scheme != 'https' or parsed.hostname != 'chatgpt.com' or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError('The official API did not supply an HTTPS ChatGPT connection page.')
    return url


def open_connection(url):
    url = connection_url(url)
    if os.name == 'nt':
        candidates = [shutil.which('msedge')]
        for variable in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA'):
            if os.environ.get(variable):
                candidates.append(str(Path(os.environ[variable]) / 'Microsoft/Edge/Application/msedge.exe'))
        for candidate in candidates:
            if candidate and Path(candidate).is_file():
                subprocess.Popen([candidate, '--start-maximized', '--new-tab', url],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 creationflags=subprocess.CREATE_NO_WINDOW)
                return
    if not webbrowser.open(url, new=2):
        raise RuntimeError('No browser could be opened. Open the official ChatGPT Plugins page manually.')


def authorize(catalog, executable, preview=False):
    names = {}
    for plugin in sorted(catalog, key=lambda item: len(item.get('appIds', [])) != 1):
        for app_id in plugin.get('authorizationAppIds', []):
            names.setdefault(app_id, plugin['displayName'])
    if preview:
        for name in names.values():
            print('Check connection; open official page only if needed: ' + name)
        return []
    client = AppServer(executable)
    results = []
    try:
        metadata = client.call('app/read', {'appIds': list(names), 'includeTools': False})
        apps = {app['id']: app for app in metadata['apps']}

        def available():
            snapshot = client.call('app/installed', {'forceRefresh': True})
            return {app['id'] for app in snapshot['apps'] if app.get('callable')}

        ready = available()
        for app_id, name in names.items():
            app = apps.get(app_id)
            name = app.get('name', name) if app else name
            if app_id in ready:
                print('Already usable; skipped: ' + name, flush=True)
                results.append({'appId': app_id, 'name': name, 'status': 'available'})
                continue
            try:
                url = connection_url(app.get('installUrl') if app else None)
            except (ValueError, TypeError):
                print('No official connection page available; manual setup: ' + name, flush=True)
                results.append({'appId': app_id, 'name': name, 'status': 'manual'})
                continue
            print('\nOpening official connection page: ' + name, flush=True)
            print('If shown, click Connect, then finish sign-in/consent in the browser.', flush=True)
            open_connection(url)
            while True:
                answer = input('Enter = recheck and continue when usable; s = skip; r = reopen; q = stop: ').strip().lower()
                if answer == 'q':
                    results.append({'appId': app_id, 'name': name, 'status': 'stopped'})
                    return results
                if answer == 's':
                    results.append({'appId': app_id, 'name': name, 'status': 'skipped'})
                    break
                if answer == 'r':
                    open_connection(url)
                    continue
                ready = available()
                if app_id in ready:
                    print('Official runtime reports the app usable: ' + name, flush=True)
                    results.append({'appId': app_id, 'name': name, 'status': 'available'})
                    break
                print('Not yet usable in Codex. Finish browser setup, or press s to skip.', flush=True)
    finally:
        client.close()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('--plugin', action='append')
    args = parser.parse_args()
    executable = shutil.which('codex')
    if not executable and not args.preview:
        raise SystemExit('Codex CLI is missing from PATH.')
    catalog = json.loads((ROOT / 'catalog.json').read_text('utf-8'))['plugins']
    if args.plugin:
        unknown = set(args.plugin) - {plugin['name'] for plugin in catalog}
        if unknown:
            parser.error('Unknown plugin: ' + ', '.join(sorted(unknown)))
        catalog = [plugin for plugin in catalog if plugin['name'] in args.plugin]
    results = authorize(catalog, executable, args.preview)
    if not args.preview:
        report = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))) / ('plugin-authorization-report-' + time.strftime('%Y%m%d-%H%M%S') + '.json')
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps({'results': results}, ensure_ascii=False, indent=2) + '\n', 'utf-8')
        print('Connection report: ' + str(report))


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nConnection setup stopped. Installed plugins are kept.')
        sys.exit(130)
    except (RuntimeError, OSError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
