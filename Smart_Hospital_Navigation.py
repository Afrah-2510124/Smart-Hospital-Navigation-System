"""
AI232 CCP: Smart Hospital Emergency Navigation System
Algorithms: A* Search and Dijkstra's Algorithm
Environment: Python / Jupyter Notebook

Required libraries:
    pip install networkx matplotlib ipywidgets

In Jupyter, enable widgets if your environment requires it.
The system uses a sample hospital map. Replace locations/corridors with
verified floor-plan data before using it in a real hospital.
"""

import math
import heapq
import time
import networkx as nx
import matplotlib.pyplot as plt
import streamlit as st

# --------------------------- HOSPITAL MAP ---------------------------

LOCATIONS = {
    "Main Entrance": (0, 0),
    "Reception": (2, 0),
    "Emergency": (2, 4),
    "Triage": (4, 4),
    "Laboratory": (6, 0),
    "Radiology": (6, 3),
    "Pharmacy": (4, 0),
    "Cardiology Ward": (8, 3),
    "Surgery": (8, 0),
}

CORRIDORS = [
    ("Main Entrance", "Reception"),
    ("Reception", "Emergency"),
    ("Reception", "Pharmacy"),
    ("Emergency", "Triage"),
    ("Triage", "Radiology"),
    ("Pharmacy", "Laboratory"),
    ("Laboratory", "Radiology"),
    ("Laboratory", "Surgery"),
    ("Radiology", "Cardiology Ward"),
    ("Surgery", "Cardiology Ward"),
]

SERVICES = {
    "Emergency Department": "Emergency",
    "Laboratory": "Laboratory",
    "Radiology": "Radiology",
    "Pharmacy": "Pharmacy",
    "Cardiology": "Cardiology Ward",
    "Surgery": "Surgery",
}


def euclidean_distance(place_a, place_b):
    """Straight-line distance between two map coordinates."""
    x1, y1 = LOCATIONS[place_a]
    x2, y2 = LOCATIONS[place_b]
    return math.hypot(x2 - x1, y2 - y1)


def build_graph(blocked_corridors=None):
    """
    Create an undirected weighted graph.
    Blocked corridors are excluded from the graph.
    Edge weights represent illustrative distance units.
    """
    blocked = set()
    if blocked_corridors:
        blocked = {frozenset(edge) for edge in blocked_corridors}

    graph = {place: {} for place in LOCATIONS}

    for place_a, place_b in CORRIDORS:
        if frozenset((place_a, place_b)) in blocked:
            continue

        weight = euclidean_distance(place_a, place_b)
        graph[place_a][place_b] = weight
        graph[place_b][place_a] = weight

    return graph


# --------------------------- A* SEARCH ---------------------------

def a_star(graph, start, goal):
    """
    A* search using Euclidean distance as its heuristic.
    Returns: (path, total_cost, expanded_nodes).
    """
    if start not in graph or goal not in graph:
        raise ValueError("Start and goal must be valid hospital locations.")

    frontier = [(euclidean_distance(start, goal), 0.0, start)]
    best_cost = {start: 0.0}
    parent = {}
    expanded = 0

    while frontier:
        f_score, current_cost, current = heapq.heappop(frontier)

        # Ignore an outdated queue entry.
        if current_cost > best_cost.get(current, float("inf")):
            continue

        expanded += 1

        if current == goal:
            path = reconstruct_path(parent, start, goal)
            return path, current_cost, expanded

        for neighbour, edge_cost in graph[current].items():
            new_cost = current_cost + edge_cost

            if new_cost < best_cost.get(neighbour, float("inf")):
                best_cost[neighbour] = new_cost
                parent[neighbour] = current
                heuristic = euclidean_distance(neighbour, goal)
                heapq.heappush(
                    frontier,
                    (new_cost + heuristic, new_cost, neighbour)
                )

    return None, float("inf"), expanded


# --------------------------- DIJKSTRA SEARCH ---------------------------

