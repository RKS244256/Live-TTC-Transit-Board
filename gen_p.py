stations = ["Finch","North York Centre","Sheppard-Yonge","York Mills","Lawrence","Eglinton","Davisville","St Clair","Summerhill","Rosedale","Bloor-Yonge","Wellesley","College","TMU","Queen","King","Union","St Andrew","Osgoode","St Patrick","Queen's Park","Museum","St George","Spadina","Dupont","St Clair West","Cedarvale","Glencairn","Lawrence West","Yorkdale","Wilson","Sheppard West","Downsview Park","Finch West","York University","Pioneer Village","Highway 407","Vaughan Metropolitan Centre"]

def gp():
    d_stations = {}

    pins = range(5,12)
    x = min(pins)
    y = min(pins)

    if len(p=ins)*(len(pins)-1) < len(stations):
        raise ValueError("More stations than pins")
    for i in range(0, len(stations), 2):
        y+=1
        if y == x:
                y+=1
        if y > max(pins):
            y = min(pins)
            x += 1
        while [y,x] in d_stations.values():
            y += 1
            if y == x:
                y+=1
            if y > max(pins):
                y = min(pins)
                x += 1
        if stations[i] in d_stations:
            i+=1
        d_stations[stations[i]] = [x,y]
        d_stations[stations[i+1]] = [y,x]
        
    #for i in d_stations:
    #    print(i + " : " + str(d_stations[i]))
    return d_stations

