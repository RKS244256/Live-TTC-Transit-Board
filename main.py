import requests
from station import station
import math
import asyncio
import numpy as np
from datetime import datetime
import RPi.GPIO as gpio

gpio.setmode(gpio.BCM)
pins = range(5,12)
led_queue = [] #Decently bad programming practice but using a global variable for the queue
def reset_pins():
    for i in pins:
        gpio.setup(i, gpio.IN)
def led_on(led):
    gpio.setup(led[0], gpio.OUT, initial=gpio.HIGH)
    gpio.setup(led[1], gpio.OUT, initial=gpio.LOW)

apiKey = open("apiKey.txt").readline()[:-1]
stations = {}
leds = {'Finch': [5, 6], 'North York Centre': [6, 5], 'Sheppard-Yonge': [5, 7], 'York Mills': [7, 5], 'Lawrence': [5, 8], 'Eglinton': [8, 5], 'Davisville': [5, 9], 'St Clair': [9, 5], 'Summerhill': [5, 10], 'Rosedale': [10, 5], 'Bloor-Yonge': [5, 11], 'Wellesley': [11, 5], 'College': [6, 7], 'TMU': [7, 6], 'Queen': [6, 8], 'King': [8, 6], 'Union': [6, 9], 'St Andrew': [9, 6], 'Osgoode': [6, 10], 'St Patrick': [10, 6], "Queen's Park": [6, 11], 'Museum': [11, 6], 'St George': [7, 8], 'Spadina': [8, 7], 'Dupont': [7, 9], 'St Clair West': [9, 7], 'Cedarvale': [7, 10], 'Glencairn': [10, 7], 'Lawrence West': [7, 11], 'Yorkdale': [11, 7], 'Wilson': [8, 9], 'Sheppard West': [9, 8], 'Downsview Park': [8, 10], 'Finch West': [10, 8], 'York University': [8, 11], 'Pioneer Village': [11, 8], 'Highway 407': [9, 10], 'Vaughan Metropolitan Centre': [10, 9]} #Hardcoded with BCM pin numbers. If you're using other pins, you have to fix it yourself lol.
def get_all_gids(): #AHHHHHH So you need all the stop GIDs in order to first of all get every single thing in one API call to save bandwidth FUCKKKKKKKK hence this function
    station_gids = []
    for i in stations:
        station_gids.append([stations[i].get_fid(), stations[i].get_vmcid()])
    return station_gids

async def refresh_schedules():
    while True:
        for i in stations.keys(): #Clear list to get rid of old data
                stations[i].set_dt([])
        #So we're going to convert the list of gids from the get_all_gids() function to a string that can be fed into params.
        gids = ""
        for i in get_all_gids():
            gids += i[0] + "," + i[0] + ","
        gids = gids[:-1]
        #Now we can contact API since we have everything we need.
        url = "https://external.transitapp.com/v3/public/stop_departures/"
        headers = {"apiKey" : apiKey}
        params = {"global_stop_ids" : gids,
              "max_num_departures" : 10}
        stops = requests.get(url, headers=headers, params=params).json()['route_departures']
        for s in stops: #Is this massively inefficient? Probably.
            dt = []
            # Now that we've got every departure, the info we need (GID & arrival times in unix time) are kinda buried in the json so we need to dig through.
            # On top of that, we need to cross reference the station objects with GIDs and update the departures once we organize them.
            for t in s['itineraries'][0]['schedule_items']: #Digging into json to get to actual arrival times. We can append these to a list.
                dt.append(datetime.fromtimestamp(t['arrival_time']))
            for i in stations.keys():
                if stations[i].get_fid() == s['global_stop_id'] or stations[i].get_vmcid() == s['global_stop_id']:
                    stations[i].set_dt(stations[i].dt + dt)
        await asyncio.sleep(1800) #1800 seconds = 30 minutes

async def refresh_live_cars():
    while True:
        global led_queue
        led_queue.clear()
        time = datetime.now()
        for sn in stations:
            s = stations[sn]
            for d in s.dt:
                if d.hour == time.hour and d.minute == time.minute and d.month == time.month and d.day == time.day: #Checks to the minute, going any finer would make this stupid
                    if stations[sn].get_ledc() in led_queue: # Currently just appends station name to the list but replace with pins when implemented
                        continue
                    led_queue.append(stations[sn].get_ledc())
        print(led_queue)
        print(str(time.hour) + ":" + str(time.minute))
        await asyncio.sleep(60)

async def drive_leds():
    while True:
        delay = 0.00026
        for i in led_queue:
            led_on(i)
            await asyncio.sleep(delay)
            reset_pins()
            await asyncio.sleep(0.000005)
        await asyncio.sleep(0.0000001)

def init():
    #Gets a list of all stations and gids -> We do this everytime in the unlikely event there is a change to line 1. It's worth the 1 extra API call per startup ig
    url = "https://external.transitapp.com/v3/public/route_details/"
    headers = {"apiKey" : apiKey}
    params = {"global_route_id" : "TTC1ON:112634"} # GID for Line 1. Hard coded, I don't think it'll change but you could also take this from the API but it'll cost another call which is not optimal.
    itineraries = requests.get(url, headers=headers, params=params).json()['itineraries']
    #Have to find the max value (# of stations per route). Could it be optimized? Probably. Do I want to do that? Hell no. It's 1:04 and the subway is closing soon
    station_num = 0
    for r in itineraries:
        if len(r["stops"]) > station_num:
            station_num = len(r["stops"])
    #Now we find our station info and create ours objects for each station & store in list
    for r in itineraries:
        if len(r["stops"]) == station_num:
            if r["direction_id"] == 0: #If 0, Vaughan; if 1, Finch as per the API
                for s in r["stops"]: #Check if it exists and modify, else create new object and append to dictionary
                    if s["stop_name"] in stations:
                        stations[s["stop_name"]].set_vmcid(s["global_stop_id"])
                        continue
                    stations[s["stop_name"]] = station(None, s["global_stop_id"], [], leds[s["stop_name"]])
            else:
                for s in r["stops"]:
                    if s["stop_name"] in stations:
                        stations[s["stop_name"]].set_fid(s["global_stop_id"])
                        continue
                    stations[s["stop_name"]] = station(s["global_stop_id"], None, [], leds[s["stop_name"]])
                
        else:
            continue
    reset_pins()

async def tf():
    for i in stations:
        print(i)

async def main():
    await asyncio.gather(refresh_schedules(), refresh_live_cars(), drive_leds())
        

if __name__ == "__main__":
    init()
    asyncio.run(main())

