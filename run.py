import os
import socket
from app import create_app

app = create_app()


def get_available_port(default_port=5000):
    env_port = os.environ.get('PORT')
    if env_port:
        return int(env_port)

    for port in range(default_port, default_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(('0.0.0.0', port))
                return port
            except OSError:
                continue
    return default_port


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=get_available_port())
