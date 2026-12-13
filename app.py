
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import heapq
import math
import time

# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="MediNav Hospital Navigation",
    page_icon="🏥",
    layout="wide"
)

# =========================================
# WEBSITE DESIGN
# =========================================

st.markdown("""
<style>
.stApp {
    background: #f3f7fb;
}

h1, h2, h3 {
    color: #12304a;
}

.hero {
    background: linear-gradient(110deg,#12304a,#087e8b);
    padding: 28px;
    border-radius: 15px;
    color: white;
    margin-bottom: 20px;
}

.hero h1 {
    color: white;
    font-size: 36px;
}

.hero p {
    color: #e0f2fe;
}

.room {
    background: white;
    border: 1px solid #dbe5ee;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 10px;
}

.status {
    padding: 12px;
    border-radius: 10px;
    background: white;
    border: 1px solid #dbe5ee;
}

div.stButton > button {
    background: #087e8b;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# HOSPITAL ROOMS
# =========================================

rooms = {
    "Main Entrance": {
        "type": "Entrance",
        "purpose": "Main entrance for patients and visitors",
        "floor": "Ground Floor",
        "code": "G-01",
        "icon": "🚪",
        "position": (0, 2)
    },

    "Reception": {
        "type": "Patient Services",
        "purpose": "Patient registration and information",
        "floor": "Ground Floor",
        "code": "G-02",
        "icon": "🛎️",
        "position": (2, 2)
    },

    "Emergency": {
        "type": "Emergency Department",
        "purpose": "Emergency medical assistance",
        "floor": "Ground Floor",
        "code": "G-03",
        "icon": "🚑",
        "position": (4, 4)
    },

    "Triage": {
        "type": "Assessment Room",
        "purpose": "Initial patient assessment",
        "floor": "Ground Floor",
        "code": "G-04",
        "icon": "🩺",
        "position": (6, 4)
    },

    "Laboratory": {
        "type": "Diagnostic Department",
        "purpose": "Blood tests and laboratory investigations",
        "floor": "Ground Floor",
        "code": "G-05",
        "icon": "🧪",
        "position": (4, 0)
    },

    "Radiology": {
        "type": "Imaging Department",
        "purpose": "X-Ray and medical imaging",
        "floor": "Ground Floor",
        "code": "G-06",
        "icon": "🩻",
        "position": (6, 0)
    },

    "Pharmacy": {
        "type": "Medicine Department",
        "purpose": "Medicine and prescription services",
        "floor": "Ground Floor",
        "code": "G-07",
        "icon": "💊",
        "position": (2, 0)
    },

    "Cardiology Ward": {
        "type": "Specialist Ward",
        "purpose": "Heart care and specialist services",
        "floor": "Ground Floor",
        "code": "G-08",
        "icon": "❤️",
        "position": (8, 2)
    },

    "Surgery": {
        "type": "Surgical Department",
        "purpose": "Surgical and operation services",
        "floor": "Ground Floor",
        "code": "G-09",
        "icon": "🏥",
        "position": (8, 0)
    },

    "ICU": {
        "type": "Critical Care",
        "purpose": "Intensive care unit",
        "floor": "Ground Floor",
        "code": "G-10",
        "icon": "🛏️",
        "position": (10, 2)
    }
}

# =========================================
# CORRIDOR DATABASE
# =========================================

# Each corridor connects two rooms.
# Status can be OPEN or CLOSED.

corridors = [
    {
        "id": "C-01",
        "from": "Main Entrance",
        "to": "Reception",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-02",
        "from": "Reception",
        "to": "Emergency",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-03",
        "from": "Reception",
        "to": "Pharmacy",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-04",
        "from": "Emergency",
        "to": "Triage",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-05",
        "from": "Pharmacy",
        "to": "Laboratory",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-06",
        "from": "Laboratory",
        "to": "Radiology",
        "status": "CLOSED",
        "reason": "Maintenance work"
    },
    {
        "id": "C-07",
        "from": "Triage",
        "to": "Radiology",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-08",
        "from": "Radiology",
        "to": "Cardiology Ward",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-09",
        "from": "Laboratory",
        "to": "Surgery",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-10",
        "from": "Surgery",
        "to": "Cardiology Ward",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-11",
        "from": "Cardiology Ward",
        "to": "ICU",
        "status": "OPEN",
        "reason": ""
    },
    {
        "id": "C-12",
        "from": "Surgery",
        "to": "ICU",
        "status": "OPEN",
        "reason": ""
    }
]

# =========================================
# DISTANCE
# =========================================

def distance(a, b):

    x1, y1 = rooms[a]["position"]
    x2, y2 = rooms[b]["position"]

    return math.sqrt(
        (x2 - x1) ** 2 + (y2 - y1) ** 2
    )


# =========================================
# BUILD HOSPITAL MAP
# =========================================

def build_graph():

    graph = nx.Graph()

    for room in rooms:
        graph.add_node(room)

    for corridor in corridors:

        if corridor["status"] == "OPEN":

            a = corridor["from"]
            b = corridor["to"]

            graph.add_edge(
                a,
                b,
                weight=distance(a, b),
                corridor_id=corridor["id"]
            )

    return graph


# =========================================
# NEIGHBOUR INFORMATION
# =========================================

def get_connections(room):

    connections = []

    for corridor in corridors:

        if corridor["from"] == room:
            connections.append(
                (corridor["to"], corridor)
            )

        elif corridor["to"] == room:
            connections.append(
                (corridor["from"], corridor)
            )

    return connections


# =========================================
# PATH RECONSTRUCTION
# =========================================

def reconstruct_path(parent, goal):

    path = [goal]

    while goal in parent:
        goal = parent[goal]
        path.append(goal)

    path.reverse()

    return path


# =========================================
# A* SEARCH
# =========================================

def astar_search(start, goal):

    begin = time.perf_counter()

    queue = [(0, 0, start)]

    g_score = {start: 0}
    parent = {}

    visited = set()
    rejected = set()
    expanded = 0

    while queue:

        f_score, current_cost, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            elapsed = time.perf_counter() - begin

            return (
                reconstruct_path(parent, goal),
                current_cost,
                expanded,
                elapsed,
                list(rejected)
            )

        for neighbor, corridor in get_connections(current):

            # Reject closed corridors automatically
            if corridor["status"] == "CLOSED":

                rejected.add(corridor["id"])
                continue

            new_cost = current_cost + distance(
                current,
                neighbor
            )

            if new_cost < g_score.get(
                neighbor,
                float("inf")
            ):

                g_score[neighbor] = new_cost
                parent[neighbor] = current

                heuristic = distance(neighbor, goal)

                priority = new_cost + heuristic

                heapq.heappush(
                    queue,
                    (priority, new_cost, neighbor)
                )

    elapsed = time.perf_counter() - begin

    return None, float("inf"), expanded, elapsed, list(rejected)


# =========================================
# DIJKSTRA SEARCH
# =========================================

def dijkstra_search(start, goal):

    begin = time.perf_counter()

    queue = [(0, start)]

    distances = {start: 0}
    parent = {}

    visited = set()
    rejected = set()
    expanded = 0

    while queue:

        current_cost, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            elapsed = time.perf_counter() - begin

            return (
                reconstruct_path(parent, goal),
                current_cost,
                expanded,
                elapsed,
                list(rejected)
            )

        for neighbor, corridor in get_connections(current):

            # Reject closed corridors automatically
            if corridor["status"] == "CLOSED":

                rejected.add(corridor["id"])
                continue

            new_cost = (
                current_cost + distance(current, neighbor)
            )

            if new_cost < distances.get(
                neighbor,
                float("inf")
            ):

                distances[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_cost, neighbor)
                )

    elapsed = time.perf_counter() - begin

    return None, float("inf"), expanded, elapsed, list(rejected)


# =========================================
# HOSPITAL MAP DRAWING
# =========================================

def draw_map(selected_path=None):

    fig, ax = plt.subplots(figsize=(12, 6))

    positions = {
        name: details["position"]
        for name, details in rooms.items()
    }

    # Draw all corridors first
    for corridor in corridors:

        a = corridor["from"]
        b = corridor["to"]

        x1, y1 = positions[a]
        x2, y2 = positions[b]

        if corridor["status"] == "CLOSED":

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="red",
                linewidth=3,
                linestyle="--",
                zorder=1
            )

            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2

            ax.text(
                mid_x,
                mid_y + 0.18,
                "CLOSED",
                color="red",
                fontsize=8,
                fontweight="bold",
                ha="center"
            )

        else:

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#94a3b8",
                linewidth=2,
                zorder=1
            )

    # Highlight selected path
    if selected_path:

        for i in range(len(selected_path) - 1):

            a = selected_path[i]
            b = selected_path[i + 1]

            x1, y1 = positions[a]
            x2, y2 = positions[b]

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#16a34a",
                linewidth=5,
                zorder=2
            )

    # Draw rooms
    for name, details in rooms.items():

        x, y = details["position"]

        ax.scatter(
            x,
            y,
            s=1300,
            color="#dbeafe",
            edgecolors="#087e8b",
            linewidths=2,
            zorder=3
        )

        ax.text(
            x,
            y,
            name,
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            zorder=4
        )

    ax.set_title(
        "MediNav - Hospital Ground Floor",
        fontsize=16,
        fontweight="bold"
    )

    ax.axis("off")
    ax.set_aspect("equal")

    return fig


# =========================================
# HEADER
# =========================================

st.markdown("""
<div class="hero">
    <h1>🏥 MediNav Hospital</h1>
    <p>Intelligent Hospital Room and Corridor Navigation</p>
    <p>Find available routes and automatically avoid closed corridors.</p>
</div>
""", unsafe_allow_html=True)

# =========================================
# SIDEBAR
# =========================================

st.sidebar.title("🏥 MediNav")

page = st.sidebar.radio(
    "Hospital Navigation",
    [
        "Dashboard",
        "Hospital Floor Map",
        "Find a Route",
        "Room Directory",
        "Corridor Management",
        "Algorithm Comparison",
        "About System"
    ]
)

st.sidebar.divider()
st.sidebar.success("System Status: Online")
st.sidebar.caption("Academic demonstration prototype")

# =========================================
# GRAPH AND STATISTICS
# =========================================

graph = build_graph()

total_rooms = len(rooms)
total_corridors = len(corridors)

open_count = sum(
    c["status"] == "OPEN"
    for c in corridors
)

closed_count = sum(
    c["status"] == "CLOSED"
    for c in corridors
)

# =========================================
# DASHBOARD
# =========================================

if page == "Dashboard":

    st.subheader("Hospital Dashboard")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Rooms", total_rooms)
    c2.metric("Total Corridors", total_corridors)
    c3.metric("Open Corridors", open_count)
    c4.metric("Closed Corridors", closed_count)

    st.divider()

    st.subheader("Hospital Floor Overview")

    st.pyplot(draw_map())

    st.subheader("Current Corridor Alerts")

    for corridor in corridors:

        if corridor["status"] == "CLOSED":

            st.error(
                f"{corridor['id']}: "
                f"{corridor['from']} ↔ {corridor['to']} "
                f"REJECTED - {corridor['reason']}"
            )

    st.success(
        "The route planner automatically excludes closed corridors."
    )


# =========================================
# HOSPITAL FLOOR MAP
# =========================================

elif page == "Hospital Floor Map":

    st.subheader("Hospital Ground Floor")

    st.write(
        "Each node represents a hospital room. "
        "Each line represents a corridor connecting two rooms."
    )

    st.pyplot(draw_map())

    st.markdown("""
    **Map Legend**

    - 🔵 Blue: Hospital room
    - Grey: Open corridor
    - 🔴 Red dashed: Closed corridor
    - 🟢 Green: Selected route
    """)


# =========================================
# FIND A ROUTE
# =========================================

elif page == "Find a Route":

    st.subheader("Find Your Hospital Route")

    st.write(
        "Choose your current room and destination. "
        "The system will reject closed corridors automatically."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Starting Room",
            list(rooms.keys())
        )

    with col2:

        goal = st.selectbox(
            "Destination Room",
            list(rooms.keys()),
            index=2
        )

    algorithm = st.selectbox(
        "Search Algorithm",
        ["A* Search", "Dijkstra"]
    )

    if st.button("SEARCH AVAILABLE ROUTE", use_container_width=True):

        if start == goal:

            st.info("Starting room and destination are the same.")

        else:

            if algorithm == "A* Search":

                path, cost, expanded, elapsed, rejected = (
                    astar_search(start, goal)
                )

            else:

                path, cost, expanded, elapsed, rejected = (
                    dijkstra_search(start, goal)
                )

            st.divider()

            st.subheader("Corridor Validation")

            if rejected:

                for corridor_id in sorted(rejected):

                    blocked = next(
                        c for c in corridors
                        if c["id"] == corridor_id
                    )

                    st.error(
                        f"REJECTED: {blocked['from']} → "
                        f"{blocked['to']} | "
                        f"Corridor {corridor_id} | "
                        f"{blocked['reason']}"
                    )

            else:

                st.info(
                    "No closed corridor was encountered "
                    "during this search."
                )

            if path:

                st.success("Alternative available route found!")

                a, b, c = st.columns(3)

                a.metric("Distance", f"{cost:.2f} units")
                b.metric("Expanded Rooms", expanded)
                c.metric("Execution Time", f"{elapsed:.6f} sec")

                st.subheader("Selected Route")

                st.markdown(
                    " ** → ** ".join(path)
                )

                st.subheader("Step-by-Step Directions")

                for i, room in enumerate(path):

                    if i == 0:

                        st.write(
                            f"🟢 Start from **{room}**"
                        )

                    elif i == len(path) - 1:

                        st.write(
                            f"🏁 Destination reached: **{room}**"
                        )

                    else:

                        st.write(
                            f"➡️ Continue to **{room}**"
                        )

                st.subheader("Visual Route")

                st.pyplot(draw_map(path))

            else:

                st.error(
                    "No available route exists. "
                    "The destination cannot be reached "
                    "using currently open corridors."
                )


# =========================================
# ROOM DIRECTORY
# =========================================

elif page == "Room Directory":

    st.subheader("Hospital Room Directory")

    search = st.text_input("Search for a room")

    for name, details in rooms.items():

        if search.lower() in name.lower():

            with st.expander(
                f"{details['icon']} {name} - {details['code']}"
            ):

                st.write(f"**Room Type:** {details['type']}")
                st.write(f"**Purpose:** {details['purpose']}")
                st.write(f"**Floor:** {details['floor']}")
                st.write(f"**Room Code:** {details['code']}")


# =========================================
# CORRIDOR MANAGEMENT
# =========================================

elif page == "Corridor Management":

    st.subheader("Corridor Management System")

    st.write(
        "This page displays the configured condition of "
        "each corridor in the sample hospital."
    )

    for corridor in corridors:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.write(
                    f"**{corridor['id']}** | "
                    f"{corridor['from']} ↔ {corridor['to']}"
                )

                if corridor["reason"]:
                    st.caption(
                        f"Reason: {corridor['reason']}"
                    )

            with col2:

                if corridor["status"] == "OPEN":
                    st.success("OPEN")

                else:
                    st.error("CLOSED - REJECTED")


# =========================================
# ALGORITHM COMPARISON
# =========================================

elif page == "Algorithm Comparison":

    st.subheader("A* vs Dijkstra")

    start = st.selectbox(
        "Starting Room",
        list(rooms.keys()),
        key="compare_start"
    )

    goal = st.selectbox(
        "Destination Room",
        list(rooms.keys()),
        index=2,
        key="compare_goal"
    )

    if st.button("Compare Both Algorithms"):

        if start == goal:

            st.info("Select two different rooms.")

        else:

            a = astar_search(start, goal)
            d = dijkstra_search(start, goal)

            if a[0] and d[0]:

                st.success("Comparison completed.")

                st.table({
                    "Performance": [
                        "Route Distance",
                        "Expanded Rooms",
                        "Execution Time"
                    ],
                    "A* Search": [
                        round(a[1], 3),
                        a[2],
                        round(a[3], 7)
                    ],
                    "Dijkstra": [
                        round(d[1], 3),
                        d[2],
                        round(d[3], 7)
                    ]
                })

                st.write("**A* Route:**")
                st.write(" → ".join(a[0]))

                st.write("**Dijkstra Route:**")
                st.write(" → ".join(d[0]))

            else:

                st.error("A valid route was not found.")


# =========================================
# ABOUT
# =========================================

elif page == "About System":

    st.subheader("About MediNav")

    st.write("""
    MediNav is an academic Smart Hospital Navigation System
    based on graph search algorithms.

    The hospital is represented as a graph:

    - Rooms are graph nodes.
    - Corridors are graph edges.
    - Corridor status determines whether an edge is available.
    - A* and Dijkstra search for available shortest routes.
    """)

    st.subheader("Closed Corridor Handling")

    st.write("""
    When a corridor is marked CLOSED, the search algorithm
    rejects that connection and does not use it in the route.

    If another open path exists, the system returns that
    alternative path. If no path exists, it reports that
    the destination is unreachable.
    """)

    st.warning(
        "This is a sample academic model. Room positions and "
        "corridor statuses are not verified real hospital data. "
        "The system is not connected to live hospital operations "
        "and must not replace official emergency instructions."
    )


# =========================================
# FOOTER
# =========================================

st.divider()

st.caption(
    "MediNav | AI232 Introduction to Artificial Intelligence | "
    "Smart Hospital Navigation Project"
)


