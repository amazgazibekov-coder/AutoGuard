"""HTTP-сервер демонстрационного стенда. Python 3.10+ без Flask."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from alarm import Alarm, PiGPIO, SimGPIO

PAGE = Path(__file__).with_name('index.html').read_bytes()

def make_server(alarm, host='127.0.0.1', port=8000):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(5)
        def reply(self, status, data, mime='application/json; charset=utf-8'):
            body = json.dumps(data, ensure_ascii=False).encode() if isinstance(data, dict) else data
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == '/': self.reply(200, PAGE, 'text/html; charset=utf-8')
            elif path == '/api/state': self.reply(200, alarm.refresh())
            elif path == '/api/internet':
                # Фиксированный публичный адрес, без передачи данных стенда.
                try:
                    with urlopen('https://example.com/', timeout=4) as response:
                        self.reply(200, {'reachable': True, 'http_status': response.status})
                except OSError:
                    self.reply(503, {'reachable': False, 'error': 'Нет ответа от внешнего HTTPS-ресурса.'})
            else: self.reply(404, {'error': 'Маршрут не найден.'})
        def do_POST(self):
            # Требование специального заголовка блокирует простые межсайтовые формы.
            if self.headers.get('X-Demo-Request') != '1':
                return self.reply(403, {'error': 'Требуется заголовок X-Demo-Request: 1.'})
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 <= size <= 1024: raise ValueError('Недопустимый размер запроса.')
                data = json.loads(self.rfile.read(size)) if size else {}
                if not isinstance(data, dict): raise ValueError('Ожидается объект JSON.')
                path = urlsplit(self.path).path
                commands = {'/api/arm': alarm.arm, '/api/disarm': alarm.disarm, '/api/reset': alarm.reset}
                if path in commands: state = commands[path]()
                elif path == '/api/sim/door':
                    if type(data.get('open')) is not bool: raise ValueError('Поле open должно быть true или false.')
                    state = alarm.simulate(data['open'])
                else: return self.reply(404, {'error': 'Маршрут не найден.'})
                self.reply(200, state)
            except (ValueError, UnicodeError) as exc: self.reply(400, {'error': str(exc)})
            except PermissionError as exc: self.reply(403, {'error': str(exc)})
    return ThreadingHTTPServer((host, port), Handler)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['sim', 'gpio'], default='sim')
    p.add_argument('--port', type=int, default=8000)
    args = p.parse_args()
    gpio = SimGPIO() if args.mode == 'sim' else PiGPIO()
    try:
        alarm = Alarm(gpio)
        if args.mode == 'gpio':
            gpio.door.when_pressed = alarm.refresh
            gpio.door.when_released = alarm.refresh
            def reset():
                try: alarm.reset()
                except ValueError: pass
            gpio.reset.when_pressed = reset
        with make_server(alarm, port=args.port) as server:
            print(f'Режим: {args.mode}. Откройте http://127.0.0.1:{args.port}', flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        gpio.close()

if __name__ == '__main__': main()
