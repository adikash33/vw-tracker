import os
import time
import requests

WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


def send_discord_alert(message):
  if WEBHOOK_URL:
    payload = {"content": f"🚨 **VW VIRTUS FACELIFT VARIANTS DROPPED!** 🚨\n{message}"}
    requests.post(WEBHOOK_URL, json=payload)


def check_volkswagen():
  url = "https://www.volkswagenlabs.co.in/onlinebookingpublish/api/getmodeldata/30"
  try:
    response = requests.get(url, timeout=10)
    data = response.json()
    variants = data.get("modelData", {}).get("Variants", [])

    # Extract variant names for tracking
    variant_names = [v.get("VariantName", "Unknown") for v in variants]

    # Condition: Triggers if there are multiple variants OR if it's no longer just the old single GT Plus Sport
    is_updated = len(variants) > 1 or any(
        "8" in str(v.get("TransmissionType", "")) for v in variants
    )

    if is_updated:
      formatted_variants = "\n".join([f"• {name}" for name in variant_names])
      alert_message = (
          f"Model 30 has been updated with new variants!\n**Found {len(variants)}"
          f" variants:**\n{formatted_variants}\n\nCheck the portal"
          " immediately!"
      )
      send_discord_alert(alert_message)
      print("Facelift variant matrix detected and alert sent!")
    else:
      print(
          f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Still legacy data. Current"
          f" variants: {variant_names}"
      )

  except Exception as e:
    print(f"Error checking API: {e}")


if __name__ == "__main__":
  check_volkswagen()
