"""
Debug Client
"""
import socket

print("🔌 DEBUG CLIENT STARTING...")
try:
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print("🔄 Connecting to debug server...")
    client_socket.connect(('localhost', 12347))
    print("✅ Connected to debug server!")
    
    # Receive welcome
    message = client_socket.recv(1024).decode()
    print(f"📥 Received: {message}")
    
    input("Press Enter to disconnect...")
    client_socket.close()
    print("🔌 Disconnected")
    
except Exception as e:
    print(f"❌ Debug client error: {e}")