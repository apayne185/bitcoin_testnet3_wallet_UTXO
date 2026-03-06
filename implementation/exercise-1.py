#!/usr/bin/env python3
import os
import json

from hdwallet import HDWallet
from hdwallet.symbols import BTC
from mnemonic import Mnemonic


# DERIVATION_PATH_TEMPLATE = "m/44'/1'/0'/0/{i}"
# NUM_ADDRESSES = 5
# WALLET_FILE = os.path.join(os.path.dirname(__file__), "wallet_a.json")
# OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", "submission", "exercise01.txt")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUBMISSION_DIR= os.path.join(BASE_DIR, "..", "submissions")   
OUTPUT_FILE = os.path.join(SUBMISSION_DIR, "exercise01.txt")     
WALLET_CONFIG = os.path.join(BASE_DIR,"wallet_a.json")

DERIVATION_PATH_TEMPLATE = "m/44'/1'/0'/0/{i}" 


def generate_testnet_wallet(count=5):
    # Generate BIP39  mnemonic (-12 words)   
    mnemo = Mnemonic("english")
    mnemonic_phrase = mnemo.generate(strength=128)          #12 words

    addresses = []
    for i in range(count):
        hd = HDWallet(symbol=BTC)
        hd.from_mnemonic(mnemonic=mnemonic_phrase)
        hd.from_path(f"m/44'/1'/0'/0/{i}")
        addresses.append(hd.p2pkh_address())

    return mnemonic_phrase, addresses


def main():
    mnemonic, addresses = generate_testnet_wallet()
    #dnot share this

    with open(WALLET_CONFIG, "w") as f:
        json.dump({"mnemonic": mnemonic, "addresses": addresses}, f, indent=4)    
    os.makedirs(SUBMISSION_DIR, exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        f.write(f"Derivation path: m/44'/1'/0'/0/i\n")
        f.write("Receive addresses:\n")
        for addr in addresses:
            f.write(f"{addr}\n")
    print(f"Submission written to {OUTPUT_FILE}")

    # Print to console
    print(f"\nDerivation path: {DERIVATION_PATH_TEMPLATE}")
    print("\nReceive addresses:")

    for i, addr in enumerate(addresses):
        print(f"  [{i}] {addr}")


if __name__ == "__main__":
    main()
