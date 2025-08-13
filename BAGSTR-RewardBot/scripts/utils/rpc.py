import os, json
from typing import Tuple
from python_dotenv import dotenv_values as _dotenv_values  # fallback if needed
from dotenv import load_dotenv
from solana.rpc.api import Client
from solana.keypair import Keypair

def load_env():
    load_dotenv()
    rpc_url = os.getenv("RPC_URL")
    if not rpc_url:
        raise RuntimeError("RPC_URL missing in environment")
    kp = None
    if os.getenv("KEYPAIR_PATH"):
        with open(os.getenv("KEYPAIR_PATH"), "r") as f:
            arr = json.load(f)
        kp = Keypair.from_secret_key(bytes(arr))
    elif os.getenv("PRIVATE_KEY_JSON"):
        arr = json.loads(os.getenv("PRIVATE_KEY_JSON"))
        kp = Keypair.from_secret_key(bytes(arr))
    else:
        raise RuntimeError("Provide KEYPAIR_PATH or PRIVATE_KEY_JSON")
    return rpc_url, kp

def client(rpc_url: str) -> Client:
    return Client(rpc_url, timeout=45)