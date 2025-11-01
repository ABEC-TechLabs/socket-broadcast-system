"""
Debug Server - Simple version to test connections
"""
import socket
import threading

print("🐛 DEBUG SERVER STARTING...")
print("🔧 Creating socket...")

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

try:
    print("🔧 Binding to localhost:12347...")
    server_socket.bind(('localhost', 12347))
    print("🔧 Listening for connections...")
    server_socket.listen(5)
    print("✅ DEBUG SERVER READY on localhost:12347")
    
    clients = []
    
    while True:
        print("⏳ Waiting for client connection...")
        client_socket, client_address = server_socket.accept()
        print(f"🎉 NEW CLIENT CONNECTED: {client_address}")
        clients.append(client_socket)
        print(f"📊 Total clients: {len(clients)}")
        
        # Send welcome message
        client_socket.send("Welcome to debug server!".encode())
        
        # Handle client in thread
        def handle_client(client_sock, addr):
            try:
                while True:
                    data = client_sock.recv(1024)
                    if not data:
                        break
            except:
                pass
            finally:
                clients.remove(client_sock)
                client_sock.close()
                print(f"🔴 Client disconnected: {addr}")
                print(f"📊 Total clients: {len(clients)}")
        
        thread = threading.Thread(target=handle_client, args=(client_socket, client_address))
        thread.daemon = True
        thread.start()
        
except Exception as e:
    print(f"❌ Debug server error: {e}")
finally:
    server_socket.close()