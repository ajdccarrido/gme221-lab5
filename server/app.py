from flask import Flask, request, jsonify, send_from_directory 
from models import fetch_raster_from_db, generate_flood_hazard_map, fetch_parcels_by_ass_actual
from flask_cors import CORS 
import os 
from io import BytesIO 
 
app = Flask(__name__) 
CORS(app)  # Allow requests from other domains 
 
# Ensure the 'static' folder exists for storing generated images 
if not os.path.exists('static'): 
    os.makedirs('static') 
 
@app.route('/api/flood_hazard_map', methods=['GET']) 
def get_flood_hazard_map(): 
    """ 
    This API endpoint generates a flood hazard map based on a flood threshold and returns its URL. 
     
    Query Parameters: 
        flood_threshold (float): Elevation threshold for the flood hazard map (default is 20 meters). 
         
    Returns: 
        JSON: Image URL and bounding box coordinates in EPSG:4326. 
    """ 
    try: 
        flood_threshold = float(request.args.get('flood_threshold', 20))  # Default to 20 if not provided 
    except ValueError: 
        return "Invalid flood threshold value.", 400 
     
    # Fetch raster data and bounding box (already in EPSG:4326) 
    raster_data, xmin, ymin, xmax, ymax = fetch_raster_from_db() 
 
    # Generate the flood hazard map 
    img_io = generate_flood_hazard_map(raster_data, flood_threshold) 
 
    # Save the image to the 'static' folder 
    img_filename = 'flood_hazard_map.png' 
    img_path = os.path.join('static', img_filename) 
 
    # Write the image to a file 
    with open(img_path, 'wb') as img_file: 
        img_file.write(img_io.read()) 
 
    # Construct the image URL 
    img_url = f"http://127.0.0.1:5000/static/{img_filename}" 
 
    print(f"Image saved at: {img_url}") 
 
    # Return the image URL and bounding box coordinates 
    return jsonify({ 
        'imgURL': img_url, 
        'bounds': { 
            'xmin': xmin, 
            'ymin': ymin, 
            'xmax': xmax, 
            'ymax': ymax 
        }
    })

@app.route('/api/parcels', methods=['GET'])
def get_parcels():
    # Get the 'ass_actual' query parameter
    ass_actual = request.args.get('ass_actual', type=str)

    if ass_actual:
        # Fetch parcels based on ass_actual
        parcels_geojson = fetch_parcels_by_ass_actual(ass_actual)
        return jsonify(parcels_geojson)
    else:
        return jsonify({"error": "Missing 'ass_actual' parameter"}), 400

if __name__ == '__main__':
    app.run(debug=True)