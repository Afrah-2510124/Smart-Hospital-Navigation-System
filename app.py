
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import math
import heapq
import time

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="MediNav | Smart Hospital",
    page_icon="🏥",
    layout="wide"
)

# ==========================================
# CUSTOM WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #12304a;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    text-align: center;
}

.metric-number {
    font-size: 30px;
    font-weight: bold;
    color: #087e8b;
}

.metric-label {
    color: #64748b;
    font-size: 14px;
}

.room-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    margin-bottom: 10px;
}

div.stButton > button {
    background-color: #087e8b;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 9px 20px;
    font-weight: bold;
}

div.stButton > button:hover {
    background-color: #065f68;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HOSPITAL ROOM INFORMATION
# ==========================================

rooms = {
    "Main Entrance": {
        "department": "Access & Information",
        "purpose": "Main public entrance of the hospital.",
        "floor": "Ground Floor",
        "code": "G-01",
        "icon": "🚪",
        "position": (0, 0)
    },

    "Reception": {
        "department": "Patient Services",
        "purpose": "Patient registration and information desk.",
        "floor": "Ground Floor",
        "code": "G-02",
        "icon": "🛎️",
        "position": (2, 0)
    },

    "Emergency": {
        "department": "Emergency Care",
        "purpose": "Emergency medical assistance department.",
        "floor": "Ground Floor",
        "code": "G-03",
        "icon": "🚑",
        "position": (2, 4)
    },

    "Triage": {
        "department": "Emergency Care",
        "purpose": "Initial patient assessment area.",
        "floor": "Ground Floor",
        "code": "G-04",
        "icon": "🩺",
        "position": (4, 4)
    },

    "Laboratory": {
        "department": "Diagnostics",
        "purpose": "Medical tests and laboratory investigations.",
        "floor": "Ground Floor",
        "code": "G-05",
        "icon": "🧪",
        "position": (6, 0)
    },

    "Radiology": {
        "department": "Diagnostics",
        "purpose": "X-Ray and medical imaging department.",
        "floor": "Ground Floor",
        "code": "G-06",
        "icon": "🩻",
        "position": (6, 3)
    },

    "Pharmacy": {
        "department": "Medicines",
        "purpose": "Medicine and prescription services.",
        "floor": "Ground Floor",
        "code": "G-07",
        "icon": "💊",
        "position": (4, 0)
    },

    "Cardiology Ward": {
        "department": "Specialist Care",
        "purpose": "Heart-related specialist care department.",
        "floor": "Ground Floor",
        "code": "G-08",
        "icon": "❤️",
        "position": (8, 3)
    },

    "Surgery": {
        "department": "Surgical Services",
        "purpose": "Surgical department and operation services.",
        "floor": "Ground Floor",
        "code": "G-09",
        "icon": "🏥",
        "position": (8, 0)
    }
}


# ==========================================
# CORRIDOR INFORMATION
# ==========================================

corridors = [
    ("Main Entrance", "Reception", "Open"),
    ("Reception", "Emergency", "Open"),
    ("Reception", "Pharmacy", "Open"),
    ("Emergency", "Triage", "Open"),
    ("Triage", "Radiology", "Open"),
    ("Pharmacy", "Laboratory", "Open"),
    ("Laboratory", "Radiology", "Closed"),
    ("Laboratory", "Surgery", "Open"),
    ("Radiology", "Cardiology Ward", "Open"),
    ("Surgery", "Cardiology Ward", "Open")
]


# ==========================================
# DISTANCE CALCULATION
# ==========================================

def calculate_distance(a, b):

    x1, y1 = rooms[a]["position"]
    x2, y2 = rooms[b]["position"]

    return math.sqrt(
        (x2 - x1) ** 2 + (y2 - y1) ** 2
    )


# ==========================================
# BUILD HOSPITAL GRAPH
# ==========================================

def build_graph():

    graph = nx.Graph()

    for room in rooms:
        graph.add_node(room)

    for start, end, status in corridors:

        # Closed corridors are automatically excluded
        if status == "Open":

            distance = calculate_distance(start, end)

            graph.add_edge(
                start,
                end,
                weight=distance
            )

    return graph


# ==========================================
# A* SEARCH ALGORITHM
# ==========================================

def astar_search(graph, start, goal):

    start_time = time.perf_counter()

    queue = []

    heapq.heappush(
        queue,
        (0, start)
    )

    g_score = {start: 0}
    parent = {}

    visited = set()
    expanded = 0

    while queue:

        current_priority, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            path = reconstruct_path(parent, goal)

            elapsed = time.perf_counter() - start_time

            return path, g_score[goal], expanded, elapsed

        for neighbor in graph.neighbors(current):

            weight = graph[current][neighbor]["weight"]

            new_cost = g_score[current] + weight

            if new_cost < g_score.get(neighbor, float("inf")):

                g_score[neighbor] = new_cost
                parent[neighbor] = current

                heuristic = calculate_distance(neighbor, goal)

                priority = new_cost + heuristic

                heapq.heappush(
                    queue,
                    (priority, neighbor)
                )

    elapsed = time.perf_counter() - start_time

    return None, float("inf"), expanded, elapsed


# ==========================================
# DIJKSTRA ALGORITHM
# ==========================================

def dijkstra_search(graph, start, goal):

    start_time = time.perf_counter()

    queue = [(0, start)]

    distances = {node: float("inf") for node in graph.nodes}

    distances[start] = 0

    parent = {}
    visited = set()
    expanded = 0

    while queue:

        distance, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            path = reconstruct_path(parent, goal)

            elapsed = time.perf_counter() - start_time

            return path, distance, expanded, elapsed

        for neighbor in graph.neighbors(current):

            weight = graph[current][neighbor]["weight"]

            new_distance = distance + weight

            if new_distance < distances[neighbor]:

                distances[neighbor] = new_distance
                parent[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_distance, neighbor)
                )

    elapsed = time.perf_counter() - start_time

    return None, float("inf"), expanded, elapsed


