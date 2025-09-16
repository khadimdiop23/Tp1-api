from flask import Flask, jsonify, request
from utils import get_city_coordinates
import requests

ORS_API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjE3YjAwMGY3ZGE5MTRlYjZiMWJjZGNmYjEzZTFmYzFmIiwiaCI6Im11cm11cjY0In0="

app = Flask(__name__)
search_history = []

def calculate_distance(city1, city2):
    """
    Calcule la distance entre deux villes
    """
    coords1 = get_city_coordinates(city1)
    coords2 = get_city_coordinates(city2)
    
    if not coords1 or not coords2:
        return None
    
    url = "https://api.openrouteservice.org/v2/directions/driving-car"
    headers = {
        "Authorization": ORS_API_KEY,
        "Content-Type": "application/json"
    }
    
    body = {
        "coordinates": [
            [coords1["longitude"], coords1["latitude"]],
            [coords2["longitude"], coords2["latitude"]]
        ]
    }
    
    response = requests.post(url, headers=headers, json=body)
    if response.status_code == 200:
        data = response.json()
        if "routes" in data and data["routes"]:
            route = data["routes"][0]
            distance = route["summary"]["distance"] / 1000
            duration = route["summary"]["duration"] / 60
            
            return {
                "from": city1,
                "to": city2,
                "distance_km": round(distance, 2),
                "duration_minutes": round(duration, 2)
            }
    return None

@app.route('/')
def hello():
    return jsonify({
        "message": "API Géographique",
        "endpoints": {
            "/": "Message de bienvenue",
            "/coords/<city>": "Coordonnées GPS d'une ville",
            "/distance?from=<ville>&to=<ville>": "Distance entre deux villes",
            "/history": "Historique des rechercheess"
        }
    })

@app.route('/coords/<city>')
def get_coordinates(city):
    result = get_city_coordinates(city)
    if result is None:
        return jsonify({"error": f"Ville '{city}' non trouvée"}), 404
    return jsonify(result)

@app.route('/distance')
def calculate_distance_between_cities():
    from_city = request.args.get('from')
    to_city = request.args.get('to')
    
    if not from_city or not to_city:
        return jsonify({"error": "Paramètres 'from' et 'to' requis"}), 400
    
    distance_data = calculate_distance(from_city, to_city)
    
    if distance_data is None:
        return jsonify({"error": "Erreur lors du calcul de la distance"}), 500
    
    result = distance_data
    
    search_history.append({
        "from_city": from_city,
        "to_city": to_city,
        "distance_km": distance_data["distance_km"],
        "duration_minutes": distance_data["duration_minutes"]
    })
    
    return jsonify(result)

@app.route('/history')
def get_history():
    return jsonify({
        "total_searches": len(search_history),
        "history": search_history
    })

@app.route('/history', methods=['DELETE'])
def clear_history():
    global search_history
    search_history = []
    return jsonify({"message": "Historique vidé"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)