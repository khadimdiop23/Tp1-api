import requests

def get_city_coordinates(city):
    """
    Récupère les coordonnées GPS d'une ville via l'API Nominatim
    """
    url = f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1"
    headers = {'User-Agent': 'API-Geo-Flask/1.0'}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if data:
            return {
                "city": city,
                "latitude": float(data[0]["lat"]),
                "longitude": float(data[0]["lon"])
            }
    return None
