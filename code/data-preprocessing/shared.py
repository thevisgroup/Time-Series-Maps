from typing import Optional

dataset_number = 1
dataset_frontend = f"../frontend/public/dataset/{dataset_number}"
dataset = f"../../data/dataset_{dataset_number}.csv"


full_points = 4
half_points = 2
quarter_points = 1


class SingleDataPoint:
    def __init__(self, time: str, reading: float):
        self.time = time
        self.reading = reading


class Child:
    def __init__(self, name: str, data: list[SingleDataPoint]):
        self.name = name
        self.data = data

    def add_data(self, child):
        self.data.append(child)
        self.size = len(self.data)
        self.point = self.get_point()
        self.normalized_point = self.point / (self.size * full_points)

    def get_point(self):
        total_points = 0

        for point in self.data:
            reading = point.reading
            if reading >= 400 or reading < 50:
                total_points += full_points
            elif reading >= 250 or reading < 60:
                total_points += half_points
            elif reading >= 180 or reading < 70:
                total_points += quarter_points

        return total_points


class Parent:
    def __init__(self, name: str, children: list[Child], x: int, y: int):
        self.name = name
        self.children = children
        self.size = len(self.children)
        self.normalized_point: float = 0
        self.x = x
        self.y = y

    def add_child(self, child):
        self.children.append(child)
        self.size = len(self.children)


class Treemap:
    def __init__(self, name: str):
        self.name = name
        self.children = []

    def add_child_treemap(self, child):
        self.children.append(child)


def find_parent_by_name(parents: list[Parent], name: str) -> Optional[Parent]:
    for parent in parents:
        if parent.name == name:
            return parent
    return None


def get_parent_name(x: int, y: int):
    return str(x) + str(y)


# def export_treemap_child(
#     name: str, x_bands_len: int, y_bands_len: int, patterns: list[Pattern]
# ):
# flake8: noqa
def export_treemap_child(x_bands_len: int, y_bands_len: int, patterns) -> list[Parent]:
    parents: list[Parent] = []

    for x in range(x_bands_len):
        for y in range(y_bands_len):
            parents.append(Parent(f"Group {get_parent_name(x,y)}", [], x, y))

    for pattern in patterns:
        parent = find_parent_by_name(
            parents, f"Group {get_parent_name(pattern.matrix.x,pattern.matrix.y)}"
        )
        child = Child("", [])

        # add data points to each child
        for record in pattern.df.to_dict("records"):
            child.add_data(SingleDataPoint(record["time"], record["glucoseReading"]))

        if parent is not None:
            child.name = f"Event {parent.size}"
            parent.add_child(child)

    parents = [p for p in parents if p.size > 0]

    for parent in parents:
        child_points = [child.normalized_point for child in parent.children]
        avg_point = sum(child_points) / len(child_points)
        parent.normalized_point = avg_point

    return parents


def classify_reading(reading, max_reading=None):
    """
    Classifies glucose readings based on the provided values.

    Parameters:
    reading (int): Glucose reading.
    max_reading (int, optional): Maximum glucose reading for classification. Defaults to None.

    Returns:
    str: The category of the glucose readings.
    """
    if max_reading is not None:
        if max_reading >= 400 or reading >= 400:
            return "dangerously_high"
        if max_reading >= 250 or reading >= 250:
            return "very_high"
        if max_reading >= 180 or reading >= 180:
            return "high"
        if max_reading < 50 or reading < 50:
            return "dangerously_low"
        if max_reading < 60 or reading < 60:
            return "very_low"
        if max_reading < 70 or reading < 70:
            return "low"
    else:
        if reading >= 400:
            return "dangerously_high"
        if reading >= 250:
            return "very_high"
        if reading >= 180:
            return "high"
        if reading < 50:
            return "dangerously_low"
        if reading < 60:
            return "very_low"
        if reading < 70:
            return "low"

    return "in_range"
