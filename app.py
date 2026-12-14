
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import heapq
import math
import time

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Based Smart Hospital Navigation System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. PROFESSIONAL WEBSITE DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background: #F3F6FA;
    color: #25364A;
}

[data-testid="stSidebar"] {
    background: #172D46;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .stRadio label {
    padding: 8px;
}

h1, h2, h3 {
    color: #1D3855;
}

p {
    color: #53677C;
}

.hero {
    background: linear-gradient(115deg, #173652, #287C85);
    padding: 32px;
    border-radius: 18px;
    color: white;
    margin-bottom: 22px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #E5F1F5;
    font-size: 16px;
}

.section-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E1E8EF;
    margin-bottom: 15px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E0E8EF;
    padding: 18px;
    border-radius: 14px;
}

.stButton > button {
    background: #258B89;
    color: white;
    border: none;
    border-radius: 9px;
    min-height: 42px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #176E70;
    color: white;
    border: none;
}

div[data-testid="stExpander"] {
    background: white;
    border: 1px solid #DFE7ED;
    border-radius: 12px;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
}

hr {
    border-color: #DCE5ED;
}

.footer {
    text-align: center;
    color: #8090A0;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. HOSPITAL ROOM DATABASE
# =====================================================

ROOMS = {
    "Main Entrance": {
        "x": 0, "y": 2,
        "department": "Entrance",
        "floor": "Ground Floor"
    },
    "Reception": {
        "x": 2, "y": 2,
        "department": "Administration",
        "floor": "Ground Floor"
    },
    "Emergency": {
        "x": 4, "y": 4,
        "department": "Emergency",
        "floor": "Ground Floor"
    },
    "Triage": {
        "x": 6, "y": 4,
        "department": "Emergency",
        "floor": "Ground Floor"
    },
    "Laboratory": {
        "x": 4, "y": 0,
        "department": "Diagnostics",
        "floor": "Ground Floor"
    },
    "Radiology": {
        "x": 6, "y": 0,
        "department": "Diagnostics",
        "floor": "Ground Floor"
    },
    "Pharmacy": {
        "x": 2, "y": 0,
        "department": "Medical Store",
        "floor": "Ground Floor"
    },
    "Cardiology Ward": {
        "x": 8, "y": 2,
        "department": "Cardiology",
        "floor": "Ground Floor"
    },
    "Surgery": {
        "x": 8, "y": 0,
        "department": "Surgical Department",
        "floor": "Ground Floor"
    },
    "ICU": {
        "x": 10, "y": 2,
        "department": "Critical Care",
        "floor": "Ground Floor"
    }
}


# =====================================================
# 4. CORRIDOR DATABASE
# =====================================================

CORRIDORS = [
    ("C-01", "Main Entrance", "Reception", 2),
    ("C-02", "Reception", "Emergency", 3),
    ("C-03", "Emergency", "Triage", 2),
    ("C-04", "Reception", "Pharmacy", 2),
    ("C-05", "Pharmacy", "Laboratory", 2),
    ("C-06", "Laboratory", "Radiology", 2),
    ("C-07", "Triage", "Cardiology Ward", 3),
    ("C-08", "Radiology", "Cardiology Ward", 3),
    ("C-09", "Laboratory", "Surgery", 4),
    ("C-10", "Surgery", "Cardiology Ward", 2),
    ("C-11", "Cardiology Ward", "ICU", 2),
    ("C-12", "Surgery", "ICU", 3)
]


# =====================================================
# 5. SESSION STATE
# =====================================================

if "status" not in st.session_state:

    st.session_state.status = {
        c[0]: ("CLOSED" if c[0] == "C-06" else "OPEN")
        for c in CORRIDORS
    }

if "reason" not in st.session_state:

    st.session_state.reason = {
        c[0]: ("Maintenance work" if c[0] == "C-06"
               else "No reported issue")
        for c in CORRIDORS
    }

if "route_result" not in st.session_state:
    st.session_state.route_result = None


# =====================================================
# 6. DISTANCE / HEURISTIC
# =====================================================

def heuristic(a, b):

    x1, y1 = ROOMS[a]["x"], ROOMS[a]["y"]
    x2, y2 = ROOMS[b]["x"], ROOMS[b]["y"]

    return math.sqrt(
        (x2-x1)**2 + (y2-y1)**2
    )


# =====================================================
# 7. CREATE HOSPITAL GRAPH
# =====================================================

def create_graph():

    graph = nx.Graph()

    for room in ROOMS:
        graph.add_node(room)

    for cid, room1, room2, weight in CORRIDORS:

        if st.session_state.status[cid] == "OPEN":

            graph.add_edge(
                room1,
                room2,
                weight=weight,
                corridor=cid
            )

    return graph


# =====================================================
# 8. A* SEARCH
# =====================================================

def astar(graph, start, goal):

    queue = [(heuristic(start, goal), 0, start)]

    distance = {
        node: float("inf")
        for node in graph.nodes
    }

    distance[start] = 0
    parent = {}
    expanded = 0

    while queue:

        f, cost, current = heapq.heappop(queue)

        if cost > distance[current]:
            continue

        expanded += 1

        if current == goal:

            path = [goal]

            while path[-1] != start:
                path.append(parent[path[-1]])

            path.reverse()

            return path, distance[goal], expanded

        for neighbor in graph.neighbors(current):

            new_cost = (
                distance[current]
                + graph[current][neighbor]["weight"]
            )

            if new_cost < distance[neighbor]:

                distance[neighbor] = new_cost
                parent[neighbor] = current

                new_f = new_cost + heuristic(
                    neighbor, goal
                )

                heapq.heappush(
                    queue,
                    (new_f, new_cost, neighbor)
                )

    return None, float("inf"), expanded


# =====================================================
# 9. DIJKSTRA SEARCH
# =====================================================

def dijkstra(graph, start, goal):

    queue = [(0, start)]

    distance = {
        node: float("inf")
        for node in graph.nodes
    }

    distance[start] = 0
    parent = {}
    expanded = 0

    while queue:

        cost, current = heapq.heappop(queue)

        if cost > distance[current]:
            continue

        expanded += 1

        if current == goal:

            path = [goal]

            while path[-1] != start:
                path.append(parent[path[-1]])

            path.reverse()

            return path, distance[goal], expanded

        for neighbor in graph.neighbors(current):

            new_cost = (
                distance[current]
                + graph[current][neighbor]["weight"]
            )

            if new_cost < distance[neighbor]:

                distance[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_cost, neighbor)
                )

    return None, float("inf"), expanded


