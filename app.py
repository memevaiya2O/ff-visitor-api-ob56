import asyncio
import os
import sys
import time
from typing import Dict, Any, List
from flask import Flask, jsonify, request

sys.path.insert(0, os.path.dirname(__file__))

from visitor_engine import (
    create_unbanned_visitor_bot,
    batch_visit_profile,
    load_all_visitor_bots
)

app = Flask(__name__)
DEVELOPER_LINK = "https://t.me/TribhujBhai"

@app.get("/")
@app.get("/index")
def index():
    return jsonify({
        "status": "online",
        "service": "Free Fire Profile Visitor API OB56",
        "developer": DEVELOPER_LINK,
        "endpoints": {
            "visit": "/visit?uid={target_uid}&count={number_of_views}",
            "generate": "/gen?count={number_of_bots}&prefix=riadvai_",
            "stats": "/stats"
        }
    })

@app.get("/visit")
def api_visit():
    target_uid_raw = request.args.get("uid") or request.args.get("target_uid") or ""
    count_raw = request.args.get("count") or "10"
    prefix = (request.args.get("prefix") or "riadvai_").strip()
    
    if not target_uid_raw:
        return jsonify({
            "status": "error",
            "developer": DEVELOPER_LINK,
            "error": "Missing required parameter 'uid'"
        }), 400
        
    try:
        target_uid = int(str(target_uid_raw).strip())
        count = min(1000, max(1, int(str(count_raw).strip())))
    except ValueError:
        return jsonify({
            "status": "error",
            "developer": DEVELOPER_LINK,
            "error": "Invalid numeric 'uid' or 'count'"
        }), 400
        
    # Execute batch visits asynchronously
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        res = loop.run_until_complete(batch_visit_profile(target_uid, count=count, prefix=prefix))
    finally:
        loop.close()
        
    return jsonify(res), (200 if res.get("success") else 500)

@app.get("/gen")
def api_gen():
    count_raw = request.args.get("count") or "5"
    prefix = (request.args.get("prefix") or "riadvai_").strip()
    
    try:
        count = min(100, max(1, int(str(count_raw).strip())))
    except ValueError:
        count = 5
        
    generated: List[Dict[str, Any]] = []
    for _ in range(count):
        try:
            bot = create_unbanned_visitor_bot(prefix=prefix)
            generated.append(bot)
        except Exception as e:
            pass
            
    return jsonify({
        "status": "success",
        "developer": DEVELOPER_LINK,
        "count": len(generated),
        "prefix": prefix,
        "accounts": generated
    }), 200

@app.get("/stats")
def api_stats():
    bots = load_all_visitor_bots()
    return jsonify({
        "status": "success",
        "developer": DEVELOPER_LINK,
        "total_visitor_bots": len(bots),
        "bot_prefix": "riadvai_",
        "system_status": "READY"
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
