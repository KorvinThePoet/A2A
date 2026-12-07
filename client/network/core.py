from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass, is_dataclass
from typing import Any

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtNetwork import QAbstractSocket, QTcpSocket

from network.protocol import ProtocolError, decode_json_body, encode_request, take_response


class BaseDTO:
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class Request:
    request_id: int
    method: str
    route: str
    payload: dict[str, Any]
    def to_bytes(self, host: str) -> bytes:
        return encode_request(self.method, self.route, host, self.payload)


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    body: Any

    @property
    def is_success(self) -> bool:
        return 200 <= self.status < 300


class TcpClient(QObject):
    response_received = pyqtSignal(int, int, object)
    request_failed = pyqtSignal(int, str)
    connected = pyqtSignal()
    disconnected = pyqtSignal()
    connection_failed = pyqtSignal(str)

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, parent=None):
        super().__init__(parent)
        self.host = host
        self.port = port
        self.host_header = f"{host}:{port}"

        self.socket = QTcpSocket(self)
        self.socket.connected.connect(self._on_connected)
        self.socket.disconnected.connect(self._on_disconnected)
        self.socket.readyRead.connect(self._on_ready_read)
        self.socket.errorOccurred.connect(self._on_socket_error)

        self._queue: deque[Request] = deque()
        self._active_request: Request | None = None
        self._next_request_id = 1
        self._receive_buffer = bytearray()

    def connect_to_host(self) -> None:
        if self.socket.state() == QAbstractSocket.SocketState.UnconnectedState:
            self.socket.connectToHost(self.host, self.port)

    def disconnect_from_host(self) -> None:
        self.socket.disconnectFromHost()

    def send_request(self, method: str, route: str, payload: BaseDTO | dict | None = None) -> int:
        if isinstance(payload, BaseDTO):
            data = payload.to_dict()
        elif payload is None:
            data = {}
        elif isinstance(payload, dict):
            data = payload

        request_id = self._next_request_id
        self._next_request_id += 1
        request = Request(request_id, method, route, data)
        self._queue.append(request)

        self.connect_to_host()
        self._send_next()
        return request_id

    def on_connected_(self) -> None:
        self.connected.emit()
        self._send_next()

    def on_disconnected_(self) -> None:
        if self._active_request is not None:
            self.request_failed.emit(
                self._active_request.request_id,
                "Я жду ответа"
            )
            self._active_request = None

        while self._queue:
            request = self._queue.popleft()
            self.request_failed.emit(request.request_id, "Больше надежд нету")

        self._receive_buffer.clear()
        self.disconnected.emit()

    def send_next_(self) -> None:
        if self.socket.state() != QAbstractSocket.SocketState.ConnectedState:
            return
        if self._active_request is not None or not self._queue:
            return

        request = self._queue.popleft()
        self._active_request = request
        try:
            frame = request.to_bytes(self.host_header)
        except Exception as exc:
            self._active_request = None
            self.request_failed.emit(request.request_id, str(exc))
            self._send_next()
            return

        written = self.socket.write(frame)
        if written < 0:
            self._active_request = None
            self.request_failed.emit(request.request_id, self.socket.errorString())
            self._send_next()

    def on_ready_read_(self) -> None:
        self._receive_buffer.extend(bytes(self.socket.readAll()))

        if self._active_request is None:
            return

        try:
            frame = take_response(self._receive_buffer)
            if frame is None:
                return
            status, headers, body_bytes = frame
            body = decode_json_body(body_bytes)
        except ProtocolError as exc:
            request_id = self._active_request.request_id
            self._active_request = None
            self.request_failed.emit(request_id, str(exc))
            self._send_next()
            return

        request_id = self._active_request.request_id
        self._active_request = None
        self.response_received.emit(request_id, status, body)
        self._send_next()

    def on_socket_error_(self, socket_error: QAbstractSocket.SocketError) -> None:
        if socket_error == QAbstractSocket.SocketError.RemoteHostClosedError:
            return

        message = self.socket.errorString()
        if self._active_request is not None:
            self.request_failed.emit(self._active_request.request_id, message)
            self._active_request = None

        while self._queue:
            request = self._queue.popleft()
            self.request_failed.emit(request.request_id, message)

        self.connection_failed.emit(message)