# =====================================================
# 10. DRAW HOSPITAL FLOOR MAP
# =====================================================

def draw_map(selected_path=None):

    fig, ax = plt.subplots(figsize=(12, 6))

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    selected_path = selected_path or []

    # Corridors
    for cid, r1, r2, weight in CORRIDORS:

        x1, y1 = ROOMS[r1]["x"], ROOMS[r1]["y"]
        x2, y2 = ROOMS[r2]["x"], ROOMS[r2]["y"]

        status = st.session_state.status[cid]

        selected = (
            len(selected_path) > 1
            and r1 in selected_path
            and r2 in selected_path
            and abs(
                selected_path.index(r1)
                - selected_path.index(r2)
            ) == 1
        )

        if selected:
            color = "#249B68"
            width = 4
            style = "-"

        elif status == "CLOSED":
            color = "#D65B5B"
            width = 3
            style = "--"

        else:
            color = "#9AAEBF"
            width = 2
            style = "-"

        ax.plot(
            [x1, x2],
            [y1, y2],
            color=color,
            linewidth=width,
            linestyle=style,
            zorder=1
        )

        ax.text(
            (x1+x2)/2,
            (y1+y2)/2 + 0.18,
            cid,
            fontsize=8,
            color="#34495E",
            ha="center",
            bbox=dict(
                facecolor="white",
                edgecolor="#DFE7ED",
                boxstyle="round,pad=0.2"
            ),
            zorder=3
        )

    # Rooms
    for room, details in ROOMS.items():

        x = details["x"]
        y = details["y"]

        room_color = (
            "#249B68"
            if room in selected_path
            else "#315F86"
        )

        ax.scatter(
            x, y,
            s=750,
            color=room_color,
            edgecolors="white",
            linewidth=2,
            zorder=4
        )

        ax.text(
            x,
            y-0.4,
            room,
            fontsize=8,
            color="#25364A",
            ha="center",
            fontweight="bold"
        )

    ax.set_title(
        "HOSPITAL FLOOR PLAN",
        fontsize=15,
        color="#1D3855",
        fontweight="bold"
    )

    ax.set_xlim(-1, 11)
    ax.set_ylim(-1.2, 5.5)
    ax.axis("off")

    plt.tight_layout()

    return fig


