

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
    page_title="MediNav | Smart Hospital Navigation",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# PROFESSIONAL CSS THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FA;
    color: #263746;
}

[data-testid="stSidebar"] {
    background-color: #EAF0F6;
    border-right: 1px solid #DCE5ED;
}

h1, h2, h3 {
    color: #24476B;
    font-weight: 650;
}

p, label {
    color: #45596B;
}

.stButton > button {
    background-color: #4A9B9A;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #367F7E;
    color: white;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E1E8EF;
}

div[data-testid="stExpander"] {
    background-color: white;
    border-radius: 10px;
    border: 1px solid #E1E8EF;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border-radius: 12px;
}

hr {
    border-color: #DCE5ED;
}

.small-text {
    color: #708090;
    font-size: 14px;
}

.main-header {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #E1E8EF;
    margin-bottom: 20px;
}

.status-open {
    color: #26845B;
    font-weight: bold;
}

.status-closed {
    color: #C34E4E;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HOSPITAL ROOM DATABASE
# ==========================================

ROOMS = {
    "Main Entrance": {
        "department": "Entrance",
        "floor": "Ground Floor",
        "x": 0,
        "y": 2
    },

    "Reception": {
        "department": "Administration",
        "floor": "Ground Floor",
        "x": 2,
        "y": 2
    },

    "Emergency": {
        "department": "Emergency Department",
        "floor": "Ground Floor",
        "x": 4,
        "y": 4
    },

    "Triage": {
        "department": "Emergency Department",
        "floor": "Ground Floor",
        "x": 6,
        "y": 4
    },

    "Laboratory": {
        "department": "Diagnostic Department",
        "floor": "Ground Floor",
        "x": 4,
        "y": 0
    },

    "Radiology": {
        "department": "Diagnostic Department",
        "floor": "Ground Floor",
        "x": 6,
        "y": 0
    },

    "Pharmacy": {
        "department": "Medical Store",
        "floor": "Ground Floor",
        "x": 2,
        "y": 0
    },

    "Cardiology Ward": {
        "department": "Cardiology",
        "floor": "Ground Floor",
        "x": 8,
        "y": 2
    },

    "Surgery": {
        "department": "Surgical Department",
        "floor": "Ground Floor",
        "x": 8,
        "y": 0
    },

    "ICU": {
        "department": "Critical Care",
        "floor": "Ground Floor",
        "x": 10,
        "y": 2
    }
}


# ==========================================
# CORRIDOR DATABASE
# ==========================================

CORRIDORS = [
    ("C-01", "Main Entrance", "Reception", 2),
    ("C-02", "Reception", "Emergency", 3),
    ("C-03", "Emergency", "Triage", 2),
    ("C-04", "Reception", "Pharmacy", 2),
    ("C-05", "Pharmacy", "Laboratory", 2),

    # This corridor is initially closed
    ("C-06", "Laboratory", "Radiology", 2),

    ("C-07", "Triage", "Cardiology Ward", 3),
    ("C-08", "Radiology", "Cardiology Ward", 3),
    ("C-09", "Laboratory", "Surgery", 4),
    ("C-10", "Surgery", "Cardiology Ward", 2),
    ("C-11", "Cardiology Ward", "ICU", 2),
    ("C-12", "Surgery", "ICU", 3)
]


# ==========================================
# SESSION STATE
# ==========================================

if "corridor_status" not in st.session_state:

    st.session_state.corridor_status = {
        corridor[0]: (
            "CLOSED" if corridor[0] == "C-06" else "OPEN"
        )
        for corridor in CORRIDORS
    }

if "corridor_reason" not in st.session_state:

    st.session_state.corridor_reason = {
        corridor[0]: (
            "Maintenance work"
            if corridor[0] == "C-06"
            else "No reported issue"
        )
        for corridor in CORRIDORS
    }

if "last_route" not in st.session_state:
    st.session_state.last_route = None


# ==========================================
# DISTANCE CALCULATION
# ==========================================

def euclidean_distance(room1, room2):

    x1 = ROOMS[room1]["x"]
    y1 = ROOMS[room1]["y"]

    x2 = ROOMS[room2]["x"]
    y2 = ROOMS[room2]["y"]

    return math.sqrt(
        (x2 - x1) ** 2 +
        (y2 - y1) ** 2
    )


# ==========================================
# BUILD HOSPITAL GRAPH
# ==========================================

def build_hospital_graph():

    graph = nx.Graph()

    # Add all hospital rooms
    for room in ROOMS:
        graph.add_node(room)

    # Only add OPEN corridors
    for corridor in CORRIDORS:

        corridor_id, room1, room2, weight = corridor

        if st.session_state.corridor_status[corridor_id] == "OPEN":

            graph.add_edge(
                room1,
                room2,
                weight=weight,
                corridor_id=corridor_id
            )

    return graph


# ==========================================
# A* SEARCH ALGORITHM
# ==========================================

def a_star_search(graph, start, goal):

    if start not in graph or goal not in graph:
        return None, float("inf"), 0

    priority_queue = []

    heapq.heappush(
        priority_queue,
        (0, start)
    )

    g_score = {room: float("inf") for room in graph.nodes}
    g_score[start] = 0

    parent = {}

    expanded = 0

    while priority_queue:

        current_cost, current = heapq.heappop(priority_queue)

        if current_cost > g_score[current]:
            continue

        expanded += 1

        if current == goal:

            path = [goal]

            while path[-1] != start:
                path.append(parent[path[-1]])

            path.reverse()

            return path, g_score[goal], expanded

        for neighbor in graph.neighbors(current):

            edge_weight = graph[current][neighbor]["weight"]

            new_cost = g_score[current] + edge_weight

            if new_cost < g_score[neighbor]:

                g_score[neighbor] = new_cost
                parent[neighbor] = current

                heuristic = euclidean_distance(
                    neighbor,
                    goal
                )

                f_score = new_cost + heuristic

                heapq.heappush(
                    priority_queue,
                    (f_score, neighbor)
                )

    return None, float("inf"), expanded


# ==========================================
# DIJKSTRA SEARCH ALGORITHM
# ==========================================

def dijkstra_search(graph, start, goal):

    if start not in graph or goal not in graph:
        return None, float("inf"), 0

    distances = {
        room: float("inf")
        for room in graph.nodes
    }

    distances[start] = 0

    parent = {}

    priority_queue = [(0, start)]

    expanded = 0

    while priority_queue:

        current_distance, current = heapq.heappop(
            priority_queue
        )

        if current_distance > distances[current]:
            continue

        expanded += 1

        if current == goal:

            path = [goal]

            while path[-1] != start:
                path.append(parent[path[-1]])

            path.reverse()

            return path, distances[goal], expanded

        for neighbor in graph.neighbors(current):

            weight = graph[current][neighbor]["weight"]

            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:

                distances[neighbor] = new_distance
                parent[neighbor] = current

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbor)
                )

    return None, float("inf"), expanded


