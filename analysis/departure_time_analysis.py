# Departure time analysis looking at the median delay in minutes and relation between departure time and delays 


#hid points with under 15 flights 
#   x-axis = scheduled departure time (every minute of the day)
# y-axis = median departure delay in minutes at that scheduled time


import pandas as pd


MIN_FLIGHTS = 15 

def format_time(minute_of_day):
    """Turn minutes into standard time"""
    hour, minute = minute_of_day // 60, minute_of_day % 60
    period = "AM" 
    if hour < 12:
        period = "AM"
    else:
        period = "PM"
    return f"{hour % 12 or 12}:{minute:02d} {period}"


#remove canclled and empty delay value 
def clean_flights(df):
    departed = df[df["cancelled"] == 0].dropna(
        subset = ["departure_delay_minutes"]
    ).copy()
    hours = departed["scheduled_departure"].str[:2].astype(int) % 24
    minutes = departed["scheduled_departure"].str[3:5].astype(int)
    departed["minute_of_day"] = hours * 60 + minutes

    return departed

#using medium and grouping by scheduled time
def median_delay_by_min(df):

    departed = clean_flights(df)  
    per_minute = departed.groupby("minute_of_day")["departure_delay_minutes"].agg(
        flights="count", median_delay="median"
    )

    per_minute = per_minute[per_minute["flights"] >= MIN_FLIGHTS]

    line_points = []
    for minute, row in per_minute.iterrows():
        line_points.append({
            "time": format_time(minute),
            "minute_of_day": int(minute),
            "flights": int(row["flights"]),
            "median_delay": round(float(row["median_delay"]), 1),
        })

    return line_points
    

