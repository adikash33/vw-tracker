import os
import time
import requests

WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


def send_discord_alert(message):
  if WEBHOOK_URL:
    payload = {
        "content": (
            "🚨 **🔥 MAJOR VW VIRTUS FACELIFT UPDATE DETECTED! 🔥** 🚨\n"
            f"{message}"
        )
    }
    requests.post(WEBHOOK_URL, json=payload)


def check_booking_api():
  """Checks the transactional booking portal database (Model ID 30)"""
  url = "https://www.volkswagenlabs.co.in/onlinebookingpublish/api/getmodeldata/30"
  try:
    response = requests.get(url, timeout=10)
    data = response.json()
    variants = data.get("modelData", {}).get("Variants", [])

    # Criteria: Multiple variants or new 8-speed transmission codes appearing
    is_facelift = len(variants) > 1 or any(
        "8" in str(v.get("TransmissionType", "")) for v in variants
    )

    if is_facelift:
      variant_names = [v.get("VariantName", "Unknown") for v in variants]
      formatted_variants = "\n".join([f"• {name}" for name in variant_names])
      msg = (
          "**[Booking API / Model 30 Updated]**\n"
          f"Found {len(variants)} variants:\n{formatted_variants}\n"
          "Check the booking portal immediately!"
      )
      send_discord_alert(msg)
      print("Booking API facelift triggered!")
    else:
      print(
          f"[{time.strftime('%H:%M:%S')}] Booking API (Model 30): Still legacy"
          f" data ({len(variants)} variant)."
      )
  except Exception as e:
    print(f"Error checking Booking API: {e}")


def check_mofa_cardata():
  """Checks the master configurator catalog feed for the /new-virtus node"""
  url = "https://www.volkswagen.co.in/en/tools/model-structure.mofa-cardata.json"
  try:
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(url, headers=headers, timeout=10)
    data = response.json()

    new_virtus_node = data.get("data", {}).get("/new-virtus", {})
    coming_soon = new_virtus_node.get("comingSoon", True)
    highlight_features = new_virtus_node.get("highlightFeatures", [])

    # Criteria: comingSoon turns False OR features array starts filling up
    is_updated = (not coming_soon) or (len(highlight_features) > 0)

    if is_updated:
      msg = (
          "**[Master Configurator / MOFA Updated]**\n"
          f"- Coming Soon Flag: `{coming_soon}`\n"
          f"- Features Loaded: `{len(highlight_features)}`\n"
          "The frontend spec catalog has been seeded!"
      )
      send_discord_alert(msg)
      print("MOFA catalog facelift triggered!")
    else:
      print(
          f"[{time.strftime('%H:%M:%S')}] MOFA Catalog: `/new-virtus` is still"
          " a placeholder."
      )
  except Exception as e:
    print(f"Error checking MOFA feed: {e}")


if __name__ == "__main__":
  print(
      f"--- Starting Master VW Virtus Check at"
      f" {time.strftime('%Y-%m-%d %H:%M:%S')} ---"
  )
  check_booking_api()
  check_mofa_cardata()
