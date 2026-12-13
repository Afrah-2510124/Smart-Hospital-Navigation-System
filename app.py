

import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import heapq
import math
import time

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="MediNav AI | Smart Hospital",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 2. PURPLE + LAVENDER WEBSITE THEME
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F3FF;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #30245C, #49358A);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #30245C, #7C3AED);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 22px;
}

.hero h1 {
    color: white;
    font-size: 38px;
    margin-bottom: 5px;
}

.hero p {
    color: #E9D5FF;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #E9D5FF;
    box-shadow: 0 3px 12px rgba(48,36,92,0.06);
}

.metric-number {
    color: #7C3AED;
    font-size: 30px;
    font-weight: 800;
}

.metric-label {
    color: #64748B;
    font-size: 14px;
}

.room-card {
    background: white;
    padding: 17px;
    border-radius: 14px;
    border: 1px solid #E9D5FF;
    margin-bottom: 10px;
}

.section-title {
    color: #30245C;
    font-size: 23px;
    font-weight: 750;
}

div.stButton > button {
    background: #7C3AED;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 43px;
}

div.stButton > button:hover {
    background: #5B21B6;
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #E9D5FF;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. HOSPITAL ROOM DATABASE
# ==================================================

ROOMS = {
    "Main Entrance": {
        "code": "G-01",
        "department": "Entrance",
        "purpose": "Main entrance for patients and visitors.",
        "floor": "Ground Floor",
        "icon": "🚪",
        "position": (0, 2)
    },

    "Reception": {
        "code": "G-02",
        "department": "Patient Services",
        "purpose": "Patient registration and information desk.",
        "floor": "Ground Floor",
        "icon": "🛎️",
        "position": (2, 2)
    },

    "Emergency": {
        "code": "G-03",
        "department": "Emergency Care",
        "purpose": "Emergency medical assistance department.",
        "floor": "Ground Floor",
        "icon": "🚑",
        "position": (4, 4)
    },

    "Triage": {
        "code": "G-04",
        "department": "Patient Assessment",
        "purpose": "Initial patient assessment area.",
        "floor": "Ground Floor",
        "icon": "🩺",
        "position": (6, 4)
    },

    "Laboratory": {
        "code": "G-05",
        "department": "Diagnostics",
        "purpose": "Blood tests and laboratory investigations.",
        "floor": "Ground Floor",
        "icon": "🧪",
        "position": (4, 0)
    },

    "Radiology": {
        "code": "G-06",
        "department": "Medical Imaging",
        "purpose": "X-Ray and medical imaging department.",
        "floor": "Ground Floor",
        "icon": "🩻",
        "position": (6, 0)
    },

    "Pharmacy": {
        "code": "G-07",
        "department": "Medicines",
        "purpose": "Medicines and prescription services.",
        "floor": "Ground Floor",
        "icon": "💊",
        "position": (2, 0)
    },

    "Cardiology Ward": {
        "code": "G-08",
        "department": "Specialist Care",
        "purpose": "Heart care and specialist services.",
        "floor": "Ground Floor",
        "icon": "❤️",
        "position": (8, 2)
    },

    "Surgery": {
        "code": "G-09",
        "department": "Surgical Services",
        "purpose": "Surgical and operation services.",
        "floor": "Ground Floor",
        "icon": "🏥",
        "position": (8, 0)
    },

    "ICU": {
        "code": "G-10",
        "department": "Critical Care",
        "purpose": "Intensive care unit.",
        "floor": "Ground Floor",
        "icon": "🛏️",
        "position": (10, 2)
    }
}


# ==================================================
# 4. CORRIDOR DATABASE
# ==================================================

CORRIDORS = [
    {
        "id": "C-01",
        "from": "Main Entrance",
        "to": "Reception",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-02",
        "from": "Reception",
        "to": "Emergency",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-03",
        "from": "Reception",
        "to": "Pharmacy",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-04",
        "from": "Emergency",
        "to": "Triage",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-05",
        "from": "Pharmacy",
        "to": "Laboratory",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-06",
        "from": "Laboratory",
        "to": "Radiology",
        "default": "CLOSED",
        "reason": "Maintenance work"
    },

    {
        "id": "C-07",
        "from": "Triage",
        "to": "Radiology",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-08",
        "from": "Radiology",
        "to": "Cardiology Ward",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-09",
        "from": "Laboratory",
        "to": "Surgery",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-10",
        "from": "Surgery",
        "to": "Cardiology Ward",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-11",
        "from": "Cardiology Ward",
        "to": "ICU",
        "default": "OPEN",
        "reason": ""
    },

    {
        "id": "C-12",
        "from": "Surgery",
        "to": "ICU",
        "default": "OPEN",
        "reason": ""
    }
]


# ==================================================
# 5. SESSION STATE
# ==================================================

if "corridor_status" not in st.session_state:

    st.session_state.corridor_status = {
        c["id"]: c["default"]
        for c in CORRIDORS
    }

if "corridor_reason" not in st.session_state:

    st.session_state.corridor_reason = {
        c["id"]: c["reason"]
        for c in CORRIDORS
    }

if "last_route" not in st.session_state:
    st.session_state.last_route = None


# ==================================================
# 6. DISTANCE CALCULATION
# ==================================================

def calculate_distance(room1, room2):

    x1, y1 = ROOMS[room1]["position"]
    x2, y2 = ROOMS[room2]["position"]

    return math.sqrt(
        (x2 - x1) ** 2 + (y2 - y1) ** 2
    )


# ==================================================
# 7. BUILD GRAPH
# ==================================================

def build_hospital_graph():

    graph = nx.Graph()

    # Add all hospital rooms as nodes
    for room in ROOMS:
        graph.add_node(room)

    # Add only OPEN corridors
    for corridor in CORRIDORS:

        status = st.session_state.corridor_status[
            corridor["id"]
        ]

        if status == "OPEN":

            a = corridor["from"]
            b = corridor["to"]

            graph.add_edge(
                a,
                b,
                weight=calculate_distance(a, b),
                corridor_id=corridor["id"]
            )

    return graph


# ==================================================
# 8. A* SEARCH ALGORITHM
# ==================================================

def a_star_search(graph, start, goal):

    start_time = time.perf_counter()

    queue = [(0, 0, start)]

    g_score = {start: 0}
    parent = {}

    visited = set()
    expanded = 0

    while queue:

        f_score, current_cost, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            elapsed = time.perf_counter() - start_time

            return (
                reconstruct_path(parent, goal),
                current_cost,
                expanded,
                elapsed
            )

        for neighbor in graph.neighbors(current):

            edge_cost = graph[current][neighbor]["weight"]

            new_cost = current_cost + edge_cost

            if new_cost < g_score.get(
                neighbor, float("inf")
            ):

                g_score[neighbor] = new_cost
                parent[neighbor] = current

                heuristic = calculate_distance(
                    neighbor, goal
                )

                priority = new_cost + heuristic

                heapq.heappush(
                    queue,
                    (priority, new_cost, neighbor)
                )

    elapsed = time.perf_counter() - start_time

    return None, float("inf"), expanded, elapsed


# ==================================================
# 9. DIJKSTRA ALGORITHM
# ==================================================

def dijkstra_search(graph, start, goal):

    start_time = time.perf_counter()

    queue = [(0, start)]

    distances = {
        node: float("inf")
        for node in graph.nodes
    }

    distances[start] = 0

    parent = {}
    visited = set()
    expanded = 0

    while queue:

        current_cost, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        expanded += 1

        if current == goal:

            elapsed = time.perf_counter() - start_time

            return (
                reconstruct_path(parent, goal),
                current_cost,
                expanded,
                elapsed
            )

        for neighbor in graph.neighbors(current):

            edge_cost = graph[current][neighbor]["weight"]

            new_cost = current_cost + edge_cost

            if new_cost < distances[neighbor]:

                distances[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_cost, neighbor)
                )

    elapsed = time.perf_counter() - start_time

    return None, float("inf"), expanded, elapsed


