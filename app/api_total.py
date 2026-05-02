import requests
import time

# API URL
URL = "http://178.104.241.1:8000/myapi/recharges?limit=1000000"

# API KEY
HEADERS = {
    "x-api-key": "K0oItaj3Ob8De$F160dD@KGPaUsVl5"
}


def fetch_and_calculate():
    start_time = time.time()  # ⏱ start

    try:
        response = requests.get(URL, headers=HEADERS)

        if response.status_code != 200:
            print(f"❌ Failed! Status Code: {response.status_code}")
            return

        data = response.json()
        items = data.get("data", [])

        total_amount = 0
        total_count = 0

        for item in items:
            if item.get("status") == "success":
                total_count += 1
                try:
                    total_amount += int(item.get("amount", 0))
                except:
                    pass

        end_time = time.time()  # ⏱ end
        total_time = end_time - start_time

        print("\n📊 RESULT:")
        print(f"👉 Total Items: {total_count}")
        print(f"👉 Total Amount: {total_amount} AFN")
        print(f"⏱ Time Taken: {total_time:.2f} seconds")

    except Exception as e:
        print("❌ Error:", e)


if __name__ == "__main__":
    fetch_and_calculate()