from pyngrok import ngrok
import time
import sys

try:
    public_url = ngrok.connect(10000)
    with open("tunnel_url.txt", "w") as f:
        f.write(public_url.public_url)
    
    # Keep the tunnel open
    print("Tunnel is active at:", public_url.public_url)
    while True:
        time.sleep(10)
except Exception as e:
    with open("tunnel_url.txt", "w") as f:
        f.write("ERROR: " + str(e))
