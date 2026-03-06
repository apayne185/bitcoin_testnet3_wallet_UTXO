#!/usr/bin/env python3

import json
import os
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUBMISSION_DIR = os.path.join(BASE_DIR, "..", "submissions")
OUTPUT_FILE = os.path.join(SUBMISSION_DIR, "exercise02.txt")
WALLET_DATA = os.path.join(BASE_DIR, "wallet_a.json")

# Blockstream Esplora API for Testnet
API_BASE = "https://blockstream.info/testnet/api"   
   
def check_utxos(address):
    url = f"{API_BASE}/address/{address}/utxo"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


def main():
    if not os.path.exists(WALLET_DATA):
        print(f"Error: {WALLET_DATA} not found")
        return   
    
    with open(WALLET_DATA, "r") as f:
        data = json.load(f)  
        addresses =data.get("addresses", [])

    found_any = False
    submission_content = ""   
    for addr in addresses:
        utxos = check_utxos(addr)

        if utxos:
            found_any = True
            for utxo in utxos:
                txid = utxo['txid']
                amount = utxo['value']
                confirmed = utxo['status']['confirmed']
                
                print(f"\n\n [MATCH FOUND]")
                print(f"Address:   {addr}")
                print(f"TXID:      {txid}")
                print(f"Amount:    {amount} sats")
                print(f"Confirmed: {confirmed}")

                submission_content += f"Public address: {addr}\n"
                submission_content += f"Funding txid: {txid}\n"
                submission_content += f"Amount received: {amount} sats\n"
                submission_content += f"Confirmed: {confirmed}\n\n"

    if found_any:
        os.makedirs(SUBMISSION_DIR, exist_ok=True)
        with open(OUTPUT_FILE, "w") as f:
            f.write(submission_content)
        print(f"\nSuccess. Results written to {OUTPUT_FILE}")
    else:
        print("No UTXOs found yet")
    

if __name__ == "__main__":
    main()
