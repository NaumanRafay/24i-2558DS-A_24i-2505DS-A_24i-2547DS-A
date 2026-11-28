"""Run with python bonus.py, then open http://127.0.0.1:8000."""
import argparse
import json
import multiprocessing as mp
import queue
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SCENARIOS = ['Delta Flood', 'Mountain Earthquake', 'Coastal Cyclone',
             'Urban Flash Flood', 'Landslide Corridor', 'Outbreak Camp']


def worker(case_id, family, day, events):
    try:
        from src.data_loader import verify, load_cases
        from src.validation import validate
        from src.campaign import run_day
        data = ROOT / 'data/master_release_v1'
        events.put({'progress': 5, 'message': 'Verifying the eight master CSV files…'})
        verify(data)
        events.put({'progress': 15, 'message': 'Reading and validating case ' + case_id + '…'})
        case = load_cases(data, [case_id])[case_id]
        validate(case)
        meta = case['cases'][0]
        summary = {'case_id': case_id, 'tier': meta['tier'], 'scenario': SCENARIOS[meta['scenario']-1],
                   'capacity': meta['capacity'], 'counts': {k: len(case[k]) for k in
                   ['crates', 'locations', 'roads', 'waves', 'windows', 'incidents']}}
        if family == 'preview':
            events.put({'result': {'summary': summary, 'days': []}})
            return
        families = [False, True] if family == 'compare' else [family == 'baseline']
        days = [day] if day else range(1, 8)
        results = []
        total = len(days) * len(families)
        started = time.perf_counter()
        for number in days:
            pair = []
            for baseline in families:
                label = 'Baseline' if baseline else 'Primary'
                events.put({'progress': 20 + int(75*len(results)/total),
                            'message': f'Day {number} · {label}: running A–D and checking decisions…'})
                result = run_day(case, number, baseline)
                daily = result.pop('input')
                selected = set(result['load']['ids'])
                result['crates'] = [r for r in daily['crates'] if r['crate_id'] in selected]
                chosen = {r['window_id']: r for r in daily['windows']}
                result['windows'] = [chosen[i] for i in result['schedule']['ids']]
                result['available_windows'] = len(daily['windows'])
                result['alarm_count'] = len(daily['incidents'])
                pair.append(result)
                results.append(result)
            if len(pair) == 2:
                a, b = pair
                assert a['load']['value'] >= b['load']['value']
                assert a['schedule']['count'] >= b['schedule']['count']
                assert a['alarms']['trace'] == b['alarms']['trace']
                if a['route']['cost'] is not None:
                    assert a['route']['cost'] <= b['route']['cost']
        events.put({'result': {'summary': summary, 'days': results,
                              'elapsed_s': round(time.perf_counter()-started, 3)}})
    except MemoryError:
        events.put({'error': 'The exact cargo decision table exceeds the memory budget. Try the baseline family or a smaller case.'})
    except (ValueError, OSError, KeyError) as error:
        events.put({'error': 'Case or dataset error: ' + str(error)})
    except Exception as error:
        events.put({'error': 'The run could not complete (' + type(error).__name__ + '). No successful result was recorded.'})


