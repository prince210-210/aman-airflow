import requests
from datetime import datetime, timedelta,date
import pandas as pd
import matplotlib.pyplot as plt


def get_past_seven_days_dates():
    """Generates a list of dates for the last 7 days."""
    today = date.today()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    return dates


def fetch_weather_data(lat, lon):
    """Fetches historical weather data from the Open-Meteo Archive API."""
    dates = get_past_seven_days_dates()
    start_date = dates[0]
    end_date = dates[-1]

    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date={start_date}&end_date={end_date}"
        f"&daily=temperature_2m_max,temperature_2m_min"
        f"&timezone=UTC"
    )
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def analyze_weather(data):
    """
    Analyzes the weather data to find highs, lows, and anomalies,
    then prints the results.
    """
    if 'daily' not in data:
        print("Error: 'daily' data not found in the API response.")
        return

    # Convert to a pandas DataFrame for easier plotting and analysis
    df = pd.DataFrame(data['daily'])
    df['time'] = pd.to_datetime(df['time'])

    ## Print the weather records from the last 7 days
    print("## 📅 Weather Records for Last 7 Days in Hyderabad 🌡️\n")
    print(df.to_string(index=False))

    ## Find highest and lowest temp in last 7 days
    highest_temp = df['temperature_2m_max'].max()
    lowest_temp = df['temperature_2m_min'].min()

    ## Find the days with the highest and lowest temp
    date_highest = df[df['temperature_2m_max'] == highest_temp]['time'].dt.strftime('%Y-%m-%d').to_list()
    date_lowest = df[df['temperature_2m_min'] == lowest_temp]['time'].dt.strftime('%Y-%m-%d').to_list()

    print("\n---\n")
    print("## 📈 Temperature Extremes\n")
    print(f"Highest temperature recorded: {highest_temp}°C on {', '.join(date_highest)}")
    print(f"Lowest temperature recorded: {lowest_temp}°C on {', '.join(date_lowest)}")

    print("\n---\n")
    ## Spot the anomalies
    anomalies = []
    # Anomaly is defined as a sudden change of > 8°C in max temp compared to the previous day
    print("## 🚨 Anomalies Detected\n")
    for i in range(1, len(df)):
        max_temp_diff = abs(df.loc[i, 'temperature_2m_max'] - df.loc[i - 1, 'temperature_2m_max'])
        if max_temp_diff > 8:
            anomalies.append((df.loc[i, 'time'].strftime('%Y-%m-%d'), max_temp_diff))

    if anomalies:
        print("Sudden temperature changes (> 8°C) detected:")
        for anomaly_date, diff in anomalies:
            print(f" - On {anomaly_date}: A change of {diff:.2f}°C was observed.")
    else:
        print("No significant anomalies detected based on temperature change.")

    # Call the plotting function
    plot_weather_data(df)


def plot_weather_data(df):
    """Creates a Matplotlib plot of the temperature data."""
    plt.style.use('seaborn-v0_8-darkgrid')

    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot Max and Min temperatures
    ax.plot(df['time'], df['temperature_2m_max'], marker='o', linestyle='-', color='red', label='Max Temp (°C)')
    ax.plot(df['time'], df['temperature_2m_min'], marker='o', linestyle='-', color='blue', label='Min Temp (°C)')

    # Add title and labels
    ax.set_title('Daily Temperatures in Hyderabad (Last 7 Days)', fontsize=16)
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Temperature (°C)', fontsize=12)

    # Format x-axis for dates
    plt.xticks(rotation=45)
    plt.gca().xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%b %d'))
    plt.gca().xaxis.set_major_locator(plt.matplotlib.dates.DayLocator())

    ax.legend()
    plt.tight_layout()
    plt.show()


def main():
    """Main function to run the weather analysis for Hyderabad."""
    latitude = 17.3850
    longitude = 78.4867

    try:
        print(f"Fetching weather data for Hyderabad ({latitude}, {longitude})...")
        weather_data = fetch_weather_data(latitude, longitude)
        analyze_weather(weather_data)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()