# ==================================================
# 10. PATH RECONSTRUCTION
# ==================================================

def reconstruct_path(parent, goal):

    path = [goal]

    while goal in parent:

        goal = parent[goal]
        path.append(goal)

    path.reverse()

    return path


# ==================================================
# 11. HOSPITAL MAP
# ==================================================

def draw_hospital_map(graph, selected_path=None):

    fig, ax = plt.subplots(figsize=(13, 7))

    positions = {
        name: details["position"]
        for name, details in ROOMS.items()
    }

    # Draw all corridors
    for corridor in CORRIDORS:

        a = corridor["from"]
        b = corridor["to"]

        x1, y1 = positions[a]
        x2, y2 = positions[b]

        status = st.session_state.corridor_status[
            corridor["id"]
        ]

        if status == "CLOSED":

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#DC2626",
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
                color="#DC2626",
                fontsize=8,
                fontweight="bold",
                ha="center"
            )

        else:

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#A78BFA",
                linewidth=2.5,
                zorder=1
            )

    # Highlight selected route
    if selected_path:

        for i in range(len(selected_path) - 1):

            a = selected_path[i]
            b = selected_path[i + 1]

            x1, y1 = positions[a]
            x2, y2 = positions[b]

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#16A34A",
                linewidth=5,
                zorder=2
            )

    # Draw room nodes
    for name, details in ROOMS.items():

        x, y = details["position"]

        ax.scatter(
            x,
            y,
            s=1700,
            color="#EDE9FE",
            edgecolors="#7C3AED",
            linewidths=2.5,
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
            color="#30245C",
            zorder=4
        )

    ax.set_title(
        "MEDINAV | HOSPITAL FLOOR PLAN",
        fontsize=16,
        fontweight="bold",
        color="#30245C"
    )

    ax.axis("off")
    ax.set_aspect("equal")

    return fig


