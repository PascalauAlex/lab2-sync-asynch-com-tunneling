import os.path
import threading
import time
from pathlib import Path
from dotenv import load_dotenv, dotenv_values
from pyngrok import ngrok

load_dotenv()


if __name__ == "__main__":
    ngrok_auth_token = dotenv_values('.env').get('NGROK_AUTH_TOKEN', " ")

    if not ngrok_auth_token:
        ValueError('Missing ngrok auth token')
    print(f"Ngrok config file: {ngrok.conf.DEFAULT_NGROK_CONFIG_PATH}")
    # Regenerate ngrok config path
    ngrok_config_file = Path(ngrok.conf.DEFAULT_NGROK_CONFIG_PATH)
    ngrok_config_file.unlink(missing_ok=True)

    ngrok.set_auth_token(token=str(ngrok_auth_token))
    tunnel = ngrok.connect(addr="50052",proto="tcp")
    address = tunnel.public_url

    # Save address to file
    with open("ngrok_address.txt",mode="w+",encoding="utf-8") as f:
        f.write(str(address))
        f.close()


    print("\nAddress :",address)


    while True:
        try:
            time.sleep(10)
        except KeyboardInterrupt:

            raise KeyboardInterrupt("Tunnel stopped")

