import socket
import threading

def check_server_status():
    """Check if our server is running on port 12346"""
    try:
        # Try to connect to the server
        test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        test_socket.settimeout(2)
        result = test_socket.connect_ex(('localhost', 12346))
        test_socket.close()
        
        if result == 0:
            print("✅ Server IS running on port 12346")
            return True
        else:
            print("❌ Server is NOT running on port 12346")
            return False
    except Exception as e:
        print(f"❌ Error checking server: {e}")
        return False

def count_connections():
    """Try to see how many connections the server has"""
    try:
        # This is a simple client that just connects and disconnects
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(('localhost', 12346))
        s.close()
        print("✅ Can establish new connection to server")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")

if __name__ == "__main__":
    print("🔍 Running connection diagnostics...")
    check_server_status()
    count_connections()