# =====================================================
# 11. SIDEBAR
# =====================================================

st.sidebar.markdown(
    """
    <div style="text-align:center;padding:15px 0;">
        <h1 style="color:white;">🏥 AI Based  Hospital Navigation System</h1>
        <p style="color:#B9D5DF;">
            AI Hospital Simulation
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Hospital Simulation",
        "Find a Route",
        "Room Directory",
        "Corridor Management",
        "Algorithm Comparison",
        "Project Information"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### SYSTEM STATUS")

st.sidebar.success("Navigation Engine Active")

st.sidebar.caption(
    "AI232 | Air University"
)


# =====================================================
# 12. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Smart Hospital Navigation</h1>
        <p>
        Welcome to MediNav AI Simulation.
        Navigate hospital rooms, monitor corridors,
        and discover the shortest available route.
        </p>
    </div>
    """, unsafe_allow_html=True)

    total_rooms = len(ROOMS)
    total_corridors = len(CORRIDORS)

    opened = sum(
        1 for s in st.session_state.status.values()
        if s == "OPEN"
    )

    closed = total_corridors - opened

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Hospital Rooms", total_rooms)
    c2.metric("Total Corridors", total_corridors)
    c3.metric("Available", opened)
    c4.metric("Unavailable", closed)

    st.divider()

    left, right = st.columns([1.7, 1])

    with left:

        st.subheader("Hospital Overview")

        st.pyplot(
            draw_map(),
            use_container_width=True
        )

    with right:

        st.subheader("System Notifications")

        for corridor in CORRIDORS:

            cid = corridor[0]

            if st.session_state.status[cid] == "CLOSED":

                st.error(
                    f"{cid} — CLOSED"
                )

                st.caption(
                    st.session_state.reason[cid]
                )

        st.subheader("Quick Navigation")

        st.write(
            "Use the navigation menu to simulate routes."
        )

    st.divider()

    st.subheader("Platform Features")

    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🗺️")
        st.markdown("**Hospital Simulation**")
        st.caption("View rooms and corridors.")

    with b:
        st.markdown("### 🧠")
        st.markdown("**AI Route Planning**")
        st.caption("Calculate shortest routes.")

    with c:
        st.markdown("### 🚧")
        st.markdown("**Obstacle Detection**")
        st.caption("Avoid closed corridors.")


# =====================================================
# 13. HOSPITAL SIMULATION
# =====================================================

elif page == "Hospital Simulation":

    st.title("🏥 Hospital Environment Simulation")

    st.write(
        "Explore the sample hospital layout and its connected rooms."
    )

    st.pyplot(
        draw_map(),
        use_container_width=True
    )

    st.divider()

    st.subheader("Hospital Room Layout")

    cols = st.columns(3)

    for i, (room, details) in enumerate(ROOMS.items()):

        with cols[i % 3]:

            with st.container(border=True):

                st.markdown(f"### 🚪 {room}")

                st.caption(
                    details["department"]
                )

                st.caption(
                    details["floor"]
                )


# =====================================================
# 14. FIND A ROUTE
# =====================================================


