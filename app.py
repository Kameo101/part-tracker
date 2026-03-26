from flask import Flask, render_template, request
import requests

app = Flask(__name__)


def search_with_api(query):
    url = "https://serpapi.com/search"
    params = {
        "engine": "google_shopping",
        "q": query,
        # <--- KEEP YOUR KEY HERE
        "api_key": "fec24b4160d54613227bcfa714fb425eba4fde75978b5a89035b0cf642a576c7",
        "num": 40  # Requesting up to 40 results instead of the default
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        # Grab all the results, not just the top 5
        return data.get("shopping_results", [])
    else:
        return []


@app.route("/", methods=["GET", "POST"])
def home():
    results = []
    query = ""

    if request.method == "POST":
        query = request.form.get("part_name")
        sort_by = request.form.get("sort_by")
        max_price = request.form.get("max_price")

        # 1. Get the big list of raw data from the API
        raw_results = search_with_api(query)

        # 2. FILTERING: If the user typed a max price, filter the list
        if max_price:
            try:
                max_price_float = float(max_price)
                # Keep only items where the 'extracted_price' is less than the max
                results = [item for item in raw_results if item.get(
                    'extracted_price', 0) <= max_price_float]
            except ValueError:
                results = raw_results  # If they typed letters instead of numbers, ignore it
        else:
            results = raw_results

        # 3. SORTING: Python sorts the remaining list based on the dropdown choice
        if sort_by == "price_low":
            # Sorts by the raw number (e.g., 42.73) instead of the string "$42.73"
            results.sort(key=lambda x: x.get('extracted_price', 0))
        elif sort_by == "price_high":
            results.sort(key=lambda x: x.get(
                'extracted_price', 0), reverse=True)
        # If "relevancy", we do nothing because the API returns it by relevancy by default

    return render_template("index.html", results=results, query=query)


if __name__ == "__main__":
    app.run(debug=True)