# ==========================================
# HOSPITAL MAP VISUALIZATION
# ==========================================

def draw_hospital_map(graph, selected_path=None):

    fig, ax = plt.subplots(figsize=(13, 6))

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    selected_path = selected_path or []

    # Draw corridors
    for corridor in CORRIDORS:

        corridor_id, room1, room2, weight = corridor

        x1 = ROOMS[room1]["x"]
        y1 = ROOMS[room1]["y"]

        x2 = ROOMS[room2]["x"]
        y2 = ROOMS[room2]["y"]

        is_open = (
            st.session_state.corridor_status[corridor_id]
            == "OPEN"
        )

        is_selected = (
            len(selected_path) > 1
            and room1 in selected_path
            and room2 in selected_path
            and abs(
                selected_path.index(room1)
                - selected_path.index(room2)
            ) == 1
        )

        if is_selected:

            color = "#269B68"
            linewidth = 4
            linestyle = "-"

        elif is_open:

            color = "#91A9BC"
            linewidth = 2.5
            linestyle = "-"

        else:

            color = "#D65B5B"
            linewidth = 3
            linestyle = "--"

        ax.plot(
            [x1, x2],
            [y1, y2],
            color=color,
            linewidth=linewidth,
            linestyle=linestyle,
            zorder=1
        )

        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2

        label = (
            "OPEN"
            if is_open
            else "CLOSED"
        )

        ax.text(
            mid_x,
            mid_y + 0.18,
            f"{corridor_id}\n{label}",
            fontsize=7,
            ha="center",
            color="#263746",
            bbox=dict(
                facecolor="white",
                edgecolor="#DCE5ED",
                boxstyle="round,pad=0.25"
            ),
            zorder=3
        )

    # Draw rooms
    for room, details in ROOMS.items():

        x = details["x"]
        y = details["y"]

        if room in selected_path:
            room_color = "#269B68"
        else:
            room_color = "#315F86"

        ax.scatter(
            x,
            y,
            s=700,
            color=room_color,
            edgecolors="white",
            linewidths=2,
            zorder=4
        )

        ax.text(
            x,
            y - 0.38,
            room,
            fontsize=8,
            ha="center",
            fontweight="bold",
            color="#263746",
            zorder=5
        )

    ax.set_title(
        "MediNav - Hospital Floor Plan",
        fontsize=15,
        color="#24476B",
        fontweight="bold",
        pad=20
    )

    ax.set_xlim(-1, 11)
    ax.set_ylim(-1.2, 5.5)

    ax.axis("off")

    plt.tight_layout()

    return fig


