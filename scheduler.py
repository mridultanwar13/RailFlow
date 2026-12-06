from datetime import datetime, timedelta

class TrainScheduler:
    """
    Handles the core logic for scheduling, conflict detection,
    and re-optimization of train timetables.
    """
    def __init__(self, timetable_data):
        """
        Initializes the scheduler with train data.

        Args:
            timetable_data (list): A list of dictionaries, where each dictionary
                                   represents a train's schedule.
        """
        self.timetable = self._parse_datetimes(timetable_data)
        self.platforms = self._get_available_platforms()
        self.conflicts = []

    def _parse_datetimes(self, timetable):
        """Converts string times to datetime objects for easier comparison."""
        for train in timetable:
            train['arrival'] = datetime.fromisoformat(train['arrival'])
            train['departure'] = datetime.fromisoformat(train['departure'])
        return timetable

    def _get_available_platforms(self):
        """Gets a set of unique platform numbers from the timetable."""
        return set(train['platform'] for train in self.timetable)

    def find_conflicts(self):
        """
        Detects scheduling conflicts on platforms. A conflict occurs if two
        trains are assigned to the same platform with overlapping times.
        """
        self.conflicts = []
        # Sort trains by arrival time to check them chronologically
        sorted_timetable = sorted(self.timetable, key=lambda x: x['arrival'])
        
        for i in range(len(sorted_timetable)):
            for j in range(i + 1, len(sorted_timetable)):
                train1 = sorted_timetable[i]
                train2 = sorted_timetable[j]

                # Check for conflict only if trains are on the same platform
                if train1['platform'] == train2['platform']:
                    # A conflict exists if train2 arrives before train1 departs
                    if train2['arrival'] < train1['departure']:
                        self.conflicts.append((train1, train2))
                        
        return self.conflicts

    def resolve_conflicts_by_priority(self):
        """
        Resolves detected conflicts based on train priority.
        The lower priority train is delayed.
        """
        print("Attempting to resolve conflicts...")
        self.find_conflicts()
        
        if not self.conflicts:
            print("No conflicts found.")
            return self.timetable

        for train1, train2 in self.conflicts:
            # Determine which train has lower priority (higher number means lower priority)
            lower_priority_train = train1 if train1['priority'] > train2['priority'] else train2
            higher_priority_train = train2 if lower_priority_train == train1 else train1

            print(f"Conflict found between {higher_priority_train['train_id']} and {lower_priority_train['train_id']} on platform {higher_priority_train['platform']}.")
            
            # Delay the lower priority train
            delay_minutes = (higher_priority_train['departure'] - lower_priority_train['arrival']).total_seconds() / 60
            # Add a 5-minute buffer for safety and operations
            total_delay = timedelta(minutes=delay_minutes + 5)

            # Update the times for the delayed train
            lower_priority_train['arrival'] += total_delay
            lower_priority_train['departure'] += total_delay
            lower_priority_train['status'] = f"Delayed by {int(total_delay.total_seconds()/60)} mins"

            print(f"Resolved: Delayed train {lower_priority_train['train_id']}. New arrival: {lower_priority_train['arrival']}")

        # Recursively call until no conflicts are left
        return self.resolve_conflicts_by_priority()


    def handle_disruption(self, unavailable_platform):
        """
        Re-optimizes the schedule in case of a disruption (e.g., a platform becoming unavailable).
        Tries to move affected trains to other platforms or delays them.
        """
        print(f"Disruption: Platform {unavailable_platform} is now unavailable.")
        affected_trains = [t for t in self.timetable if t['platform'] == unavailable_platform]
        
        for train_to_move in affected_trains:
            moved = False
            # Try to find an empty slot on another platform
            for platform in self.platforms:
                if platform != unavailable_platform:
                    is_slot_free = True
                    for other_train in self.timetable:
                        if other_train['platform'] == platform:
                            # Check for time overlap
                            if max(train_to_move['arrival'], other_train['arrival']) < min(train_to_move['departure'], other_train['departure']):
                                is_slot_free = False
                                break
                    if is_slot_free:
                        print(f"Moving train {train_to_move['train_id']} to platform {platform}.")
                        train_to_move['platform'] = platform
                        train_to_move['status'] = f"Rerouted to P{platform}"
                        moved = True
                        break
            
            if not moved:
                # If no free platform is found, delay the train (simple delay for this prototype)
                delay = timedelta(minutes=30)
                train_to_move['arrival'] += delay
                train_to_move['departure'] += delay
                train_to_move['status'] = f"Delayed by 30 mins due to no free platform"
                print(f"Could not find a free platform for {train_to_move['train_id']}. Delaying.")

        # After handling disruptions, re-resolve any new conflicts
        return self.resolve_conflicts_by_priority()
