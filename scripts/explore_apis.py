import requests
TRANSPORT_URL="https://api.open-data.cui.wroclaw.pl/od3-records/data/14"
METEO_URL="https://api.open-meteo.com/v1/forecast?latitude=51.1079&longitude=17.0385&hourly=temperature_2m,precipitation,weather_code,wind_speed_10m&timezone=auto&forecast_days=1"

def requests_check(url):
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        return response.json()
    else:
        print(response.status_code)
        return None

def explore_transport(data):
    if not data:
        return
    else:
        print(f'count value:{data.get("count")}')
        results = data.get("results")
        if not results:
            print(f"No results")
        else:
            print(f'results: {len(results)} ')
            first_three = results[:3]
            for each in first_three:
                print(each)
            first_result = results[0]
            if isinstance(first_result, dict):
                print("KEYS in result")
                for result_key in first_result:
                    print(result_key)

                nested_data = first_result.get("data")
                if isinstance(nested_data, dict):
                    print("KEYS in data")
                    for nested_key in nested_data:
                        print(nested_key)

def explore_weather(data):
    if not data:
        return
    else:
        for key in data:
            print(key)
    hourly = data.get("hourly")
    if not hourly:
        print(f"No results for hourly")
    else:
        if isinstance(hourly, dict):
            print("KEYS in hourly")
            for hourly_key in hourly:
                print(hourly_key)
            time = hourly.get("time")
            temp = hourly.get("temperature_2m")
            prec = hourly.get("precipitation")
            if isinstance(time, list) and time:
                print(f"time length: {len(time)}")
                if isinstance(temp, list) and len(temp) > 1:
                    if isinstance(prec, list) and len(prec) > 1:
                        print(f'{time[0]},{temp[0]},{prec[0]}\n{time[1]},{temp[1]},{prec[1]}\n')

if __name__ == '__main__':
    print("transport data response:")
    explore_transport(requests_check(TRANSPORT_URL))
    print('')
    print("weather data response:")
    explore_weather(requests_check(METEO_URL))