# ==========================================
# PAGE HEADER
# ==========================================

st.sidebar.markdown("## 🏥 MediNav")

st.sidebar.caption(
    "Smart Hospital Navigation System"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION MENU",
    [
        "Dashboard",
        "Find a Route",
        "Hospital Floor Map",
        "Room Directory",
        "Corridor Monitoring",
        "AI Algorithm Lab",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "AI232 | Introduction to Artificial Intelligence"
)

st.sidebar.caption(
    "Powered by A* Search and Dijkstra Algorithm"
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.markdown(
        "<div class='main-header'>"
        "<h1>🏥 MediNav Dashboard</h1>"
        "<p>Smart Hospital Navigation and Route Management System</p>"
        "</div>",
        unsafe_allow_html=True
    )

    total_rooms = len(ROOMS)
    total_corridors = len(CORRIDORS)

    open_corridors = sum(
        1 for status in st.session_state.corridor_status.values()
        if status == "OPEN"
    )

    closed_corridors = total_corridors - open_corridors

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Rooms",
        total_rooms
    )

    col2.metric(
        "Total Corridors",
        total_corridors
    )

    col3.metric(
        "Open Corridors",
        open_corridors
    )

    col4.metric(
        "Closed Corridors",
        closed_corridors
    )

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Hospital Floor Overview")

        graph = build_hospital_graph()

        st.pyplot(
            draw_hospital_map(graph),
            use_container_width=True
        )

    with right:

        st.subheader("System Alerts")

        if closed_corridors > 0:

            for corridor in CORRIDORS:

                corridor_id = corridor[0]

                if (
                    st.session_state.corridor_status[corridor_id]
                    == "CLOSED"
                ):

                    st.error(
                        f"{corridor_id} is CLOSED"
                    )

                    st.caption(
                        st.session_state.corridor_reason[corridor_id]
                    )

        else:

            st.success(
                "All corridors are currently open."
            )

        st.subheader("Quick Navigation")

        if st.button(
            "Find Hospital Route",
            use_container_width=True
        ):

            st.session_state["route_page_requested"] = True
            st.rerun()

    st.divider()

    st.subheader("How MediNav Works")

    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🗺️")
        st.markdown("**Hospital Mapping**")
        st.caption(
            "Rooms and corridors are represented as a graph."
        )

    with b:
        st.markdown("### 🧠")
        st.markdown("**AI Search Algorithms**")
        st.caption(
            "A* and Dijkstra find routes between hospital rooms."
        )

    with c:
        st.markdown("### 🚧")
        st.markdown("**Obstacle Handling**")
        st.caption(
            "Closed corridors are excluded from route planning."
        )


# ==========================================
# FIND A ROUTE
# ==========================================

elif page == "Find a Route":

    st.title("🧭 Find the Best Hospital Route")

    st.write(
        "Select your current location and destination. "
        "MediNav will calculate a route using the selected algorithm."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Starting Room",
            list(ROOMS.keys()),
            index=0
        )

    with col2:

        destination = st.selectbox(
            "Destination Room",
            list(ROOMS.keys()),
            index=5
        )

    algorithm = st.selectbox(
        "Select Search Algorithm",
        ["A* Search", "Dijkstra"]
    )

    if st.button(
        "Find Best Route",
        use_container_width=True
    ):

        if start == destination:

            st.warning(
                "Starting room and destination cannot be the same."
            )

        else:

            graph = build_hospital_graph()

            start_time = time.perf_counter()

            if algorithm == "A* Search":

                path, distance, expanded = a_star_search(
                    graph,
                    start,
                    destination
                )

            else:

                path, distance, expanded = dijkstra_search(
                    graph,
                    start,
                    destination
                )

            execution_time = (
                time.perf_counter() - start_time
            ) * 1000

            if path:

                st.session_state.last_route = {
                    "path": path,
                    "distance": distance,
                    "algorithm": algorithm
                }

                st.success(
                    "A valid route has been found!"
                )

                m1, m2, m3 = st.columns(3)

                m1.metric(
                    "Total Distance",
                    f"{distance:.2f} units"
                )

                m2.metric(
                    "Rooms Visited",
                    len(path)
                )

                m3.metric(
                    "Expanded Nodes",
                    expanded
                )

                st.subheader("Recommended Route")

                route_text = " ➜ ".join(path)

                st.markdown(
                    f"### {route_text}"
                )

                st.caption(
                    f"Algorithm: {algorithm} | "
                    f"Execution Time: {execution_time:.4f} ms"
                )

                st.subheader("Route Visualization")

                st.pyplot(
                    draw_hospital_map(
                        graph,
                        path
                    ),
                    use_container_width=True
                )

                st.subheader("Step-by-Step Directions")

                for i, room in enumerate(path):

                    if i == 0:

                        st.info(
                            f"Start from {room}"
                        )

                    elif i == len(path) - 1:

                        st.success(
                            f"Destination reached: {room}"
                        )

                    else:

                        previous_room = path[i - 1]

                        corridor_id = graph[
                            previous_room
                        ][room]["corridor_id"]

                        st.write(
                            f"Step {i}: Move from "
                            f"{previous_room} to {room} "
                            f"through {corridor_id}."
                        )

                st.subheader("Closed Corridor Validation")

                closed_found = False

                for corridor in CORRIDORS:

                    corridor_id, room1, room2, weight = corridor

                    if (
                        st.session_state.corridor_status[corridor_id]
                        == "CLOSED"
                    ):

                        closed_found = True

                        st.error(
                            f"{corridor_id}: {room1} ↔ {room2} "
                            f"REJECTED — "
                            f"{st.session_state.corridor_reason[corridor_id]}"
                        )

                if not closed_found:

                    st.success(
                        "No closed corridors are currently reported."
                    )

            else:

                st.error(
                    "No available route exists between these rooms."
                )

                st.warning(
                    "Some corridors may be closed. "
                    "Check Corridor Monitoring."
                )


# ==========================================
# HOSPITAL FLOOR MAP
# ==========================================

elif page == "Hospital Floor Map":

    st.title("🗺️ Hospital Floor Map")

    st.write(
        "Visual representation of hospital rooms and connected corridors."
    )

    graph = build_hospital_graph()

    st.pyplot(
        draw_hospital_map(graph),
        use_container_width=True
    )

    st.subheader("Map Legend")

    l1, l2, l3 = st.columns(3)

    l1.markdown("🟦 **Hospital Room**")
    l2.markdown("🟩 **Selected Route**")
    l3.markdown("🟥 **Closed Corridor**")

    st.info(
        "Green lines show a selected route. "
        "Red dashed lines represent closed corridors. "
        "Blue-grey lines represent open corridors."
    )


# ==========================================
# ROOM DIRECTORY
# ==========================================

elif page == "Room Directory":

    st.title("🚪 Hospital Room Directory")

    st.write(
        "Search hospital rooms and view their departments."
    )

    search = st.text_input(
        "Search Room or Department"
    )

    department_filter = st.selectbox(
        "Filter by Department",
        ["All"] + sorted(
            set(
                details["department"]
                for details in ROOMS.values()
            )
        )
    )

    st.divider()

    for room, details in ROOMS.items():

        matches_search = (
            search.lower() in room.lower()
            or search.lower() in details["department"].lower()
        )

        matches_department = (
            department_filter == "All"
            or details["department"] == department_filter
        )

        if matches_search and matches_department:

            with st.container(border=True):

                col1, col2 = st.columns([2, 1])

                with col1:

                    st.subheader(room)

                    st.caption(
                        details["department"]
                    )

                with col2:

                    st.write(
                        f"**Floor:** {details['floor']}"
                    )


# ==========================================
# CORRIDOR MONITORING
# ==========================================

elif page == "Corridor Monitoring":

    st.title("🚧 Corridor Monitoring System")

    st.write(
        "Monitor corridor availability and simulate maintenance updates."
    )

    open_count = sum(
        1 for status in st.session_state.corridor_status.values()
        if status == "OPEN"
    )

    closed_count = len(CORRIDORS) - open_count

    c1, c2 = st.columns(2)

    c1.metric(
        "Open Corridors",
        open_count
    )

    c2.metric(
        "Closed Corridors",
        closed_count
    )

    st.divider()

    st.subheader("Manage Corridor Status")

    for corridor in CORRIDORS:

        corridor_id, room1, room2, weight = corridor

        with st.expander(
            f"{corridor_id}: {room1} ↔ {room2}"
        ):

            current_status = st.session_state.corridor_status[
                corridor_id
            ]

            status_options = ["OPEN", "CLOSED"]

            selected_status = st.selectbox(
                "Corridor Status",
                status_options,
                index=status_options.index(current_status),
                key=f"status_{corridor_id}"
            )

            reason = st.text_input(
                "Reason / Maintenance Information",
                value=st.session_state.corridor_reason[
                    corridor_id
                ],
                key=f"reason_{corridor_id}"
            )

            if st.button(
                f"Update {corridor_id}",
                key=f"update_{corridor_id}"
            ):

                st.session_state.corridor_status[
                    corridor_id
                ] = selected_status

                st.session_state.corridor_reason[
                    corridor_id
                ] = reason

                st.success(
                    f"{corridor_id} updated successfully."
                )

                st.rerun()

            if current_status == "OPEN":

                st.success("Current Status: OPEN")

            else:

                st.error("Current Status: CLOSED")

                st.caption(
                    st.session_state.corridor_reason[corridor_id]
                )

    st.divider()

    if st.button(
        "Reset All Corridors to Default",
        use_container_width=True
    ):

        for corridor in CORRIDORS:

            corridor_id = corridor[0]

            if corridor_id == "C-06":

                st.session_state.corridor_status[
                    corridor_id
                ] = "CLOSED"

                st.session_state.corridor_reason[
                    corridor_id
                ] = "Maintenance work"

            else:

                st.session_state.corridor_status[
                    corridor_id
                ] = "OPEN"

                st.session_state.corridor_reason[
                    corridor_id
                ] = "No reported issue"

        st.success(
            "Corridor statuses have been reset."
        )

        st.rerun()


# ==========================================
# AI ALGORITHM LAB
# ==========================================

elif page == "AI Algorithm Lab":

    st.title("🧠 AI Algorithm Laboratory")

    st.write(
        "Compare A* Search and Dijkstra on the same hospital graph."
    )

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "Start Room",
            list(ROOMS.keys()),
            index=0,
            key="lab_start"
        )

    with col2:

        goal = st.selectbox(
            "Destination Room",
            list(ROOMS.keys()),
            index=5,
            key="lab_goal"
        )

    if st.button(
        "Compare Algorithms",
        use_container_width=True
    ):

        if start == goal:

            st.warning(
                "Select two different rooms."
            )

        else:

            graph = build_hospital_graph()

            start_time = time.perf_counter()

            a_path, a_distance, a_expanded = a_star_search(
                graph,
                start,
                goal
            )

            a_time = (
                time.perf_counter() - start_time
            ) * 1000

            start_time = time.perf_counter()

            d_path, d_distance, d_expanded = dijkstra_search(
                graph,
                start,
                goal
            )

            d_time = (
                time.perf_counter() - start_time
            ) * 1000

            st.subheader("Algorithm Comparison")

            st.write(
                "Both algorithms use the same available hospital corridors."
            )

            if a_path is None or d_path is None:

                st.error(
                    "No route could be found using the available corridors."
                )

            else:

                st.table({

                    "Performance": [
                        "Total Distance",
                        "Expanded Nodes",
                        "Execution Time (ms)",
                        "Route"
                    ],

                    "A* Search": [
                        f"{a_distance:.2f}",
                        a_expanded,
                        f"{a_time:.4f}",
                        " → ".join(a_path)
                    ],

                    "Dijkstra": [
                        f"{d_distance:.2f}",
                        d_expanded,
                        f"{d_time:.4f}",
                        " → ".join(d_path)
                    ]

                })

                st.subheader("A* Route")

                st.success(
                    " → ".join(a_path)
                )

                st.subheader("Dijkstra Route")

                st.info(
                    " → ".join(d_path)
                )

                st.pyplot(
                    draw_hospital_map(
                        graph,
                        a_path
                    ),
                    use_container_width=True
                )

                st.caption(
                    "Execution times can vary between runs and are "
                    "affected by the computer and software environment."
                )


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.title("ℹ️ About MediNav")

    st.markdown("""
    ### Smart Hospital Navigation System

    MediNav is an AI-based hospital navigation prototype.
    It helps users find routes between different hospital rooms.

    ### Problem Statement

    Large hospitals contain many rooms and corridors.
    Visitors may find it difficult to locate departments.
    Some corridors may become unavailable due to maintenance
    or other temporary restrictions.

    ### Proposed Solution

    MediNav models the hospital as a graph.

    - Rooms are represented as nodes.
    - Corridors are represented as edges.
    - Corridor weights represent travel distance.
    - Closed corridors are excluded from route planning.

    ### AI Algorithms

    **1. A* Search**

    A* uses the actual cost and a heuristic estimate
    to guide the search toward the destination.

    **2. Dijkstra Algorithm**

    Dijkstra calculates the shortest path using
    the accumulated distance from the starting room.

    ### Main Features

    - Hospital floor map
    - Room directory
    - Route calculation
    - Closed corridor handling
    - Alternative route finding
    - Algorithm comparison

    ### Technologies

    - Python
    - Streamlit
    - NetworkX
    - Matplotlib
    - A* Search
    - Dijkstra Algorithm

    ### Project Course

    AI232 — Introduction to Artificial Intelligence

    Air University
    """)

    st.warning(
        "This is an academic simulation using sample hospital rooms "
        "and manually controlled corridor statuses. It is not connected "
        "to a real hospital, live sensors, or emergency services."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#708090; padding:10px;">
        <b>MediNav</b> | Smart Hospital Navigation System<br>
        AI232 - Introduction to Artificial Intelligence<br>
        Academic Project Prototype
    </div>
    """,
    unsafe_allow_html=True
)




