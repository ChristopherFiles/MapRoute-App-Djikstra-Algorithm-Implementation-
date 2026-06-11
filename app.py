# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║          MAP ROUTING APP - Backend (Flask)                   ║
║  Sistem routing berbasis peta menggunakan OSRM API           ║
║  Algoritma: Dijkstra / A* (via OSRM engine)                  ║
╚══════════════════════════════════════════════════════════════╝

Cara menjalankan:
  1. pip install flask flask-cors requests
  2. python app.py
  3. Buka browser: http://localhost:5000
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import requests
import json

# Inisialisasi Flask app
app = Flask(__name__)
CORS(app)  # Izinkan cross-origin requests

# ─────────────────────────────────────────────
# Konfigurasi OSRM API
# OSRM menggunakan algoritma Contraction Hierarchies (berbasis Dijkstra)
# untuk mencari rute tercepat di jaringan jalan OpenStreetMap
# ─────────────────────────────────────────────
OSRM_BASE_URL = "https://router.project-osrm.org/route/v1"

# Profile transportasi yang tersedia
TRANSPORT_PROFILES = {
    "driving": "driving",   # Mobil/Kendaraan bermotor
    "walking": "foot",      # Jalan kaki
    "cycling": "bike"       # Sepeda
}


# ─────────────────────────────────────────────
# ROUTE: Halaman utama
# ─────────────────────────────────────────────
@app.route("/")
def index():
    """Render halaman utama aplikasi."""
    return render_template("index.html")


# ─────────────────────────────────────────────
# API: Hitung rute antara dua titik
# ─────────────────────────────────────────────
@app.route("/api/route", methods=["POST"])
def get_route():
    """
    Menghitung rute tercepat menggunakan OSRM API.
    
    Request body (JSON):
        {
            "start": {"lat": float, "lng": float},
            "end":   {"lat": float, "lng": float},
            "mode":  "driving" | "walking" | "cycling"
        }
    
    Response (JSON):
        {
            "success": bool,
            "distance": float,       # dalam kilometer
            "duration": float,       # dalam menit
            "geometry": [...],       # koordinat polyline [[lat, lng], ...]
            "steps": [...]           # langkah navigasi
        }
    """
    try:
        data = request.get_json()

        # Validasi input
        if not data or "start" not in data or "end" not in data:
            return jsonify({
                "success": False,
                "error": "Parameter 'start' dan 'end' wajib diisi."
            }), 400

        start = data["start"]   # {"lat": ..., "lng": ...}
        end   = data["end"]     # {"lat": ..., "lng": ...}
        mode  = data.get("mode", "driving")

        # Validasi koordinat
        if not all(k in start for k in ["lat", "lng"]) or \
           not all(k in end   for k in ["lat", "lng"]):
            return jsonify({
                "success": False,
                "error": "Koordinat tidak valid. Harus berisi 'lat' dan 'lng'."
            }), 400

        # Tentukan profile OSRM
        profile = TRANSPORT_PROFILES.get(mode, "driving")

        # ── Bangun URL OSRM ──
        # Format: /route/v1/{profile}/{lng,lat};{lng,lat}
        # Perhatian: OSRM menggunakan format longitude,latitude (bukan lat,lng!)
        coords = f"{start['lng']},{start['lat']};{end['lng']},{end['lat']}"
        url = f"{OSRM_BASE_URL}/{profile}/{coords}"

        params = {
            "overview": "full",          # Dapatkan geometri rute lengkap
            "geometries": "geojson",     # Format GeoJSON untuk koordinat
            "steps": "true",             # Sertakan langkah navigasi
            "annotations": "false"       # Skip data tambahan yang tidak perlu
        }

        # ── Panggil OSRM API ──
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        osrm_data = response.json()

        # Periksa status respons OSRM
        if osrm_data.get("code") != "Ok":
            return jsonify({
                "success": False,
                "error": f"OSRM Error: {osrm_data.get('message', 'Rute tidak ditemukan.')}"
            }), 404

        # ── Ekstrak data rute ──
        route = osrm_data["routes"][0]
 
        geojson_coords = route["geometry"]["coordinates"]
        leaflet_coords = [[coord[1], coord[0]] for coord in geojson_coords]

        steps = []
        if route.get("legs"):
            for leg in route["legs"]:
                for step in leg.get("steps", []):
                    maneuver = step.get("maneuver", {})
                    steps.append({
                        "instruction": step.get("name", ""),
                        "type": maneuver.get("type", ""),
                        "modifier": maneuver.get("modifier", ""),
                        "distance": round(step.get("distance", 0) / 1000, 2),  # km
                        "duration": round(step.get("duration", 0) / 60, 1),    # menit
                    })

        return jsonify({
            "success":    True,
            "distance":   round(route["distance"] / 1000, 2),   # Meter → Kilometer
            "duration":   round(route["duration"] / 60, 1),      # Detik → Menit
            "geometry":   leaflet_coords,                         # [[lat, lng], ...]
            "steps":      steps,
            "mode":       mode
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "success": False,
            "error": "Request timeout. Periksa koneksi internet Anda."
        }), 504

    except requests.exceptions.ConnectionError:
        return jsonify({
            "success": False,
            "error": "Tidak dapat terhubung ke OSRM API. Periksa koneksi internet."
        }), 503

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Terjadi kesalahan: {str(e)}"
        }), 500


# ─────────────────────────────────────────────
# API: Geocoding - Cari koordinat dari nama tempat
# Menggunakan Nominatim (OpenStreetMap geocoder)
# ─────────────────────────────────────────────
@app.route("/api/geocode", methods=["GET"])
def geocode():
    """
    Mengubah nama tempat menjadi koordinat (lat, lng).
    
    Query params:
        q: str - nama tempat / alamat
    
    Response (JSON):
        {
            "success": bool,
            "results": [
                {"name": str, "lat": float, "lng": float, "display_name": str},
                ...
            ]
        }
    """
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"success": False, "error": "Parameter 'q' wajib diisi."}), 400

    try:
        # Nominatim API (gratis, berbasis OpenStreetMap)
        nominatim_url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q":              query,
            "format":         "json",
            "limit":          5,
            "addressdetails": 1
        }
        headers = {
            # Nominatim mensyaratkan User-Agent yang informatif
            "User-Agent": "MapRoutingApp/1.0 (educational project)"
        }

        response = requests.get(nominatim_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        results_raw = response.json()

        results = [
            {
                "name":         item.get("display_name", "").split(",")[0],
                "lat":          float(item["lat"]),
                "lng":          float(item["lon"]),
                "display_name": item.get("display_name", "")
            }
            for item in results_raw
        ]

        return jsonify({"success": True, "results": results})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────────
# Jalankan server
# ─────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    import io
    # Fix encoding untuk Windows terminal
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    print("=" * 55)
    print("  [MAP]  Map Routing App - Flask Server")
    print("  [OK]   Buka browser: http://localhost:5000")
    print("  [STOP] Tekan Ctrl+C untuk menghentikan server")
    print("=" * 55)
    app.run(debug=True, host="0.0.0.0", port=5000)
