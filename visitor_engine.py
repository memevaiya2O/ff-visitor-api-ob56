import asyncio, time, json, os, sys, random, base64, hmac, hashlib, re
import httpx
from typing import Dict, List, Tuple, Any, Optional
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

sys.path.insert(0, '/home/user/workspace')
sys.path.insert(0, '/home/user/workspace/ff-level-up-bot')

import importlib.util
_spec = importlib.util.spec_from_file_location('root_app', '/home/user/workspace/app.py')
_root_app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_root_app)
JihadTokenService = _root_app.JihadTokenService
SessionCrypto = _root_app.SessionCrypto
BinaryFrame = _root_app.BinaryFrame

from src.core.br_engine import (
    _gen_reg, _gen_f_vint, _gen_f_str, _gen_f_bytes,
    _gen_encode_open_id, GEN_GgreBlob
)

AES_KEY = b"4>!?DMF*4U+:T$.4"
AES_IV = b"tru1*eN!tIC.b}j~"
BD_IP = "103.109.214.211"

ACCOUNTS_FILE = os.path.join(os.path.dirname(__file__), "accounts.json")

def encode_varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)

def ob56_encrypt(hex_data: str) -> str:
    key = b'4>!?DMF*4U+:T$.4'
    iv = b'tru1*eN!tIC.b}j~'
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(bytes.fromhex(hex_data), AES.block_size)).hex()

def create_unbanned_visitor_bot(prefix: str = "riadvai_") -> Dict[str, Any]:
    client_ip = f"103.109.{random.randint(200, 254)}.{random.randint(2, 250)}"
    
    # 1. Register Guest
    uid, pwd, _ = _gen_reg('1.135.3')
    
    # 2. Grant OAuth Token
    url = 'https://ffmconnect.ppmainecoonghj.com/oauth/guest/token/grant'
    body = f'uid={uid}&password={pwd}&response_type=token&client_type=2&client_secret=2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3&client_id=100067'
    headers = {
        'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
        'X-Forwarded-For': client_ip,
        'X-Real-IP': client_ip,
        'Content-Type': 'application/x-www-form-urlencoded',
    }

    with httpx.Client(verify=False, timeout=15.0) as client:
        r_oauth = client.post(url, data=body, headers=headers)
        data = r_oauth.json()
        at = data.get('access_token')
        oid = data.get('open_id')

        # 3. MajorRegister
        sfx = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=4))
        nick = f"{prefix}{sfx}"[:12]
        
        fields = {
            1: nick, 2: at, 3: oid, 5: 102000007, 6: 4, 7: 1, 13: 1,
            14: _gen_encode_open_id(oid), 15: 'bn', 16: 2, 20: '1.135.3', 21: 1, 22: GEN_GgreBlob
        }
        b_body = b''
        for k, v in fields.items():
            if isinstance(v, int):
                b_body += _gen_f_vint(k, v)
            elif isinstance(v, bytes):
                b_body += _gen_f_bytes(k, v)
            else:
                b_body += _gen_f_str(k, v)

        payload_mr = bytes.fromhex(ob56_encrypt(b_body.hex()))
        hdr_mr = {
            'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
            'Accept': '*/*',
            'Accept-Encoding': 'deflate, gzip',
            'Authorization': 'Bearer',
            'X-GA': 'v1 1',
            'X-GA-SV': str(int(time.time())),
            'X-Forwarded-For': client_ip,
            'X-Real-IP': client_ip,
            'ReleaseVersion': 'OB56',
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-Unity-Version': '2018.4.12f1',
            'Host': 'loginbp.ppmainecoonghj.com'
        }
        client.post('https://loginbp.ppmainecoonghj.com/MajorRegister', headers=hdr_mr, content=payload_mr)

        # 4. MajorLogin
        key = b'4>!?DMF*4U+:T$.4'
        iv = b'tru1*eN!tIC.b}j~'
        crypto = SessionCrypto(base64.b64encode(key).decode(), base64.b64encode(iv).decode())

        proto_raw = (
            BinaryFrame.write_str_field(7, '1.135.3')
            + BinaryFrame.write_str_field(22, oid)
            + BinaryFrame.write_str_field(23, '4')
            + BinaryFrame.write_str_field(29, at)
            + BinaryFrame.write_str_field(57, '7428b253defc164018c604a1ebbfebdf')
            + BinaryFrame.write_str_field(83, '2019121489')
            + BinaryFrame.write_str_field(93, 'android')
            + BinaryFrame.write_str_field(99, '4')
        )
        enc_ml = crypto.encrypt_block(proto_raw)

        ml_hdrs = {
            'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
            'Accept': '*/*',
            'Accept-Encoding': 'deflate, gzip',
            'X-Ga-Sv': str(int(time.time())),
            'Authorization': 'Bearer',
            'X-Ga': 'v1 1',
            'X-Forwarded-For': client_ip,
            'X-Real-IP': client_ip,
            'Releaseversion': 'OB56',
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-Unity-Version': '2018.4.12f1',
            'PlAy_VeR': '1.135.3',
            'Ob_VeR': 'OB56',
            'Host': 'loginbp.ppmainecoonghj.com'
        }

        r_ml = client.post('https://loginbp.ppmainecoonghj.com/MajorLogin', content=enc_ml, headers=ml_hdrs)
        s = JihadTokenService()
        real_uid, jwt_token = s._decode_login_packet(r_ml.content)
        s.close()

        # 5. Initialize Session via GetLoginData on clientbp
        gld_pb = encode_varint((1 << 3) | 0) + encode_varint(int(real_uid))
        enc_gld = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(gld_pb, AES.block_size))
        hdr_gld = {
            'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
            'Accept': '*/*',
            'Accept-Encoding': 'deflate, gzip',
            'Authorization': f'Bearer {jwt_token}',
            'X-Forwarded-For': client_ip,
            'X-Real-IP': client_ip,
            'Content-Type': 'application/x-www-form-urlencoded',
            'ReleaseVersion': 'OB56',
            'X-GA': 'v1 1',
            'X-GA-SV': str(int(time.time())),
            'X-Unity-Version': '2018.4.12f1',
            'Host': 'clientbp.ppmainecoonghj.com'
        }
        client.post('https://clientbp.ppmainecoonghj.com/GetLoginData', headers=hdr_gld, content=enc_gld)

        record = {
            "uid": str(uid),
            "password": pwd,
            "name": nick,
            "account_id": str(real_uid),
            "jwt_token": jwt_token,
            "access_token": at,
            "region": "BD",
            "status": "UNBANNED_CLEAN",
            "date_created": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        save_account_to_json(record)
        return record

def save_account_to_json(record: Dict[str, Any]) -> None:
    accounts = []
    if os.path.exists(ACCOUNTS_FILE):
        try:
            with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                accounts = json.load(f)
                if not isinstance(accounts, list):
                    accounts = []
        except Exception:
            accounts = []
    
    accounts.append(record)
    try:
        with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
            json.dump(accounts, f, indent=2)
    except Exception:
        pass

def load_all_visitor_bots() -> List[Dict[str, Any]]:
    if os.path.exists(ACCOUNTS_FILE):
        try:
            with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [a for a in data if a.get("jwt_token")]
        except Exception:
            pass
    return []

async def async_visit_single(client: httpx.AsyncClient, bot: Dict[str, Any], target_uid: int) -> bool:
    jwt_token = bot.get("jwt_token")
    if not jwt_token:
        return False
    
    req_pb = encode_varint((1 << 3) | 0) + encode_varint(int(target_uid))
    enc_lookup = AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(req_pb, AES.block_size))
    
    hdrs = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "Authorization": f"Bearer {jwt_token}",
        "X-Forwarded-For": BD_IP,
        "X-Real-IP": BD_IP,
        "Content-Type": "application/x-www-form-urlencoded",
        "ReleaseVersion": "OB56",
        "X-GA": "v1 1",
        "X-GA-SV": str(int(time.time())),
        "X-Unity-Version": "2018.4.12f1",
        "Host": "clientbp.ppmainecoonghj.com"
    }
    
    try:
        r_show = await client.post("https://clientbp.ppmainecoonghj.com/GetPlayerPersonalShow", headers=hdrs, content=enc_lookup)
        r_brief = await client.post("https://clientbp.ppmainecoonghj.com/GetPlayerBriefInfo", headers=hdrs, content=enc_lookup)
        return r_show.status_code == 200 and r_brief.status_code == 200
    except Exception:
        return False