# ==========================================
# PATH RECONSTRUCTION
# ==========================================

def reconstruct_path(parent, goal):

    path = [goal]

    while goal in parent:

        goal = parent[goal]
        path.append(goal)

    path.reverse()

    return path


# ==========================================
# ROUTE MAP
# ==========================================

def draw_hospital_map(graph, selected_path=None):

    fig, ax = plt.subplots(figsize=(11, 6))

    positions = {
        room: rooms[room]["position"]
        for room in rooms
    }

    # Draw open corridors
    nx.draw_networkx_edges(
        graph,
        positions,
        edge_color="#94a3b8",
        width=2,
        ax=ax
    )

    # Draw closed corridors
    for start, end, status in corridors:

        if status == "Closed":

            nx.draw_networkx_edges(
                nx.Graph([(start, end)]),
                positions,
                edgelist=[(start, end)],
                edge_color="red",
                style="dashed",
                width=3,
                ax=ax
            )

    # Highlight selected route
    if selected_path and len(selected_path) > 1:

        path_edges = list(
            zip(selected_path, selected_path[1:])
        )

        nx.draw_networkx_edges(
            graph,
            positions,
            edgelist=path_edges,
            edge_color="#16a34a",
            width=5,
            ax=ax
        )

    # Draw room nodes
    nx.draw_networkx_nodes(
        graph,
        positions,
        node_color="#dbeafe",
        edgecolors="#087e8b",
        node_size=1800,
        linewidths=2,
        ax=ax
    )

    nx.draw_networkx_labels(
        graph,
        positions,
        font_size=8,
        font_weight="bold",
        ax=ax
    )

    ax.set_title(
        "Smart Hospital - Ground Floor Map",
        fontsize=15,
        fontweight="bold"
    )

    ax.axis("off")

    return fig


# ==========================================
# ROUTE DIRECTIONS
# ==========================================

def get_directions(path):

    directions = []

    for i, room in enumerate(path):

        if i == 0:

            directions.append(
                f"Start your journey from {room}."
            )

        elif i == len(path) - 1:

            directions.append(
                f"You have reached {room}."
            )

        else:

            directions.append(
                f"Move from {path[i-1]} towards {room}."
            )

    return directions


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🏥 MediNav</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Smart Hospital Emergency Navigation System</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🏥 MediNav")

st.sidebar.caption("Hospital Navigation Platform")

