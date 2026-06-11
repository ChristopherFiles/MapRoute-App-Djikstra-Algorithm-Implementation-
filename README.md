# Interactive Map Routing System with Dijkstra Concept (Flask + Leaflet)

## Description

This project is a web-based interactive map application that allows users to find the shortest route between two locations in real time. The system integrates a Python Flask backend with a Leaflet.js frontend for map visualization, using OpenStreetMap data.

Users can select a starting point and destination directly by clicking on the map. The system will then calculate and display the optimal route, including a smooth animated path.

Although the routing process uses the OSRM (Open Source Routing Machine) API, the underlying concept is based on graph traversal and shortest path algorithms such as Dijkstra and A*.

---

## Key Features

* Interactive map visualization using Leaflet.js
* Click-based input for start and destination points
* Real-time shortest path calculation
* Route visualization using polyline
* Animated marker movement along the route
* Automatic zoom to route bounds
* Map reset functionality
* Lightweight Flask backend

---

## Algorithm Concept

This project demonstrates the application of graph-based algorithms in real-world systems.

* Dijkstra’s Algorithm for shortest path calculation
* A* Algorithm (used internally by routing engines like OSRM)

The road network is treated as a graph, where intersections represent nodes and roads represent edges with weights such as distance or time.

---

## Tech Stack

### Backend

* Python
* Flask

### Frontend

* HTML
* CSS
* JavaScript
* Leaflet.js

### Data and Routing

* OpenStreetMap (OSM)
* OSRM API

---

## Project Structure

```
map-routing-app/
│
├── app.py
├── templates/
│   └── index.html
└── static/
```

---

## Installation and Setup

### 1. Clone Repository

```
git clone https://github.com/your-username/map-routing-app.git
cd map-routing-app
```

### 2. Install Dependencies

```
pip install flask
```

### 3. Run Application

```
python app.py
```

### 4. Open in Browser

```
http://127.0.0.1:5000
```

---

## Usage

1. Click on the map to set the starting point
2. Click again to set the destination
3. The system will calculate and display the shortest route
4. The marker will animate along the route
5. Click again anywhere on the map to reset

---

## Future Improvements

* Location search using geocoding
* Estimated travel time calculation
* Multiple transportation modes (driving, walking, cycling)
* Route history and analytics
* Deployment to cloud or VPS
* Custom implementation of Dijkstra without external API

---

## Educational Value

This project helps in understanding:

* Graph data structures
* Shortest path algorithms
* Real-world application of Dijkstra
* Integration between backend and frontend
* Working with map-based APIs

---

## License

This project is open-source and available under the MIT License.

---

## Acknowledgements

* OpenStreetMap contributors
* OSRM (Open Source Routing Machine)
* Leaflet.js community

---

## Notes

This project demonstrates how classical computer science algorithms can be applied to real-world navigation systems. It is suitable for academic purposes, portfolio development, and further system expansion.

---

## Website:

https://maproute-sael.vercel.app/
