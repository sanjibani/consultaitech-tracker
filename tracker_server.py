
"""
Deploy this to Railway.app or Render.com (free tier) for full tracking.
Set TRACKER_DOMAIN=https://track.consultaitech.online in your DNS.
"""
from flask import Flask, request, redirect, send_file, jsonify
import json, io, datetime
from pathlib import Path

app = Flask(__name__)
LOG = "tracking_log.json"

def load_log():
    return json.loads(Path(LOG).read_text()) if Path(LOG).exists() else []

def save_log(data):
    Path(LOG).write_text(json.dumps(data, indent=2))

@app.route("/open")
def track_open():
    tid  = request.args.get("id", "")
    log  = load_log()
    for entry in log:
        if entry["tracking_id"] == tid and not entry["opened"]:
            entry["opened"]    = True
            entry["open_time"] = datetime.datetime.now().isoformat()
            entry["ip"]        = request.remote_addr
            entry["ua"]        = request.headers.get("User-Agent", "")
    save_log(log)
    # Return transparent 1x1 GIF
    pixel = bytes([
        0x47,0x49,0x46,0x38,0x39,0x61,0x01,0x00,0x01,0x00,
        0x80,0x00,0x00,0xff,0xff,0xff,0x00,0x00,0x00,0x21,
        0xf9,0x04,0x00,0x00,0x00,0x00,0x00,0x2c,0x00,0x00,
        0x00,0x00,0x01,0x00,0x01,0x00,0x00,0x02,0x02,0x44,
        0x01,0x00,0x3b
    ])
    return send_file(io.BytesIO(pixel), mimetype="image/gif")

@app.route("/click")
def track_click():
    tid  = request.args.get("id", "")
    dest = request.args.get("dest", "https://www.consultaitech.online/")
    log  = load_log()
    for entry in log:
        if entry["tracking_id"] == tid:
            entry["clicks"]     += 1
            entry["last_click"]  = datetime.datetime.now().isoformat()
    save_log(log)
    return redirect(dest)

@app.route("/stats")
def stats():
    log = load_log()
    opened  = [e for e in log if e.get("opened")]
    clicked = [e for e in log if e.get("clicks", 0) > 0]
    return jsonify({
        "total_sent":   len(log),
        "total_opened": len(opened),
        "total_clicked":len(clicked),
        "open_rate":    f"{len(opened)/max(len(log),1)*100:.1f}%",
        "click_rate":   f"{len(clicked)/max(len(log),1)*100:.1f}%",
        "leads":        log
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