async def batch_visit_profile(target_uid: int, count: int = 10, prefix: str = "riadvai_") -> Dict[str, Any]:
    bots = load_all_visitor_bots()
    needed = max(0, count - len(bots))
    
    if needed > 0 and needed <= 50:
        for _ in range(needed):
            try:
                bot = create_unbanned_visitor_bot(prefix=prefix)
                bots.append(bot)
            except Exception:
                pass
                
    active_bots = bots[:count]
    if not active_bots:
        try:
            bot = create_unbanned_visitor_bot(prefix=prefix)
            active_bots = [bot]
        except Exception as e:
            return {"success": False, "error": f"Failed to create visitor bot: {e}"}
            
    success_count = 0
    fail_count = 0
    
    async with httpx.AsyncClient(verify=False, timeout=12.0) as client:
        tasks = [async_visit_single(client, bot, target_uid) for bot in active_bots]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for res in results:
            if res is True:
                success_count += 1
            else:
                fail_count += 1
                
    return {
        "success": True,
        "developer": "https://t.me/TribhujBhai",
        "target_uid": str(target_uid),
        "requested_views": len(active_bots),
        "successful_visits": success_count,
        "failed_visits": fail_count,
        "message": f"Successfully sent {success_count} profile visits to Free Fire UID {target_uid}"
    }

if __name__ == "__main__":
    bot = create_unbanned_visitor_bot("riadvai_")
    print("Clean Visitor Bot Created:", bot["name"], bot["account_id"])
