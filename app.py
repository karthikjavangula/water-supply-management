from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def dashboard():
    # Mock data to display on dashboard
    blocks = [{"name": chr(65+i), "main_tank": 75, "stp_tank": 50, "status": "normal"} for i in range(22)]
    pumps = [{"name": f"Pump{i+1}", "status": "off", "serving": None} for i in range(11)]
    stps = [{"name": f"STP{i+1}", "status": "normal"} for i in range(4)]
    return render_template("dashboard.html", blocks=blocks, pumps=pumps, stps=stps)

@app.route("/block/<block_id>")
def block_details(block_id):
    # Mock block details
    block_data = {
        "name": block_id,
        "main_tank": 15000,
        "stp_tank": 2000,
        "usage_today": 30000,
        "forecast_usage": 50000,
        "filling": False
    }
    return render_template("block.html", block=block_data)

if __name__ == "__main__":
    app.run(debug=True)
