import http.server 
import socketserver 
 
class RequestsHandler(http.server.SimpleHTTPRequestHandler): 
    # Handle GET requests 
    def do_GET(self): 
        if self.path == '/': 
            self.path = 'index.html'  # Default page to serve 
            return http.server.SimpleHTTPRequestHandler.do_GET(self) 
 
# Create object of above class 
handler_object = RequestsHandler 
 
PORT = 8000 
# Bind server to 127.0.0.1 (localhost) 
my_server = socketserver.TCPServer(("127.0.0.1", PORT), handler_object) 
 
# Start the server 
print("Server started at http://127.0.0.1:" + str(PORT)) 
my_server.serve_forever() 