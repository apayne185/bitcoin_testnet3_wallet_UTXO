#!/usr/bin/env python3

import hashlib
import json
import os
import struct
import sys
import base58
import requests
from hdwallet import HDWallet
from hdwallet.symbols import BTCTEST
from ecdsa import SigningKey, SECP256k1, util
from mnemonic import Mnemonic

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUBMISSION_DIR = os.path.join(BASE_DIR, "..", "submissions")
OUTPUT_FILE = os.path.join(SUBMISSION_DIR, "exercise03.txt")
WALLET_A_DATA = os.path.join(BASE_DIR, "wallet_a.json")
WALLET_B_DATA = os.path.join(BASE_DIR, "wallet_b.json")

API_BASE = "https://blockstream.info/testnet/api"
FEE_SATS = 1000                         #  standard fee


def hash256(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def encode_varint(n):
    if n < 0xFD: return struct.pack("<B", n)
    elif n <= 0xFFFF: return b"\xfd" + struct.pack("<H", n)
    else: return b"\xfe" + struct.pack("<I", n)

def create_p2pkh_scriptpubkey(address):
    decoded = base58.b58decode_check(address)
    pubkey_hash = decoded[1:]           #remve version byte
    return b"\x76\xa9\x14" + pubkey_hash + b"\x88\xac"

def sign_tx(priv_hex, pub_hex, utxo, to_addr, amount, fee):
    version = struct.pack("<I", 1)
    locktime = struct.pack("<I", 0)
    prev_txid = bytes.fromhex(utxo["txid"])[::-1]
    prev_vout = struct.pack("<I", utxo["vout"])
    sequence = b"\xff\xff\xff\xff"
    
    # Create output script      
    out_script = create_p2pkh_scriptpubkey(to_addr)
    outputs = struct.pack("<q", amount) + encode_varint(len(out_script)) + out_script
    
    # Create the Sighash  (message to signed)
    prev_script = create_p2pkh_scriptpubkey(utxo["address"])
    tx_to_sign = version + b"\x01" + prev_txid + prev_vout + encode_varint(len(prev_script)) + prev_script + sequence
    tx_to_sign += b"\x01" + outputs + locktime + struct.pack("<I", 1) # SIGHASH_ALL
    
    # Digital signature 
    sk = SigningKey.from_string(bytes.fromhex(priv_hex), curve=SECP256k1)
    sig = sk.sign_digest(hash256(tx_to_sign), sigencode=util.sigencode_der_canonize) + b"\x01"
    
    # Build final scriptSig:  <sig> <pubkey>
    pub_bytes = bytes.fromhex(pub_hex)
    script_sig = encode_varint(len(sig)) + sig + encode_varint(len(pub_bytes)) + pub_bytes
    final_tx = version + b"\x01" + prev_txid + prev_vout + encode_varint(len(script_sig)) + script_sig + sequence
    final_tx += b"\x01" + outputs + locktime
    return final_tx.hex()

def main():
    if not os.path.exists(WALLET_A_DATA):
        print("Run Exercise 1 and 2 first!")
        return
    with open(WALLET_A_DATA, "r") as f:
        wallet_a = json.load(f)

    mnemo = Mnemonic("english")
    m_b = mnemo.generate(strength=128)   
    hd_b = HDWallet(symbol=BTCTEST)
    hd_b.from_mnemonic(m_b)  
    hd_b.from_path("m/44'/1'/0'/0/0")
    addr_b = hd_b.p2pkh_address()
    
    with open(WALLET_B_DATA, "w") as f:   
        json.dump({"mnemonic": m_b, "address": addr_b}, f)

    print(f"Searching for coins in {wallet_a['addresses'][0]}  ...")
    resp = requests.get(f"{API_BASE}/address/{wallet_a['addresses'][0]}/utxo")
    utxos = resp.json()    
    
    if not utxos:
        print("No UTXOs found")
        return

    utxo = utxos[0]
    utxo["address"] = wallet_a['addresses'][0]   
    
    hd_a = HDWallet(symbol=BTCTEST)
    hd_a.from_mnemonic(wallet_a['mnemonic'])
    hd_a.from_path("m/44'/1'/0'/0/0")
    priv_a = hd_a.private_key()  
    pub_a = hd_a.public_key()  
    amount_to_send = utxo['value'] - FEE_SATS
    
    print(f"Signing TX: Sending {amount_to_send}  sats to {addr_b}")
    raw_tx = sign_tx(priv_a, pub_a, utxo,addr_b, amount_to_send, FEE_SATS)
    
    print("Broadcasting...")
    broadcast = requests.post(f"{API_BASE}/tx", data=raw_tx)
    txid = broadcast.text
    
    if broadcast.status_code == 200:
        print(f"Success TXID: {txid}")
        os.makedirs(SUBMISSION_DIR, exist_ok=True)

        with open(OUTPUT_FILE, "w") as f:
            f.write(f"Sender public address(wallet A): {utxo['address']}\n")
            f.write(f"Recipient public address (wallet B): {addr_b}\n")   
            f.write(f"Amount sent: {amount_to_send} sats\n")
            f.write(f"Fee: {FEE_SATS} sats\n")   
            f.write(f"Broadcast txid: {txid} \n") 
    else:
        print(f"Error: {txid}")   



if __name__ == "__main__":
    main()

