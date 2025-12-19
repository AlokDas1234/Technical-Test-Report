import requests
import time

URL = "https://test-file-upload.onrender.com/"  # Change to your home page

def warmup():
    while True:
        try:
            response = requests.get(URL, timeout=10)
            print(f"Warmup ping status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Error in warmup request: {e}")
        time.sleep(600)  # Ping every 10 minutes

if __name__ == "__main__":

    warmup()
