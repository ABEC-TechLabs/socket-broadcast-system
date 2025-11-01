"""
Broadcast Server for Parallel and Distributed Systems - WINDOWS COMPATIBLE
"""
import socket
import threading
import time
import sys

try:
    import msvcrt  # Windows non-blocking console input
except Exception:
    msvcrt = None


class BroadcastServer:
    def __init__(self, host='localhost', port=12346):
        self.host = host
        self.port = port
        self.clients = []
        self.server_socket = None
        self.lock = threading.Lock()
        self.running = True

    def start_server(self):
        """Start the broadcast server"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.server_socket.settimeout(1.0)  # Set timeout for accept
            print(f"🎯 Broadcast Server started on {self.host}:{self.port}")
            print("📡 Waiting for clients to connect...")
            print("💡 Type your message and press Enter to broadcast to all clients")
            print("💡 Type 'quit' to stop the server\n")

            # Start input handling in separate thread
            input_thread = threading.Thread(target=self.handle_input)
            input_thread.daemon = True
            input_thread.start()

            # Main server loop - handle connections
            while self.running:
                try:
                    # Accept new connections with timeout
                    client_socket, client_address = self.server_socket.accept()
                    print(f"✅ New client connected: {client_address}")

                    with self.lock:
                        self.clients.append(client_socket)
                    print(f"📊 Total clients: {len(self.clients)}")

                    # Send welcome message
                    welcome_msg = "🔗 Connected to Broadcast Server! You will receive messages from the server."
                    try:
                        client_socket.send(welcome_msg.encode('utf-8'))
                    except Exception:
                        pass

                    # Start thread for this client
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()

                except socket.timeout:
                    # Timeout is expected - just continue the loop
                    continue
                except KeyboardInterrupt:
                    # Allow Ctrl+C to stop the server cleanly
                    self.stop_server()
                    break
                except OSError:
                    # Server socket closed or other OS-level error
                    break

        except Exception as e:
            print(f"❌ Server error: {e}")
        finally:
            self.stop_server()

    def handle_input(self):
        """Handle server operator input in separate thread (non-blocking)"""
        buffer = ''
        while self.running:
            try:
                if msvcrt:
                    # Windows: use msvcrt.kbhit/getwch for non-blocking input
                    if msvcrt.kbhit():  # Changed from while to if
                        ch = msvcrt.getwch()
                        print(ch, end='', flush=True)  # Echo the character
                        if ch in ('\r', '\n'):
                            print()  # New line after Enter
                            line = buffer.strip()
                            buffer = ''
                            if line.lower() == 'quit':
                                self.stop_server()
                                return
                            elif line:
                                self.broadcast_message(line)
                        elif ch == '\x08':  # backspace
                            if buffer:  # Only backspace if there's text
                                buffer = buffer[:-1]
                                print('\b \b', end='', flush=True)  # Clear last char
                        else:
                            buffer += ch
                time.sleep(0.1)  # Moved outside the if block
            except (EOFError, KeyboardInterrupt):
                self.stop_server()
                break
            except Exception as e:
                if self.running:
                    print(f"❌ Input error: {e}")

    def handle_client(self, client_socket, client_address):
        """Handle communication with a single client"""
        try:
            while self.running:
                try:
                    client_socket.settimeout(1.0)
                    data = client_socket.recv(1024)
                    if not data:
                        break
                    # Optionally handle client-sent messages here
                except socket.timeout:
                    continue
                except (ConnectionResetError, ConnectionAbortedError):
                    break
                except Exception:
                    break

        except Exception as e:
            print(f"⚠️  Error with client {client_address}: {e}")
        finally:
            with self.lock:
                if client_socket in self.clients:
                    try:
                        self.clients.remove(client_socket)
                    except ValueError:
                        pass
            try:
                client_socket.close()
            except Exception:
                pass
            print(f"🔴 Client disconnected: {client_address}")
            print(f"📊 Total clients: {len(self.clients)}")

    def broadcast_message(self, message):
        """Send a message to all connected clients"""
        if not message.strip():
            return

        formatted_message = f"📢 SERVER: {message}"
        disconnected_clients = []

        with self.lock:
            # iterate over a copy to avoid modification during iteration
            for client in list(self.clients):
                try:
                    client.send(formatted_message.encode('utf-8'))
                except Exception:
                    disconnected_clients.append(client)

            for client in disconnected_clients:
                try:
                    self.clients.remove(client)
                except ValueError:
                    pass
                try:
                    client.close()
                except Exception:
                    pass

        print(f"📤 Broadcasted to {len(self.clients)} clients: {message}")

    def stop_server(self):
        """Stop the server and close all connections"""
        if not self.running:
            return

        print("🛑 Shutting down server...")
        self.running = False

        # Close all client connections
        with self.lock:
            for client in list(self.clients):
                try:
                    try:
                        client.shutdown(socket.SHUT_RDWR)
                    except Exception:
                        pass
                    client.close()
                except Exception:
                    pass
            self.clients.clear()

        # Close server socket
        try:
            if self.server_socket:
                try:
                    self.server_socket.shutdown(socket.SHUT_RDWR)
                except Exception:
                    pass
                self.server_socket.close()
                self.server_socket = None
        except Exception:
            pass

        print("✅ Server stopped.")


if __name__ == "__main__":
    server = BroadcastServer(host="0.0.0.0", port=12346)
    try:
        server.start_server()
    except KeyboardInterrupt:
        server.stop_server()