class Jobs:
    def __init__(self):
        self.lock = threading.Lock()
        self.current = None

    def start(self, case_id, family, day):
        with self.lock:
            if self.current and self.current['state'] == 'running':
                raise ValueError('Another computation is running. Cancel it or wait for completion.')
            events = mp.Queue()
            process = mp.Process(target=worker, args=(case_id, family, day, events), daemon=True)
            job = {'id': uuid.uuid4().hex, 'state': 'running', 'progress': 0,
                   'message': 'Starting the engine…'}
            self.current = job
            process.start()
            threading.Thread(target=self.watch, args=(job, process, events), daemon=True).start()
            return self.view(job)

    def watch(self, job, process, events):
        deadline = time.monotonic() + 300
        dead_since = None
        try:
            while True:
                with self.lock:
                    stop = job['state'] != 'running'
                if stop:
                    break
                if time.monotonic() > deadline:
                    with self.lock:
                        job.update(state='error', error='The run exceeded 300 seconds. Try one day or a smaller case.')
                    break
                try:
                    update = events.get(timeout=0.2)
                except queue.Empty:
                    if not process.is_alive():
                        dead_since = dead_since or time.monotonic()
                        if time.monotonic() - dead_since > 2:
                            with self.lock:
                                job.update(state='error', error='The engine stopped before producing a result. Retry or inspect the terminal.')
                            break
                    continue
                with self.lock:
                    if job['state'] != 'running':
                        break
                    job.update(update)
                    if 'result' in update:
                        job.update(state='done', progress=100, message='Completed · all output invariants passed')
                    elif 'error' in update:
                        job['state'] = 'error'
        finally:
            if process.is_alive():
                process.terminate()
            process.join(timeout=3)
            events.close()

    def view(self, job):
        return dict(job)

    def get(self, job_id):
        with self.lock:
            if not self.current or self.current['id'] != job_id:
                raise ValueError('This run is no longer available. Start a new run.')
            return self.view(self.current)

    def cancel(self):
        with self.lock:
            if self.current and self.current['state'] == 'running':
                self.current.update(state='cancelled', message='Run cancelled. Choose a case to start again.')


def serve(port):
    from src.data_loader import metadata
    from src.campaign import CASES
    cases = metadata(ROOT / 'data/master_release_v1')
    catalog = [{'id': r['case_id'], 'tier': r['tier'], 'scenario': SCENARIOS[r['scenario']-1],
                'coverage': r['case_id'] in CASES} for r in cases]
    known = {r['id'] for r in catalog}
    jobs = Jobs()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, value, html=False):
            payload = value if html else json.dumps(value, allow_nan=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'text/html; charset=utf-8' if html else 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            try:
                self.wfile.write(payload)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == '/':
                self.send(200, (ROOT / 'bonus.html').read_bytes(), True)
            elif path == '/api/cases':
                self.send(200, catalog)
            elif path.startswith('/api/jobs/'):
                try:
                    self.send(200, jobs.get(path.rsplit('/', 1)[-1]))
                except ValueError as error:
                    self.send(404, {'error': str(error)})
            else:
                self.send(404, {'error': 'Page not found.'})

        def do_POST(self):
            if self.headers.get('Host') not in {f'127.0.0.1:{port}', f'localhost:{port}'}:
                self.send(403, {'error': 'Use the local app address.'})
                return
            origin = self.headers.get('Origin')
            if origin and origin not in {f'http://127.0.0.1:{port}', f'http://localhost:{port}'}:
                self.send(403, {'error': 'Only requests from this local app are accepted.'})
                return
            try:
                length = int(self.headers.get('Content-Length', 0))
                if not 0 < length <= 4096:
                    raise ValueError('Invalid request size.')
                request = json.loads(self.rfile.read(length))
                if not isinstance(request, dict):
                    raise ValueError('Expected a request object.')
                if self.path == '/api/cancel':
                    jobs.cancel()
                    self.send(200, {'ok': True})
                    return
                if self.path != '/api/run':
                    self.send(404, {'error': 'Endpoint not found.'})
                    return
                cid, family, day = request.get('case_id'), request.get('family'), request.get('day')
                if not isinstance(cid, str) or cid not in known:
                    raise ValueError('Choose a valid released case ID from the list.')
                if family not in ('preview', 'primary', 'baseline', 'compare'):
                    raise ValueError('Choose Primary, Baseline or Compare both.')
                if day is not None and (type(day) is not int or not 1 <= day <= 7):
                    raise ValueError('Day must be between 1 and 7.')
                self.send(202, jobs.start(cid, family, day))
            except (ValueError, TypeError, UnicodeError) as error:
                self.send(400, {'error': str(error)})

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'LIFELINE is ready: http://127.0.0.1:{port}\nKeep this terminal open. Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        jobs.cancel()
        server.server_close()


if __name__ == '__main__':
    mp.freeze_support()
    parser = argparse.ArgumentParser(description='LIFELINE local web app')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('Choose a port from 1024 to 65535.')
    try:
        serve(args.port)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot start LIFELINE: {error}\nIf the port is busy, try python bonus.py --port 8001\n')
