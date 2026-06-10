import socket
import ssl
import sys

def test_tls_connection(hostname, port, cert_path=None):
    print(f"Testing TLS connection to {hostname}:{port}")
    
    # Create a socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)  # 10 second timeout
    
    try:
        # Wrap with SSL
        context = ssl.create_default_context()
        
        if cert_path:
            try:
                context.load_verify_locations(cert_path)
                print(f"Loaded certificate from {cert_path}")
                context.verify_mode = ssl.CERT_REQUIRED
                context.check_hostname = True
            except Exception as e:
                print(f"Warning: Could not load certificate from {cert_path}: {e}")
                print("Proceeding without certificate verification")
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
        else:
            print("No certificate provided - disabling verification (NOT SECURE)")
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
        
        # Wrap socket
        ssock = context.wrap_socket(sock, server_hostname=hostname)
        
        # Perform handshake
        ssock.do_handshake()
        
        print("SUCCESS: TLS handshake completed!")
        print(f"  TLS Version: {ssock.version()}")
        print(f"  Cipher: {ssock.cipher()}")
        
        # Get peer certificate
        cert = ssock.getpeercert()
        if cert:
            print(f"  Peer Certificate Subject: {dict(cert.get('subject', []))}")
            print(f"  Peer Certificate Issuer: {dict(cert.get('issuer', []))}")
            print(f"  Peer Certificate Valid From: {cert.get('notBefore')}")
            print(f"  Peer Certificate Valid Until: {cert.get('notAfter')}")
        else:
            print("  No peer certificate received")
            
        ssock.close()
        return True
        
    except ssl.SSLError as e:
        print(f"SSL ERROR: {e}")
        return False
    except socket.timeout:
        print("ERROR: Connection timeout")
        return False
    except ConnectionRefusedError:
        print("ERROR: Connection refused - is the server running and accessible?")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    finally:
        sock.close()

if __name__ == "__main__":
    # Default to the server IP and port from the error message
    hostname = "192.168.0.101"
    port = 6000
    # Try to find the certificate in the expected location
    cert_path = "security/certs/server.crt"
    
    # Allow command line overrides
    if len(sys.argv) > 1:
        hostname = sys.argv[1]
    if len(sys.argv) > 2:
        port = int(sys.argv[2])
    if len(sys.argv) > 3:
        cert_path = sys.argv[3]
    
    success = test_tls_connection(hostname, port, cert_path)
    sys.exit(0 if success else 1)
