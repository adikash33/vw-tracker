import os
import time
import requests

# Discord webhook URL is pulled securely from GitHub Secrets
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


def send_discord_alert(message):
  if WEBHOOK_URL:
    payload = {"content": f"🚨 **VW VIRTUS FACELIFT ALERT!** 🚨\n{message}"}
    requests.post(WEBHOOK_URL, json=payload)


def check_volkswagen():
  url = "https://www.volkswagenlabs.co.in/onlinebookingpublish/api/getmodeldata/30"
  try:
    response = requests.get(url, timeout=10)
    data = response.json()
    variants = data.get("modelData", {}).get("Variants", [])

    # TEST LINE: sends a ping on every check so you can verify Discord works right now
    send_discord_alert(
        f"Tracker check ran successfully. Current variants count: {len(variants)}"
    )

    # Checks if multiple variants or new transmission types are populated
    is_facelift = len(variants) > 1 or any(
        "8" in str(v.get("TransmissionType", "")) for v in variants
    )

    if is_facelift:
      send_discord_alert(
          f"Model 30 has changed! Found {len(variants)} variants. Check the"
          " booking portal immediately!"
      )
      print("Facelift detected and alert sent!")
    else:
      print(
          f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Still legacy data. Variants"
          f" count: {len(variants)}"
      )

  except Exception as e:
    print(f"Error checking API: {e}")


if __name__ == "__main__":
  check_volkswagen()