def dijkstra(graph, start, goal):
    """Dijkstra's algorithm for non-negative edge weights."""
    if start not in graph or goal not in graph:
        raise ValueError("Start and goal must be valid hospital locations.")

    frontier = [(0.0, start)]
    best_cost = {start: 0.0}
    parent = {}
    expanded = 0

    while frontier:
        current_cost, current = heapq.heappop(frontier)

        # Ignore an outdated queue entry.
        if current_cost > best_cost.get(current, float("inf")):
            continue

        expanded += 1

        if current == goal:
            path = reconstruct_path(parent, start, goal)
            return path, current_cost, expanded

        for neighbour, edge_cost in graph[current].items():
            new_cost = current_cost + edge_cost

            if new_cost < best_cost.get(neighbour, float("inf")):
                best_cost[neighbour] = new_cost
                parent[neighbour] = current
                heapq.heappush(frontier, (new_cost, neighbour))

    return None, float("inf"), expanded


def reconstruct_path(parent, start, goal):
    """Reconstruct route from parent links."""
    path = [goal]
    while path[-1] != start:
        previous = parent.get(path[-1])
        if previous is None:
            return None
        path.append(previous)
    path.reverse()
    return path


# --------------------------- AGENT / VALIDATION ---------------------------

def is_valid_path(graph, path, goal):
    """Check that the route ends at the goal and every edge exists."""
    if not path or path[-1] != goal:
        return False
    return all(
        next_place in graph[current]
        for current, next_place in zip(path, path[1:])
    )


def get_directions(path):
    if not path:
        return []
    return [
        f"Step {index}: {path[index - 1]} se {path[index]} tak jaayein."
        for index in range(1, len(path))
    ]


def find_route(start, destination_service, blocked_corridors=None,
               algorithm="A*"):
    """
    Goal-based navigation agent:
    receives current location and destination, then selects a valid route.
    """
    if start not in LOCATIONS:
        raise ValueError(f"Unknown start location: {start}")
    if destination_service not in SERVICES:
        raise ValueError(f"Unknown destination: {destination_service}")

    goal = SERVICES[destination_service]
    graph = build_graph(blocked_corridors)

    selected_algorithm = algorithm.strip().lower()
    if selected_algorithm in ("a*", "astar"):
        search_function = a_star
        algorithm_name = "A*"
    elif selected_algorithm in ("dijkstra", "dijkstra's"):
        search_function = dijkstra
        algorithm_name = "Dijkstra"
    else:
        raise ValueError("Algorithm must be 'A*' or 'Dijkstra'.")

    start_time = time.perf_counter()
    path, cost, expanded = search_function(graph, start, goal)
    response_ms = (time.perf_counter() - start_time) * 1000

    result = {
        "algorithm": algorithm_name,
        "start": start,
        "destination": destination_service,
        "goal": goal,
        "path": path,
        "distance": cost,
        "expanded_nodes": expanded,
        "response_time_ms": response_ms,
        "valid": is_valid_path(graph, path, goal),
    }
    return result, graph


def print_result(result):
    if result["path"] is None:
        print("No route is available. Please choose another route or check blocked corridors.")
        return

    print(f"Algorithm: {result['algorithm']}")
    print(f"Destination: {result['destination']}")
    print(f"Route: {' -> '.join(result['path'])}")
    print(f"Distance: {result['distance']:.2f} distance units")
    print(f"Segments: {len(result['path']) - 1}")
    print(f"Expanded nodes: {result['expanded_nodes']}")
    print(f"Response time: {result['response_time_ms']:.3f} ms")
    print(f"Path valid: {result['valid']}")
    print("\nDirections:")
    for direction in get_directions(result["path"]):
        print(direction)


