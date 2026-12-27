import requests
import xml.etree.ElementTree as et
from datetime import datetime
def get_usd_data():
    url = "https://www.cbr-xml-daily.ru/daily_json.js"
    response = requests.get(url)
    response.raise_for_status()
    data=response.json()
    usd=data['Valute']['USD']
    date=data['Date']
    nominal=usd['Nominal']
    rate=usd['Value']
    return{
        "date":date,
        "nominal":nominal,
        "rate":rate
    }
def get_usd_history(start_date,end_date):
    url="https://www.cbr.ru/scripts/XML_dynamic.asp"
    params={
        "date_req1":start_date.strftime("%d.%m.%Y"),
        "date_req2":end_date.strftime("%d.%m.%Y"),
        "VAL_NM_RQ":"R01235"
    }
    response=requests.get(url,params=params)
    response.raise_for_status()
    root=et.fromstring(response.content)
    records=root.findall("Record")
    history=[]
    for record in records:
        date=record.get("Date")
        date=datetime.strptime(date,"%d.%m.%Y").strftime("%Y-%m-%d")
        nominal=int(record.find("Nominal").text)
        rate=float(record.find("Value").text.replace(",","."))
        history.append({
            "date":date,
            "nominal":nominal,
            "rate":rate
        })
    return history 