# =====================================================
# 14. FIND A ROUTE - AI PATH SIMULATION
# =====================================================

elif page == "Find a Route":

    st.title("🧭 AI Hospital Path Simulation")

    st.write(
        "Select your starting room and destination, "
        "then run the simulation to find the best available path."
    )

    st.divider()

    # ROOM SELECTION

    col1, col2 = st.columns(2)

    with col1:

        start = st.selectbox(
            "📍 Starting Location",
            list(ROOMS.keys()),
            index=0,
            key="path_start"
        )

    with col2:

        goal = st.selectbox(
            "🎯 Destination",
            list(ROOMS.keys()),
            index=5,
            key="path_goal"
        )

    st.divider()

    # RUN BUTTON

    st.markdown("### ⚡ Run AI Simulation")

    run_simulation = st.button(
        "▶ RUN SIMULATION",
        use_container_width=True
    )

    if run_simulation:

        if start == goal:

            st.warning(
                "Please select two different rooms."
            )

        else:

            graph = create_graph()

            # -----------------------------------------
            # FIND ALL POSSIBLE SIMPLE PATHS
            # -----------------------------------------

            all_paths = list(
                nx.all_simple_paths(
                    nx.Graph([
                        (c[1], c[2])
                        for c in CORRIDORS
                    ]),
                    start,
                    goal
                )
            )

            valid_paths = []
            rejected_paths = []

            # -----------------------------------------
            # CHECK EACH PATH
            # -----------------------------------------

            for path in all_paths:

                total_distance = 0
                path_corridors = []
                closed_corridors = []

                for i in range(len(path) - 1):

                    room1 = path[i]
                    room2 = path[i + 1]

                    matching_corridor = None

                    for corridor in CORRIDORS:

                        cid, r1, r2, weight = corridor

                        if (
                            (r1 == room1 and r2 == room2)
                            or
                            (r1 == room2 and r2 == room1)
                        ):

                            matching_corridor = corridor
                            break

                    if matching_corridor:

                        cid, r1, r2, weight = matching_corridor

                        path_corridors.append(cid)

                        if st.session_state.status[cid] == "CLOSED":

                            closed_corridors.append(cid)

                        else:

                            total_distance += weight

                if closed_corridors:

                    rejected_paths.append({
                        "path": path,
                        "corridors": path_corridors,
                        "closed": closed_corridors
                    })

                else:

                    valid_paths.append({
                        "path": path,
                        "distance": total_distance,
                        "corridors": path_corridors
                    })

            # -----------------------------------------
            # SORT VALID PATHS
            # -----------------------------------------

            valid_paths.sort(
                key=lambda item: item["distance"]
            )

            st.session_state.route_result = None

            st.divider()

            st.subheader("🔍 Simulation Results")

            st.metric(
                "Total Paths Examined",
                len(all_paths)
            )

            result_col1, result_col2 = st.columns(2)

            result_col1.metric(
                "Valid Paths",
                len(valid_paths)
            )

            result_col2.metric(
                "Rejected Paths",
                len(rejected_paths)
            )

            st.divider()

            # -----------------------------------------
            # SHOW REJECTED PATHS
            # -----------------------------------------

            st.subheader("❌ Rejected Paths")

            if rejected_paths:

                for index, item in enumerate(
                    rejected_paths,
                    start=1
                ):

                    path_text = " → ".join(item["path"])

                    with st.expander(
                        f"Rejected Path {index}: {path_text}"
                    ):

                        st.error(
                            "This path is not available."
                        )

                        st.write(
                            "**Closed Corridors:**"
                        )

                        for cid in item["closed"]:

                            corridor_reason = (
                                st.session_state.reason[cid]
                            )

                            st.error(
                                f"{cid} — CLOSED: {corridor_reason}"
                            )

            else:

                st.success(
                    "No paths were rejected."
                )

            st.divider()

            # -----------------------------------------
            # SHOW VALID PATHS
            # -----------------------------------------

            st.subheader("✅ Available Paths")

            if valid_paths:

                for index, item in enumerate(
                    valid_paths,
                    start=1
                ):

                    path_text = " → ".join(item["path"])

                    if index == 1:

                        st.success(
                            f"BEST PATH: {path_text}"
                        )

                        st.metric(
                            "Best Route Distance",
                            f"{item['distance']:.2f} units"
                        )

                        st.session_state.route_result = {
                            "path": item["path"],
                            "distance": item["distance"]
                        }

                    else:

                        st.info(
                            f"Alternative Path {index}: {path_text}"
                        )

                        st.caption(
                            f"Distance: {item['distance']:.2f} units"
                        )

                # -------------------------------------
                # BEST ROUTE VISUALIZATION
                # -------------------------------------

                best_path = valid_paths[0]["path"]

                st.divider()

                st.subheader("🗺️ Best Path Visualization")

                st.pyplot(
                    draw_map(best_path),
                    use_container_width=True
                )

                st.success(
                    "AI selected the shortest available route."
                )

                # -------------------------------------
                # NAVIGATION DIRECTIONS
                # -------------------------------------

                st.subheader("📍 Navigation Instructions")

                for i, room in enumerate(best_path):

                    if i == 0:

                        st.info(
                            f"START: {room}"
                        )

                    elif i == len(best_path) - 1:

                        st.success(
                            f"DESTINATION REACHED: {room}"
                        )

                    else:

                        previous_room = best_path[i - 1]

                        cid = graph[
                            previous_room
                        ][room]["corridor"]

                        st.write(
                            f"Step {i}: Go from "
                            f"{previous_room} to {room} "
                            f"using corridor {cid}."
                        )

            else:

                st.error(
                    "No valid route is available between these rooms."
                )

                st.warning(
                    "All possible paths contain one or more closed corridors."
                )



