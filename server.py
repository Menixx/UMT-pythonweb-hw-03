import json
import logging
import mimetypes
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, unquote_plus
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


BASE_DIR = Path()

jinja = Environment(loader=FileSystemLoader("templates"))


class MyFramework(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlparse(self.path)
        match route.path:
            case "/":
                self.send_html("index.html")
            case "/message.html":
                self.send_html("message.html")
            case "/read":
                self.render_template("read_messages.jinja")
            case _:
                file = BASE_DIR / route.path[1:]

                if file.exists():
                    self.send_static(file)
                else:
                    self.send_html("error.html", 404)

    def render_template(self, filename, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        with open("storage/data.json", "r", encoding="utf-8") as file:
            messages = json.load(file)

        template = jinja.get_template(filename)
        html = template.render(messages=messages)

        self.wfile.write(html.encode())

    def send_html(self, filename, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        with open(filename, "rb") as file:
            self.wfile.write(file.read())

    def send_static(self, filename, status_code=200):
        self.send_response(status_code)
        mime_type, *_ = mimetypes.guess_type(filename)
        self.send_header("Content-type", mime_type or "text/plain")
        self.end_headers()
        with open(filename, "rb") as file:
            self.wfile.write(file.read())

    def do_POST(self):
        data_size = self.headers.get("Content-Length")
        data = self.rfile.read(int(data_size))
        save_data(data)

        self.send_response(302)
        self.send_header("Location", "/")
        self.end_headers()


def save_data(data):
    parse_data = unquote_plus(data.decode())

    try:
        parse_dict = {
            key: value for key, value in [el.split("=") for el in parse_data.split("&")]
        }
        print(parse_dict)
        with open("storage/data.json", "r", encoding="utf-8") as file:
            save_data = json.load(file)
        save_data[str(datetime.now())] = parse_dict
        with open("storage/data.json", "w", encoding="utf-8") as file:
            json.dump(save_data, file, ensure_ascii=False, indent=4)
    except ValueError as err:
        logging.error(err)
    except OSError as err:
        logging.error(err)


def run_server():
    address = ("localhost", 3000)
    httpd = HTTPServer(address, MyFramework)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    run_server()
