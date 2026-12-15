"""Install the snapshot through Codex's supported plugin commands."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = 'codex-plugin-collection'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['all', 'bundled'], default='all')
    parser.add_argument('--preview', action='store_true', help='Show commands without making changes')
    parser.add_argument('--authorize', action='store_true', help='After installation, open official connection pages sequentially')
    parser.add_argument('--plugin', action='append', help='Install only this exact original technical name (repeatable)')
    parser.add_argument('--timeout', type=int, default=90, help='Seconds allowed per Codex command')
    parser.add_argument('--report', type=Path, help='Save the installation report at this path')
    args = parser.parse_args()
    catalog = json.loads((ROOT / 'catalog.json').read_text('utf-8'))['plugins']
    if args.plugin:
        unknown = set(args.plugin) - {p['name'] for p in catalog}
        if unknown:
            parser.error('Unknown plugin: ' + ', '.join(sorted(unknown)))
        catalog = [p for p in catalog if p['name'] in args.plugin]
    checksums = json.loads((ROOT / 'SHA256SUMS.json').read_text('utf-8'))
    for relative, expected in checksums.items():
        file = (ROOT / relative).resolve()
        if ROOT not in file.parents or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise SystemExit('Snapshot integrity check failed: ' + relative)
    codex = shutil.which('codex')
    if not codex and not args.preview:
        raise SystemExit('Codex CLI is missing from PATH. Install it with: npm install -g @openai/codex')
    if args.authorize and args.mode == 'all' and not args.preview:
        login = subprocess.run([codex, 'login', 'status'], capture_output=True, timeout=args.timeout)
        if login.returncode != 0:
            print('Sign in to Codex first; its official login opens in your browser.', flush=True)
            if subprocess.run([codex, 'login']).returncode != 0:
                raise SystemExit('Codex login did not complete. Run again after signing in.')
    results = []

    def run(arguments):
        print('> codex ' + ' '.join(arguments), flush=True)
        if args.preview:
            return 'preview', ''
        try:
            process = subprocess.run([codex, *arguments], capture_output=True, text=True,
                                     encoding='utf-8', errors='replace', timeout=args.timeout)
            output = (process.stdout + process.stderr).strip()
            if output:
                print(output, flush=True)
            return ('installed' if process.returncode == 0 else 'failed'), output
        except subprocess.TimeoutExpired:
            return 'failed', 'Codex command timed out; retry after checking login/network.'

    local = [p for p in catalog if p['distribution'] == 'bundled']
    if local:
        status, detail = run(['plugin', 'marketplace', 'add', str(ROOT)])
        if status == 'failed':
            results.extend(dict(name=p['name'], displayName=p['displayName'], status='failed',
                                detail='Marketplace registration failed: ' + detail) for p in local)
        else:
            for plugin in local:
                status, detail = run(['plugin', 'add', plugin['name'] + '@' + MARKETPLACE])
                results.append(dict(name=plugin['name'], displayName=plugin['displayName'], status=status, detail=detail))
    for plugin in catalog:
        if plugin['distribution'] == 'bundled':
            continue
        if plugin['distribution'] == 'official-install' and args.mode == 'all':
            status, detail = run(['plugin', 'add', plugin['name'] + '@' + plugin['sourceMarketplace']])
        else:
            status = 'manual'
            detail = ('Available from the official Plugins directory; install by original display name.'
                      if plugin['distribution'] == 'official-install' else
                      'Supplied by the official desktop app/runtime. Restore by reinstalling/updating the app.')
        results.append(dict(name=plugin['name'], displayName=plugin['displayName'], status=status, detail=detail))
    if args.preview:
        print('Preview only. No Codex configuration was changed.')
        return 0
    report = args.report or Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))) / ('plugin-collection-report-' + time.strftime('%Y%m%d-%H%M%S') + '.json')
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({'results': results}, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    failed = sum(p['status'] == 'failed' for p in results)
    installed = sum(p['status'] == 'installed' for p in results)
    manual = sum(p['status'] == 'manual' for p in results)
    print(f'Installed: {installed}; failed: {failed}; manual/official desktop: {manual}')
    print('Report: ' + str(report))
    print('Service accounts still need their own login. Restart Codex and check the Plugins page.')
    if args.authorize:
        print('Starting sequential official connection setup...', flush=True)
        auth_arguments = [sys.executable, str(ROOT / 'scripts/authorize.py')]
        for name in args.plugin or []:
            auth_arguments.extend(['--plugin', name])
        auth_result = subprocess.run(auth_arguments, check=False)
        if auth_result.returncode != 0:
            return auth_result.returncode
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