# =====================================================
# 15. ROOM DIRECTORY
# =====================================================

elif page == "Room Directory":

    st.title("🚪 Hospital Room Directory")

    search = st.text_input(
        "Search for a room or department"
    )

    departments = sorted(
        set(
            d["department"]
            for d in ROOMS.values()
        )
    )

    selected_department = st.selectbox(
        "Select Department",
        ["All"] + departments
    )

    st.divider()

    cols = st.columns(2)

    count = 0

    for room, details in ROOMS.items():

        matches = (
            search.lower() in room.lower()
            or search.lower() in details["department"].lower()
        )

        department_matches = (
            selected_department == "All"
            or details["department"] == selected_department
        )

        if matches and department_matches:

            with cols[count % 2]:

                with st.container(border=True):

                    st.subheader(f"🏥 {room}")

                    st.write(
                        f"Department: {details['department']}"
                    )

                    st.caption(
                        f"Location: {details['floor']}"
                    )

            count += 1

    if count == 0:
        st.warning("No matching room found.")


# =====================================================
# 16. CORRIDOR MANAGEMENT
# =====================================================

elif page == "Corridor Management":

    st.title("🚧 Corridor Management Center")

    st.write(
        "Manage corridor availability in this hospital simulation."
    )

    for corridor in CORRIDORS:

        cid, r1, r2, weight = corridor

        with st.expander(
            f"{cid} | {r1} ↔ {r2}"
        ):

            current = st.session_state.status[cid]

            new_status = st.selectbox(
                "Status",
                ["OPEN", "CLOSED"],
                index=(
                    0 if current == "OPEN" else 1
                ),
                key=f"new_{cid}"
            )

            reason = st.text_input(
                "Reason",
                value=st.session_state.reason[cid],
                key=f"why_{cid}"
            )

            if st.button(
                "SAVE CHANGES",
                key=f"save_{cid}"
            ):

                st.session_state.status[cid] = new_status
                st.session_state.reason[cid] = reason

                st.success(
                    f"{cid} status updated."
                )

                st.rerun()

            if current == "OPEN":
                st.success("Currently OPEN")
            else:
                st.error("Currently CLOSED")

    st.divider()

    if st.button("RESET DEFAULT CORRIDOR STATUS"):

        for corridor in CORRIDORS:

            cid = corridor[0]

            st.session_state.status[cid] = (
                "CLOSED" if cid == "C-06" else "OPEN"
            )

            st.session_state.reason[cid] = (
                "Maintenance work"
                if cid == "C-06"
                else "No reported issue"
            )

        st.rerun()