page = st.sidebar.radio(
    "Navigation Menu",
    [
        "Overview",
        "Hospital Map",
        "Find a Route",
        "Room Directory",
        "Corridor Status",
        "Algorithm Lab",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.success("Navigation System Online")

st.sidebar.caption(
    "Demo corridor information is preconfigured."
)


# ==========================================
# GRAPH
# ==========================================

graph = build_graph()

total_rooms = len(rooms)
total_corridors = len(corridors)

closed_corridors = sum(
    1 for c in corridors if c[2] == "Closed"
)

open_corridors = total_corridors - closed_corridors


# ==========================================
# OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.subheader("Dashboard Overview")

    st.write(
        "Welcome to MediNav. Find hospital departments "
        "and calculate routes while avoiding closed corridors."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{total_rooms}</div>
                <div class="metric-label">Hospital Locations</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{total_corridors}</div>
                <div class="metric-label">Total Corridors</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{open_corridors}</div>
                <div class="metric-label">Open Corridors</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{closed_corridors}</div>
                <div class="metric-label">Closed Corridors</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    st.subheader("Hospital Floor Map")

    st.pyplot(draw_hospital_map(graph))

    st.subheader("Available Departments")

    cols = st.columns(3)

    for index, (name, details) in enumerate(rooms.items()):

        with cols[index % 3]:

            st.markdown(
                f"""
                <div class="room-card">
                    <h4>{details['icon']} {name}</h4>
                    <p>{details['department']}</p>
                    <small>{details['code']} | {details['floor']}</small>
                </div>
                """,
                unsafe_allow_html=True
            )


# ==========================================
# HOSPITAL MAP PAGE
# ==========================================

elif page == "Hospital Map":

    st.subheader("🗺️ Hospital Floor Map")

    st.write(
        "This map displays hospital rooms and connected corridors."
    )

    st.pyplot(draw_hospital_map(graph))

    st.markdown("""
    **Map Legend**

    - 🔵 Blue nodes: Hospital rooms
    - Grey lines: Open corridors
    - 🔴 Red dashed lines: Closed corridors
    - 🟢 Green lines: Selected route
    """)

    st.warning(
        "This is an illustrative sample floor plan, "
        "not a verified real hospital layout."
    )


# ==========================================
# FIND A ROUTE PAGE
# ==========================================

elif page == "Find a Route":

    st.subheader("📍 Find Your Hospital Route")

    st.write(
        "Select your starting location and destination. "
        "The system automatically avoids closed corridors."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Starting Location",
            list(rooms.keys()),
            index=0
        )

    with col2:

        destination = st.selectbox(
            "Destination",
            list(rooms.keys()),
            index=2
        )

    algorithm = st.selectbox(
        "Select Search Algorithm",
        ["A* Search", "Dijkstra"]
    )

    if st.button("Find Best Route", use_container_width=True):

        if start == destination:

            st.info("You are already at your destination.")

        else:

            if algorithm == "A* Search":

                path, distance, expanded, elapsed = astar_search(
                    graph, start, destination
                )

            else:

                path, distance, expanded, elapsed = dijkstra_search(
                    graph, start, destination
                )

            if path:

                st.success("A safe available route was found!")

                col1, col2, col3 = st.columns(3)

                col1.metric("Route Distance", f"{distance:.2f} units")
                col2.metric("Expanded Nodes", expanded)
                col3.metric("Execution Time", f"{elapsed:.6f} sec")

                st.subheader("Your Route")

                st.markdown(
                    " ➜ ".join(path)
                )

                st.subheader("Step-by-Step Directions")

                for i, direction in enumerate(get_directions(path), 1):

                    st.write(f"**Step {i}:** {direction}")

                st.subheader("Highlighted Route Map")

                st.pyplot(
                    draw_hospital_map(graph, path)
                )

            else:

                st.error(
                    "No available route exists between these locations."
                )


# ==========================================
# ROOM DIRECTORY PAGE
# ==========================================

elif page == "Room Directory":

    st.subheader("🏢 Hospital Room Directory")

    search = st.text_input(
        "Search Department or Room"
    )

    departments = sorted(set(
        details["department"]
        for details in rooms.values()
    ))

    selected_department = st.selectbox(
        "Filter by Department",
        ["All Departments"] + departments
    )

    for name, details in rooms.items():

        matches_search = (
            search.lower() in name.lower()
            or search.lower() in details["department"].lower()
        )

        matches_department = (
            selected_department == "All Departments"
            or details["department"] == selected_department
        )

        if matches_search and matches_department:

            with st.expander(
                f"{details['icon']} {name} — {details['code']}"
            ):

                st.write(
                    f"**Department:** {details['department']}"
                )

                st.write(
                    f"**Purpose:** {details['purpose']}"
                )

                st.write(
                    f"**Floor:** {details['floor']}"
                )

                st.write(
                    f"**Room Code:** {details['code']}"
                )


# ==========================================
# CORRIDOR STATUS PAGE
# ==========================================

elif page == "Corridor Status":

    st.subheader("🚦 Corridor Status Board")

    st.write(
        "The route planner uses these preconfigured corridor "
        "statuses to avoid unavailable connections."
    )

    for start, end, status in corridors:

        col1, col2, col3 = st.columns([3, 2, 1])

        with col1:
            st.write(f"**{start} ↔ {end}**")

        with col2:

            if status == "Open":
                st.success("Open")

            else:
                st.error("Closed")

        with col3:

            st.write("Corridor")

    st.info(
        "Demo configuration: Laboratory ↔ Radiology is closed. "
        "The graph automatically excludes this connection."
    )

    st.caption(
        "For real-time updates, connect an authorized hospital "
        "database or corridor-management system."
    )


# ==========================================
# ALGORITHM LAB PAGE
# ==========================================

elif page == "Algorithm Lab":

    st.subheader("🧠 Algorithm Performance Comparison")

    st.write(
        "Compare A* Search and Dijkstra using the same "
        "starting point and destination."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Start Location",
            list(rooms.keys()),
            key="lab_start"
        )

    with col2:

        destination = st.selectbox(
            "Goal Location",
            list(rooms.keys()),
            index=2,
            key="lab_goal"
        )

    if st.button("Compare Algorithms"):

        if start == destination:

            st.info("Choose two different locations.")

        else:

            a_path, a_distance, a_nodes, a_time = astar_search(
                graph, start, destination
            )

            d_path, d_distance, d_nodes, d_time = dijkstra_search(
                graph, start, destination
            )

            if a_path and d_path:

                st.success("Comparison completed.")

                comparison = {
                    "Metric": [
                        "Distance",
                        "Expanded Nodes",
                        "Execution Time"
                    ],
                    "A* Search": [
                        round(a_distance, 3),
                        a_nodes,
                        round(a_time, 7)
                    ],
                    "Dijkstra": [
                        round(d_distance, 3),
                        d_nodes,
                        round(d_time, 7)
                    ]
                }

                st.table(comparison)

                st.subheader("A* Route")
                st.write(" ➜ ".join(a_path))

                st.subheader("Dijkstra Route")
                st.write(" ➜ ".join(d_path))

                if math.isclose(
                    a_distance,
                    d_distance,
                    rel_tol=1e-9
                ):

                    st.success(
                        "Both algorithms found routes with equal total distance."
                    )

                st.caption(
                    "Execution time can vary between runs and is "
                    "especially sensitive to small test graphs."
                )

            else:

                st.error("A route could not be found.")


# ==========================================
# ABOUT PROJECT PAGE
# ==========================================

elif page == "About Project":

    st.subheader("📘 About MediNav")

    st.write("""
    MediNav is a Smart Hospital Emergency Navigation System
    developed as an Artificial Intelligence project.

    Its purpose is to help users identify hospital departments
    and find routes through available corridors.
    """)

    st.subheader("Algorithms Used")

    st.markdown("""
    **1. A* Search**

    A* uses the actual path cost and a heuristic estimate
    to guide its search towards the destination.

    **2. Dijkstra Algorithm**

    Dijkstra calculates shortest paths using accumulated
    distance from the starting location.
    """)

    st.subheader("Main Features")

    st.markdown("""
    - Hospital graph representation
    - Room and department directory
    - Automatic avoidance of configured closed corridors
    - Shortest path calculation
    - Route visualization
    - Algorithm performance comparison
    """)

    st.warning("""
    **Project limitation:** This is an academic prototype.
    The floor plan and corridor statuses are sample data.
    It is not connected to a real hospital management system.
    It must not replace hospital staff instructions,
    emergency procedures, or official signage.
    """)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
    <p style="color:#64748b;">
    MediNav | Smart Hospital Emergency Navigation System
    <br>
    AI232 - Introduction to Artificial Intelligence
    <br>
    Academic Project Prototype
    </p>
    </center>
    """,
    unsafe_allow_html=True
)

