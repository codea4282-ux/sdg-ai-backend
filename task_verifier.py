# -----------------------------
# TASK RULES (SMART VERSION)
# -----------------------------

PLASTIC_KEYWORDS = [
    "bottle",
    "cup",
    "wine glass",
    "vase",
    "tie"  # added because YOLO sometimes misclassifies bottles as tie
]

TREE_KEYWORDS = [
    "potted plant",
    "tree"
]

EMISSION_KEYWORDS = [
    "car",
    "truck",
    "bus"
]


def verify_task(task_type, detected_objects):

    detected_set = set(detected_objects)

    # -----------------------------
    # COLLECT PLASTIC
    # -----------------------------
    if task_type == "collect_plastic":

        plastic_detected = any(obj in PLASTIC_KEYWORDS for obj in detected_set)

        return {
            "task_completed": plastic_detected,
            "points_awarded": 50 if plastic_detected else 0
        }

    # -----------------------------
    # PLANT TREE
    # -----------------------------
    if task_type == "plant_tree":

        tree_detected = any(obj in TREE_KEYWORDS for obj in detected_set)

        return {
            "task_completed": tree_detected,
            "points_awarded": 70 if tree_detected else 0
        }

    # -----------------------------
    # REDUCE EMISSIONS
    # -----------------------------
    if task_type == "reduce_emissions":

        vehicle_detected = any(obj in EMISSION_KEYWORDS for obj in detected_set)

        return {
            "task_completed": vehicle_detected,
            "points_awarded": 40 if vehicle_detected else 0
        }

    # -----------------------------
    # UNKNOWN TASK
    # -----------------------------
    return {
        "task_completed": False,
        "points_awarded": 0,
        "message": "Unknown task"
    }