# =====================================================
# 17. ALGORITHM COMPARISON
# =====================================================

elif page == "Algorithm Comparison":

    st.title("🧠 AI Algorithm Performance Lab")

    st.write(
        "Compare A* and Dijkstra using the same hospital graph."
    )

    c1, c2 = st.columns(2)

    with c1:

        start = st.selectbox(
            "Start",
            list(ROOMS.keys()),
            key="compare_start"
        )

    with c2:

        goal = st.selectbox(
            "Goal",
            list(ROOMS.keys()),
            index=5,
            key="compare_goal"
        )

    if st.button(
        "RUN ALGORITHM COMPARISON",
        use_container_width=True
    ):

        if start == goal:

            st.warning("Select different rooms.")

        else:

            graph = create_graph()

            t1 = time.perf_counter()

            ap, ad, ae = astar(
                graph, start, goal
            )

            at = (
                time.perf_counter() - t1
            ) * 1000

            t2 = time.perf_counter()

            dp, dd, de = dijkstra(
                graph, start, goal
            )

            dt = (
                time.perf_counter() - t2
            ) * 1000

            if ap is None or dp is None:

                st.error("No route available.")

            else:

                st.subheader("Performance Results")

                st.table({
                    "Metric": [
                        "Distance",
                        "Expanded Nodes",
                        "Execution Time (ms)",
                        "Route"
                    ],

                    "A* Search": [
                        round(ad, 2),
                        ae,
                        round(at, 4),
                        " → ".join(ap)
                    ],

                    "Dijkstra": [
                        round(dd, 2),
                        de,
                        round(dt, 4),
                        " → ".join(dp)
                    ]
                })

                st.success(
                    "A* route: " + " → ".join(ap)
                )

                st.info(
                    "Dijkstra route: " + " → ".join(dp)
                )

                st.pyplot(
                    draw_map(ap),
                    use_container_width=True
                )

                st.caption(
                    "Execution time may vary across runs and computers."
                )


# =====================================================
# 18. PROJECT INFORMATION
# =====================================================

elif page == "Project Information":

    st.title("📘 About MediNav")

    st.markdown("""
    ## Smart Hospital Navigation System

    MediNav is an AI-based navigation simulation
    designed to help users find paths between hospital rooms.

    ### Problem

    Large hospitals have many rooms and corridors.
    Visitors can have difficulty finding departments.
    A corridor can also become unavailable because of maintenance.

    ### Solution

    MediNav models the hospital as a graph.

    - Rooms are graph nodes.
    - Corridors are graph edges.
    - Distance is represented by edge weights.
    - Closed corridors are excluded from route planning.

    ### Algorithms

    **A* Search:** Uses path cost and a heuristic estimate
    to guide the search toward the destination.

    **Dijkstra:** Finds the shortest path using accumulated
    distance from the starting point.

    ### Technologies

    - Python
    - Streamlit
    - NetworkX
    - Matplotlib
    - A* Search
    - Dijkstra Algorithm

    ### Academic Details

    Course: AI232 — Introduction to Artificial Intelligence

    Project: Smart Hospital Navigation System
    """)

    st.warning(
        "This is a sample academic simulation. "
        "It does not connect to real hospital systems, "
        "live corridor sensors, or emergency services."
    )


# =====================================================
# 19. FOOTER
# =====================================================

st.markdown("""
<hr>
<div class="footer">
    <b>Ai based hospital navigation system</b><br>
    Smart Hospital Navigation System<br>
    AI232 | Air University | Academic Project
</div>
""", unsafe_allow_html=True)