# ==================================================
# 12. HEADER
# ==================================================

st.markdown("""
<div class="hero">
    <h1>🏥 MediNav AI</h1>
    <h3 style="color:white;">Smart Hospital Navigation System</h3>
    <p>
        Intelligent room mapping, corridor monitoring
        and AI-powered route planning.
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# 13. SIDEBAR
# ==================================================

st.sidebar.markdown("## 🏥 MEDINAV AI")
st.sidebar.caption("Hospital Navigation Platform")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Hospital Floor Map",
        "Find a Route",
        "Room Directory",
        "Corridor Monitoring",
        "AI Algorithm Lab",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.success("Navigation Engine Ready")

st.sidebar.caption(
    "Purple Theme | A* Search | Dijkstra"
)


# ==================================================
# 14. CURRENT GRAPH AND STATISTICS
# ==================================================

graph = build_hospital_graph()

total_rooms = len(ROOMS)
total_corridors = len(CORRIDORS)

open_corridors = sum(
    1 for c in CORRIDORS
    if st.session_state.corridor_status[c["id"]] == "OPEN"
)

closed_corridors = total_corridors - open_corridors


# ==================================================
# 15. DASHBOARD
# ==================================================

if page == "Dashboard":

    st.markdown(
        '<div class="section-title">Dashboard Overview</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Welcome to MediNav. Monitor hospital rooms, "
        "corridors and available navigation routes."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number">{total_rooms}</div>
            <div class="metric-label">Hospital Rooms</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number">{total_corridors}</div>
            <div class="metric-label">Total Corridors</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number">{open_corridors}</div>
            <div class="metric-label">Open Corridors</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number">{closed_corridors}</div>
            <div class="metric-label">Closed Corridors</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    st.markdown("### 🗺️ Hospital Floor Map")

    st.pyplot(draw_hospital_map(graph), use_container_width=True)

    st.markdown("### 🚨 Corridor Alerts")

    for corridor in CORRIDORS:

        status = st.session_state.corridor_status[
            corridor["id"]
        ]

        if status == "CLOSED":

            st.error(
                f"{corridor['id']} | "
                f"{corridor['from']} → {corridor['to']} | "
                f"REJECTED | "
                f"{st.session_state.corridor_reason[corridor['id']]}"
            )

        else:

            st.success(
                f"{corridor['id']} | "
                f"{corridor['from']} → {corridor['to']} | OPEN"
            )


# ==================================================
# 16. HOSPITAL FLOOR MAP
# ==================================================

elif page == "Hospital Floor Map":

    st.subheader("🗺️ Hospital Ground Floor")

    st.write(
        "Blue-purple nodes represent rooms. "
        "Lines represent corridors connecting those rooms."
    )

    st.pyplot(draw_hospital_map(graph), use_container_width=True)

    st.markdown("""
    **Map Legend**

    - 🟣 Purple nodes: Hospital rooms
    - Light purple lines: Open corridors
    - 🔴 Red dashed lines: Closed corridors
    - 🟢 Green lines: Selected route
    """)

    st.info(
        "The map is an illustrative sample floor plan."
    )


# ==================================================
# 17. FIND A ROUTE
# ==================================================

elif page == "Find a Route":

    st.subheader("📍 AI Route Planner")

    st.write(
        "Select a starting room and destination. "
        "The system will automatically avoid closed corridors."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Starting Room",
            list(ROOMS.keys())
        )

    with col2:

        goal = st.selectbox(
            "Destination Room",
            list(ROOMS.keys()),
            index=2
        )

    algorithm = st.selectbox(
        "Choose AI Search Algorithm",
        ["A* Search", "Dijkstra"]
    )

    if st.button("🔍 FIND AVAILABLE ROUTE", use_container_width=True):

        if start == goal:

            st.warning(
                "Starting room and destination are the same."
            )

        else:

            if algorithm == "A* Search":

                path, cost, expanded, elapsed = a_star_search(
                    graph, start, goal
                )

            else:

                path, cost, expanded, elapsed = dijkstra_search(
                    graph, start, goal
                )

            if path:

                st.session_state.last_route = path

                st.success("Alternative available route found!")

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Total Distance",
                    f"{cost:.2f} units"
                )

                c2.metric(
                    "Expanded Rooms",
                    expanded
                )

                c3.metric(
                    "Execution Time",
                    f"{elapsed:.6f} sec"
                )

                st.markdown("### 🟢 Selected Route")

                st.markdown(
                    " ** ➜ ** ".join(path)
                )

                st.markdown("### 🚦 Closed Corridor Validation")

                closed_list = [
                    c for c in CORRIDORS
                    if st.session_state.corridor_status[c["id"]] == "CLOSED"
                ]

                if closed_list:

                    for corridor in closed_list:

                        st.error(
                            f"REJECTED: {corridor['from']} → "
                            f"{corridor['to']} | "
                            f"{corridor['id']} | "
                            f"{st.session_state.corridor_reason[corridor['id']]}"
                        )

                    st.info(
                        "Closed corridors were excluded from the "
                        "navigation graph before route calculation."
                    )

                else:

                    st.success("All configured corridors are open.")

                st.markdown("### 🧭 Route Instructions")

                for i, room in enumerate(path):

                    if i == 0:

                        st.write(
                            f"🟢 Step {i+1}: Start at **{room}**"
                        )

                    elif i == len(path) - 1:

                        st.write(
                            f"🏁 Step {i+1}: Destination reached — **{room}**"
                        )

                    else:

                        st.write(
                            f"➡️ Step {i+1}: Continue to **{room}**"
                        )

                st.markdown("### 🗺️ Route Visualization")

                st.pyplot(
                    draw_hospital_map(graph, path),
                    use_container_width=True
                )

            else:

                st.session_state.last_route = None

                st.error(
                    "NO AVAILABLE ROUTE! "
                    "The destination cannot be reached through "
                    "the currently open corridors."
                )


# ==================================================
# 18. ROOM DIRECTORY
# ==================================================

elif page == "Room Directory":

    st.subheader("🏢 Hospital Room Directory")

    search = st.text_input(
        "Search room or department"
    )

    department_list = sorted(set(
        room["department"]
        for room in ROOMS.values()
    ))

    selected_department = st.selectbox(
        "Filter Department",
        ["All Departments"] + department_list
    )

    for name, details in ROOMS.items():

        search_match = (
            search.lower() in name.lower()
            or search.lower() in details["department"].lower()
        )

        department_match = (
            selected_department == "All Departments"
            or details["department"] == selected_department
        )

        if search_match and department_match:

            with st.expander(
                f"{details['icon']} {name} | {details['code']}"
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


# ==================================================
# 19. CORRIDOR MONITORING
# ==================================================

elif page == "Corridor Monitoring":

    st.subheader("🚦 Corridor Monitoring Center")

    st.write(
        "View corridor availability and simulate maintenance "
        "status changes using the demonstration controls."
    )

    for corridor in CORRIDORS:

        corridor_id = corridor["id"]

        status = st.session_state.corridor_status[corridor_id]

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(
                    f"**{corridor_id} | "
                    f"{corridor['from']} ↔ {corridor['to']}**"
                )

                if status == "CLOSED":

                    st.error(
                        "This corridor is excluded from route planning."
                    )

                    st.caption(
                        "Reason: "
                        + st.session_state.corridor_reason[corridor_id]
                    )

                else:

                    st.success("Corridor available for navigation.")

            with col2:

                if status == "OPEN":
                    st.success("OPEN")
                else:
                    st.error("CLOSED")

    st.divider()

    st.markdown("### ⚙️ Demonstration Status Controls")

    st.caption(
        "These controls simulate authorized maintenance updates. "
        "They are not connected to a real hospital."
    )

    selected_corridor = st.selectbox(
        "Select Corridor",
        [
            c["id"] + " | " + c["from"] + " → " + c["to"]
            for c in CORRIDORS
        ]
    )

    selected_id = selected_corridor.split(" | ")[0]

    new_status = st.selectbox(
        "New Status",
        ["OPEN", "CLOSED"]
    )

    reason = st.text_input(
        "Reason for closure (if applicable)",
        value="Maintenance work"
    )

    if st.button("UPDATE CORRIDOR STATUS"):

        st.session_state.corridor_status[selected_id] = new_status

        if new_status == "CLOSED":
            st.session_state.corridor_reason[selected_id] = reason
        else:
            st.session_state.corridor_reason[selected_id] = ""

        st.session_state.last_route = None

        st.success(
            f"{selected_id} updated to {new_status}. "
            "Route planner will use the updated graph."
        )

        st.rerun()

    if st.button("RESET DEMO CORRIDOR STATUSES"):

        st.session_state.corridor_status = {
            c["id"]: c["default"]
            for c in CORRIDORS
        }

        st.session_state.corridor_reason = {
            c["id"]: c["reason"]
            for c in CORRIDORS
        }

        st.session_state.last_route = None

        st.rerun()


# ==================================================
# 20. ALGORITHM LAB
# ==================================================

elif page == "AI Algorithm Lab":

    st.subheader("🧠 A* vs Dijkstra Algorithm Lab")

    st.write(
        "Compare both algorithms using the same hospital graph."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Starting Room",
            list(ROOMS.keys()),
            key="lab_start"
        )

    with col2:

        goal = st.selectbox(
            "Destination",
            list(ROOMS.keys()),
            index=2,
            key="lab_goal"
        )

    if st.button("COMPARE ALGORITHMS", use_container_width=True):

        if start == goal:

            st.warning("Select two different rooms.")

        else:

            a = a_star_search(graph, start, goal)

            d = dijkstra_search(graph, start, goal)

            if a[0] and d[0]:

                st.success("Algorithm comparison completed.")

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

                st.markdown("### A* Selected Route")

                st.write(" ➜ ".join(a[0]))

                st.markdown("### Dijkstra Selected Route")

                st.write(" ➜ ".join(d[0]))

                st.caption(
                    "Execution times vary between runs. "
                    "Small sample graphs are not sufficient for "
                    "a general speed-performance conclusion."
                )

            else:

                st.error(
                    "No available route exists for this comparison."
                )


# ==================================================
# 21. ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.subheader("📘 About MediNav AI")

    st.write("""
    MediNav is a Smart Hospital Navigation System developed
    as an Artificial Intelligence academic project.

    The hospital is represented using a graph structure.
    """)

    st.markdown("### How the System Works")

    st.markdown("""
    1. Hospital rooms are represented as graph nodes.
    2. Corridors are represented as graph edges.
    3. Each corridor has an OPEN or CLOSED status.
    4. Closed corridors are excluded from the graph.
    5. A* or Dijkstra searches for an available shortest route.
    6. The system displays the route and its visualization.
    """)

    st.markdown("### Algorithms")

    with st.expander("A* Search"):

        st.write("""
        A* uses the actual path cost and a heuristic estimate
        to guide the search towards the destination.

        Formula:

        f(n) = g(n) + h(n)
        """)

    with st.expander("Dijkstra Algorithm"):

        st.write("""
        Dijkstra calculates the shortest path using accumulated
        distances from the starting node. It does not use
        a heuristic estimate.
        """)

    st.warning("""
    This is an academic prototype. Room locations and corridor
    statuses are sample data, not verified hospital information.
    Real-world use requires an approved floor plan and authorized
    status data. Always follow hospital staff and official
    emergency instructions.
    """)


# ==================================================
# 22. FOOTER
# ==================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px; color:#64748B;">
    <h4 style="color:#30245C;">🏥 MEDINAV AI</h4>
    Smart Hospital Navigation System
    <br>
    AI232 | Introduction to Artificial Intelligence
    <br>
    Academic Project Prototype
</div>
""", unsafe_allow_html=True)