def draw_route(path=None, blocked_corridors=None):
    """Draw the sample map, blocked corridors, and selected route."""
    graph_for_drawing = nx.Graph()
    graph_for_drawing.add_nodes_from(LOCATIONS.keys())
    graph_for_drawing.add_edges_from(CORRIDORS)

    plt.figure(figsize=(10, 6))
    nx.draw_networkx_nodes(
        graph_for_drawing, LOCATIONS,
        node_size=1700, node_color="lightblue"
    )
    nx.draw_networkx_labels(
        graph_for_drawing, LOCATIONS, font_size=8
    )
    nx.draw_networkx_edges(
        graph_for_drawing, LOCATIONS,
        edgelist=CORRIDORS, width=1.5, edge_color="gray"
    )

    if blocked_corridors:
        nx.draw_networkx_edges(
            graph_for_drawing, LOCATIONS,
            edgelist=list(blocked_corridors),
            edge_color="red", style="dashed", width=3
        )

    if path:
        route_edges = list(zip(path, path[1:]))
        nx.draw_networkx_edges(
            graph_for_drawing, LOCATIONS,
            edgelist=route_edges,
            edge_color="green", width=4
        )

    plt.title("Smart Hospital Emergency Navigation System")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


# --------------------------- INTERACTIVE JUPYTER UI ---------------------------

def launch_interface():
    """Launch dropdown-based interface in Jupyter Notebook."""
    import ipywidgets as widgets
    from IPython.display import display, clear_output

    start_dropdown = widgets.Dropdown(
        options=list(LOCATIONS.keys()), description="Start:"
    )
    service_dropdown = widgets.Dropdown(
        options=list(SERVICES.keys()), description="Destination:"
    )
    corridor_labels = [
        f"{a} <-> {b}" for a, b in CORRIDORS
    ]
    blocked_selector = widgets.SelectMultiple(
        options=corridor_labels,
        rows=7,
        description="Blocked:",
        layout=widgets.Layout(width="550px")
    )
    algorithm_radio = widgets.RadioButtons(
        options=["A*", "Dijkstra"], description="Algorithm:"
    )
    find_button = widgets.Button(
        description="Find Route", button_style="success"
    )
    output = widgets.Output()

    def on_click(_):
        with output:
            clear_output()
            selected_blocked = [
                CORRIDORS[corridor_labels.index(label)]
                for label in blocked_selector.value
            ]

            result, graph = find_route(
                start_dropdown.value,
                service_dropdown.value,
                selected_blocked,
                algorithm_radio.value
            )
            print_result(result)
            draw_route(result["path"], selected_blocked)

    find_button.on_click(on_click)
    display(
        start_dropdown,
        service_dropdown,
        blocked_selector,
        algorithm_radio,
        find_button,
        output
    )


# --------------------------- TESTING ---------------------------

def run_tests():
    """Compare A* and Dijkstra on the same test scenarios."""
    tests = [
        ("Main Entrance", "Emergency Department", []),
        ("Main Entrance", "Laboratory", []),
        ("Reception", "Cardiology", []),
        ("Main Entrance", "Radiology", [("Laboratory", "Radiology")]),
        ("Pharmacy", "Surgery", [("Laboratory", "Surgery")]),
    ]

    passed = 0
    print("TEST RESULTS")
    print("-" * 75)

    for start, service, blocked in tests:
        goal = SERVICES[service]
        graph = build_graph(blocked)

        path_a, cost_a, _ = a_star(graph, start, goal)
        path_d, cost_d, _ = dijkstra(graph, start, goal)

        valid_a = is_valid_path(graph, path_a, goal)
        valid_d = is_valid_path(graph, path_d, goal)

        # Both algorithms must agree on the minimum cost.
        same_cost = (
            path_a is not None and path_d is not None
            and abs(cost_a - cost_d) < 1e-9
        )
        success = valid_a and valid_d and same_cost
        passed += int(success)

        print(
            f"{'PASS' if success else 'FAIL'} | "
            f"{start} -> {service} | "
            f"A*={cost_a:.2f}, Dijkstra={cost_d:.2f} | "
            f"Blocked={blocked}"
        )

    print("-" * 75)
    print(f"Success rate: {passed}/{len(tests)} "
          f"= {passed / len(tests) * 100:.0f}%")
    print("Note: these are sample-map tests, not clinical or live-hospital validation.")


# --------------------------- RUN ---------------------------

if __name__ == "__main__":
    print("Smart Hospital Emergency Navigation System")
    print("Running sample test cases...\n")
    run_tests()

    # In Jupyter Notebook, uncomment the next line to open the interface:
    # launch_interface()
