import os
import time
import requests

WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


def send_discord_alert(message):
  if WEBHOOK_URL:
    payload = {"content": f"🚨 **VW CONFIGURATOR (MOFA) UPDATED!** 🚨\n{message}"}
    requests.post(WEBHOOK_URL, json=payload)


def check_mofa_cardata():
  # Target the master configurator feed instead of the booking api
  url = "https://www.volkswagen.co.in/en/tools/model-structure.mofa-cardata.json"
  try:
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(url, headers=headers, timeout=10)
    data = response.json()

    # Look specifically at the /new-virtus node in the catalog
    new_virtus_node = data.get("data", {}).get("/new-virtus", {})
    coming_soon = new_virtus_node.get("comingSoon", True)
    highlight_features = new_virtus_node.get("highlightFeatures", [])

    # Condition: Triggers if comingSoon turns False OR if feature arrays start populating
    is_updated = (not coming_soon) or (len(highlight_features) > 0)

    if is_updated:
      alert_message = (
          "The `/new-virtus` node in `mofa-cardata.json` has changed!\n- Coming"
          f" Soon flag: `{comingSoon}`\n- Features loaded:"
          f" `{len(highlight_features)}`\n\nCheck the configuration feed"
          " immediately!"
      )
      send_discord_alert(alert_message)
      print("MOFA catalog updated and alert sent!")
    else:
      print(
          f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] `/new-virtus` node is still"
          " a placeholder (comingSoon: True, features: 0)."
      )

  except Exception as e:
    print(f"Error checking MOFA feed: {e}")


if __name__ == "__main__":
  check_mofa_cardata()
