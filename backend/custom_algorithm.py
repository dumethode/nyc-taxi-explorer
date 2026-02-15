class CustomSorter:

    def __init__(self):
        self.comparisons = 0
        self.swaps = 0

    def partition(self, data, low, high, key_func):

        pivot = data[high]
        pivot_value = key_func(pivot)

        i = low - 1

        for j in range(low, high):
            self.comparisons += 1

            if key_func(data[j]) <= pivot_value:
                i += 1
                data[i], data[j] = data[j], data[i]
                self.swaps += 1

        data[i + 1], data[high] = data[high], data[i + 1]
        self.swaps += 1

        return i + 1

    def quicksort_recursive(self, data, low, high, key_func):

        if low < high:
            pi = self.partition(data, low, high, key_func)

            self.quicksort_recursive(data, low, pi - 1, key_func)
            self.quicksort_recursive(data, pi + 1, high, key_func)

    def sort(self, data, key=None, reverse=False):

        if len(data) == 0:
            return data

        data_copy = [item for item in data]

        if key is None:
            def key_func(x): return x
        else:
            key_func = key

        self.comparisons = 0
        self.swaps = 0

        self.quicksort_recursive(data_copy, 0, len(data_copy) - 1, key_func)

        if reverse:
            reversed_data = []
            for i in range(len(data_copy) - 1, -1, -1):
                reversed_data.append(data_copy[i])
            data_copy = reversed_data

        return data_copy

    def get_statistics(self):
        return {
            'comparisons': self.comparisons,
            'swaps': self.swaps
        }


class TripRanker:

    def __init__(self):
        self.sorter = CustomSorter()

    def rank_by_fare(self, trips, limit=None, ascending=True):

        print(f"Ranking {len(trips)} trips by fare amount...")

        sorted_trips = self.sorter.sort(
            trips,
            key=lambda trip: trip.get('total_amount', 0),
            reverse=not ascending
        )

        stats = self.sorter.get_statistics()
        print(
            f"Sorting completed: {stats['comparisons']} comparisons, {stats['swaps']} swaps")

        if limit:
            sorted_trips = sorted_trips[:limit]

        return sorted_trips

    def rank_by_distance(self, trips, limit=None, ascending=True):

        print(f"Ranking {len(trips)} trips by distance...")

        sorted_trips = self.sorter.sort(
            trips,
            key=lambda trip: trip.get('trip_distance', 0),
            reverse=not ascending
        )

        stats = self.sorter.get_statistics()
        print(
            f"Sorting completed: {stats['comparisons']} comparisons, {stats['swaps']} swaps")

        if limit:
            sorted_trips = sorted_trips[:limit]

        return sorted_trips

    def rank_by_duration(self, trips, limit=None, ascending=True):

        print(f"Ranking {len(trips)} trips by duration...")

        sorted_trips = self.sorter.sort(
            trips,
            key=lambda trip: trip.get('trip_duration_minutes', 0),
            reverse=not ascending
        )

        stats = self.sorter.get_statistics()
        print(
            f"Sorting completed: {stats['comparisons']} comparisons, {stats['swaps']} swaps")

        if limit:
            sorted_trips = sorted_trips[:limit]

        return sorted_trips

    def rank_by_tip_percentage(self, trips, limit=None, ascending=True):

        print(f"Ranking {len(trips)} trips by tip percentage...")

        sorted_trips = self.sorter.sort(
            trips,
            key=lambda trip: trip.get('tip_percentage', 0),
            reverse=not ascending
        )

        stats = self.sorter.get_statistics()
        print(
            f"Sorting completed: {stats['comparisons']} comparisons, {stats['swaps']} swaps")

        if limit:
            sorted_trips = sorted_trips[:limit]

        return sorted_trips


if __name__ == "__main__":

    print("CUSTOM QUICKSORT ALGORITHM TEST")
    print("=" * 80)

    sample_trips = [
        {'id': 1, 'total_amount': 25.50, 'trip_distance': 5.2,
            'trip_duration_minutes': 15},
        {'id': 2, 'total_amount': 12.30,
            'trip_distance': 2.1, 'trip_duration_minutes': 8},
        {'id': 3, 'total_amount': 45.00, 'trip_distance': 12.5,
            'trip_duration_minutes': 35},
        {'id': 4, 'total_amount': 8.50, 'trip_distance': 1.2,
            'trip_duration_minutes': 5},
        {'id': 5, 'total_amount': 67.80, 'trip_distance': 18.3,
            'trip_duration_minutes': 42},
    ]

    ranker = TripRanker()

    print("\n1. Ranking by fare (highest first):")
    by_fare = ranker.rank_by_fare(sample_trips, ascending=False)
    for i, trip in enumerate(by_fare, 1):
        print(f"   {i}. Trip {trip['id']}: ${trip['total_amount']}")

    print("\n2. Ranking by distance (longest first):")
    by_distance = ranker.rank_by_distance(sample_trips, ascending=False)
    for i, trip in enumerate(by_distance, 1):
        print(f"   {i}. Trip {trip['id']}: {trip['trip_distance']} miles")

    print("\n3. Ranking by duration (longest first):")
    by_duration = ranker.rank_by_duration(sample_trips, ascending=False)
    for i, trip in enumerate(by_duration, 1):
        print(
            f"   {i}. Trip {trip['id']}: {trip['trip_duration_minutes']} minutes")

    print("\n" + "=" * 80)
    print("ALGORITHM ANALYSIS")
    print("=" * 80)
    print("\nAlgorithm: QuickSort")
    print("Time Complexity:")
    print("  - Best Case: O(n log n)")
    print("  - Average Case: O(n log n)")
    print("  - Worst Case: O(n²)")
    print("\nSpace Complexity:")
    print("  - O(log n) for recursion stack")
    print("\nWhy QuickSort?")
    print("  - Efficient for large datasets")
    print("  - In-place sorting (low memory usage)")
    print("  - Good average case performance")
    print("  - Works well with our taxi trip data")
