"""
Broadcast Client for Parallel and Distributed Systems
Client that connects to server and receives broadcast messages
"""
import socket
import threading
import time

class BroadcastClient:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.client_socket = None
        self.running = False

    def connect_to_server(self, retries=5, retry_delay=1.0, timeout=5.0):
        """Connect to the broadcast server with retries and timeout"""
        attempt = 0
        while attempt < retries:
            try:
                print(f"🔄 Connecting to server at {self.host}:{self.port} (attempt {attempt+1}/{retries})...")
                # create_connection handles IPv4/IPv6 and applies timeout
                self.client_socket = socket.create_connection((self.host, self.port), timeout=timeout)
                # make recv non-blocking-ish
                self.client_socket.settimeout(1.0)
                print(f"✅ Connected to server at {self.host}:{self.port}")
                print("📡 Listening for broadcast messages...")
                print("💡 Press Ctrl+C to disconnect\n")
                self.running = True
                # Start listening for messages
                self.listen_for_messages()
                return
            except Exception as e:
                print(f"❌ Failed to connect to server at {self.host}:{self.port}: {e}")
                attempt += 1
                if attempt < retries:
                    time.sleep(retry_delay)
        print("❌ Could not connect to server after retries. Make sure the server is running and the host/port are correct.")

    def listen_for_messages(self):
        """Continuously listen for messages from server (LOOPING)"""
        if not self.client_socket:
            return
        try:
            while self.running:
                try:
                    # Receive message from server
                    message = self.client_socket.recv(1024).decode('utf-8')
                    if message:
                        print(f"\n{message}")
                    else:
                        # Server closed connection
                        print("\n🔴 Disconnected from server")
                        break
                except socket.timeout:
                    continue
                except ConnectionResetError:
                    print("\n🔴 Connection lost - server may have closed")
                    break
                except Exception as e:
                    if self.running:  # Only print error if we're supposed to be running
                        print(f"\n⚠️  Error receiving message: {e}")
                    break

        except KeyboardInterrupt:
            print("\n🛑 Disconnecting from server...")
        finally:
            self.disconnect()

    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.client_socket:
            try:
                self.client_socket.shutdown(socket.SHUT_RDWR)
            except Exception:
                pass
            try:
                self.client_socket.close()
            except Exception:
                pass
            self.client_socket = None
        print("✅ Disconnected successfully")

if __name__ == "__main__":
    try:
        # ensure port matches server (default server uses 12346)
        client = BroadcastClient(host='127.0.0.1', port=12346)
        client.connect_to_server()
    except KeyboardInterrupt:
        print("\n🛑 Client stopped by user")
    except Exception as e:
        print(f"❌ Client error: {e}")