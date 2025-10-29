import csv

# ---------------------------
# Custom Exceptions
# ---------------------------

class RoomNotFoundError(Exception):
    pass

class TimeslotAlreadyBookedError(Exception):
    pass

class RoomAlreadyExistsError(Exception):
    pass

# ---------------------------
# Room Class
# ---------------------------

class Room:
    def __init__(self, room_no, building, capacity, booked_hours=None):
        self.room_no = room_no
        self.building = building
        self.capacity = capacity
        self.booked_hours = booked_hours if booked_hours else []

    def book_hour(self, hour):
        if hour in self.booked_hours:
            raise TimeslotAlreadyBookedError(f"Hour {hour} is already booked for room {self.room_no}.")
        self.booked_hours.append(hour)

# ---------------------------
# Booking System Class
# ---------------------------

class BookingSystem:
    def __init__(self):
        self.rooms = {}
        self.load_from_csv()

    def add_room(self, room_no, building, capacity):
        if room_no in self.rooms:
            raise RoomAlreadyExistsError(f"Room {room_no} already exists.")
        self.rooms[room_no] = Room(room_no, building, capacity)
        print(f"✅ Room {room_no} added successfully.")

    def book_room(self, room_no, hour):
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} not found.")
        if hour < 0 or hour > 23:
            raise ValueError("Hour must be between 0 and 23.")
        self.rooms[room_no].book_hour(hour)
        print(f"✅ Room {room_no} booked for hour {hour}.")

    def find_rooms(self, building=None, min_capacity=None, free_hour=None):
        results = []
        for room in self.rooms.values():
            if building and room.building != building:
                continue
            if min_capacity and room.capacity < min_capacity:
                continue
            if free_hour is not None and free_hour in room.booked_hours:
                continue
            results.append(room)

        if results:
            print("\nMatching Rooms:")
            for r in results:
                print(f"{r.room_no} ({r.building}) - Capacity: {r.capacity}, Booked: {r.booked_hours}")
        else:
            print("No rooms match your search criteria.")

    def view_bookings(self, room_no):
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} not found.")
        room = self.rooms[room_no]
        print(f"\nRoom {room.room_no} ({room.building})")
        print(f"Capacity: {room.capacity}")
        print(f"Booked Hours: {room.booked_hours if room.booked_hours else 'None'}")

    def list_rooms(self):
        if not self.rooms:
            print("No rooms available.")
        else:
            print("\nAvailable Rooms:")
            for room in self.rooms.values():
                print(f"Room No: {room.room_no}, Building: {room.building}, Capacity: {room.capacity}, Booked Hours: {room.booked_hours}")

    def save_to_csv(self):
        with open("bookings_final_state.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["room_no", "building", "capacity", "booked_hours"])
            for room in self.rooms.values():
                booked_str = ";".join(map(str, room.booked_hours))
                writer.writerow([room.room_no, room.building, room.capacity, booked_str])
        print("💾 Final state saved to bookings_final_state.csv")

    def load_from_csv(self):
        try:
            with open("bookings_final_state.csv", "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    booked_hours = [int(x) for x in row["booked_hours"].split(";") if x]
                    self.rooms[row["room_no"]] = Room(row["room_no"], row["building"], int(row["capacity"]), booked_hours)
            print("📂 Loaded previous room data successfully.")
        except FileNotFoundError:
            print("No existing booking data found. Starting fresh.")

# ---------------------------
# Command-Line Interface
# ---------------------------

def run_cli():
    system = BookingSystem()

    while True:
        print("\n----- Classroom Booking System -----")
        print("1. Add Room")
        print("2. Book Room")
        print("3. Find Rooms")
        print("4. View Room Bookings")
        print("5. View All Rooms")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                room_no = input("Enter room number (e.g. NAB101): ").strip()
                building = input("Enter building name: ").strip()
                capacity = int(input("Enter room capacity: "))
                system.add_room(room_no, building, capacity)

            elif choice == "2":
                system.list_rooms()
                room_no = input("Enter room number to book: ").strip()
                hour = int(input("Enter hour (0-23): "))
                system.book_room(room_no, hour)

            elif choice == "3":
                building = input("Enter building name (or leave blank): ").strip() or None
                min_capacity = input("Enter minimum capacity (or leave blank): ").strip()
                min_capacity = int(min_capacity) if min_capacity else None
                free_hour = input("Enter free hour to check (or leave blank): ").strip()
                free_hour = int(free_hour) if free_hour else None
                system.find_rooms(building, min_capacity, free_hour)

            elif choice == "4":
                room_no = input("Enter room number: ").strip()
                system.view_bookings(room_no)

            elif choice == "5":
                system.list_rooms()

            elif choice == "6":
                system.save_to_csv()
                print("👋 Exiting system. Goodbye!")
                break

            else:
                print("❌ Invalid choice. Please try again.")

        except (RoomNotFoundError, RoomAlreadyExistsError, TimeslotAlreadyBookedError, ValueError) as e:
            print("⚠️ Error:", e)

# ---------------------------
# Entry Point
# ---------------------------

if __name__ == "__main__":
    run_cli()
