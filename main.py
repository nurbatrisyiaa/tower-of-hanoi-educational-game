
import time


# Tower of Hanoi recursive algorithm
def solve_hanoi(n, source, auxiliary, destination):

    if n == 0:
        return []

    moves = []

    moves.extend(
        solve_hanoi(
            n - 1,
            source,
            destination,
            auxiliary
        )
    )

    moves.append((source, destination))

    moves.extend(
        solve_hanoi(
            n - 1,
            auxiliary,
            source,
            destination
        )
    )

    return moves


# Game class
class TowerOfHanoi:

    def __init__(self, disks=3):
        self.reset(disks)

    # Reset game
    def reset(self, disks=3):

        if not isinstance(disks, int) or not 3 <= disks <= 6:
            raise ValueError("Choose between 3 and 6 disks.")

        self.disks = disks

        self.towers = {
            "A": list(range(disks, 0, -1)),
            "B": [],
            "C": []
        }

        self.move_count = 0
        self.move_history = []
        self.start_time = None
        self.end_time = None

    # Minimum number of moves
    def get_minimum_moves(self):

        return 2 ** self.disks - 1

    # Move validation
    def is_valid_move(self, source, destination):

        if source not in self.towers:
            return False

        if destination not in self.towers:
            return False

        if source == destination:
            return False

        if not self.towers[source]:
            return False

        disk = self.towers[source][-1]

        if self.towers[destination]:

            top_disk = self.towers[destination][-1]

            if disk > top_disk:
                return False

        return True

    # Move disk
    def move_disk(self, source, destination):

        if self.is_solved():
            return False

        if not self.is_valid_move(source, destination):
            return False

        if self.start_time is None:
            self.start_time = time.monotonic()

        disk = self.towers[source].pop()

        self.towers[destination].append(disk)

        self.move_count += 1

        self.move_history.append({
            "move": self.move_count,
            "disk": disk,
            "source": source,
            "destination": destination
        })

        if self.is_solved():
            self.end_time = time.monotonic()

        return True

    # Check winning condition
    def is_solved(self):

        return len(self.towers["C"]) == self.disks

    # Calculate elapsed time
    def get_elapsed_time(self):

        if self.start_time is None:
            return 0

        end = self.end_time

        if end is None:
            end = time.monotonic()

        return end - self.start_time

    # Generate automatic solution
    def get_solution(self):

        return solve_hanoi(
            self.disks,
            "A",
            "B",
            "C"
        )

    # Display towers
    def display_towers(self):

        print("\n===== CURRENT TOWERS =====")

        for tower, disks in self.towers.items():

            print(f"Tower {tower}: {disks}")

        print(f"\nMoves: {self.move_count}")

        print(
            f"Minimum Moves: "
            f"{self.get_minimum_moves()}"
        )

        print(
            f"Time: "
            f"{self.get_elapsed_time():.1f} seconds"
        )

    # Display game result
    def display_result(self):

        print("\n===== GAME COMPLETED =====")

        print(f"Total Moves: {self.move_count}")

        print(
            f"Minimum Moves: "
            f"{self.get_minimum_moves()}"
        )

        print(
            f"Time Taken: "
            f"{self.get_elapsed_time():.2f} seconds"
        )

        if self.move_count == self.get_minimum_moves():

            print("Perfect solution!")

        else:

            print("Congratulations! Puzzle solved!")


# Select difficulty
def select_difficulty():

    while True:

        print("\n===== DIFFICULTY LEVEL =====")
        print("1. Easy - 3 disks")
        print("2. Medium - 4 disks")
        print("3. Hard - 5 disks")
        print("4. Expert - 6 disks")

        choice = input("Select difficulty: ").strip()

        levels = {
            "1": 3,
            "2": 4,
            "3": 5,
            "4": 6
        }

        if choice in levels:
            return levels[choice]

        print("Invalid choice!")


# Manual game
def manual_game():

    disks = select_difficulty()
    game = TowerOfHanoi(disks)

    while not game.is_solved():

        game.display_towers()

        print("\nMove a disk between towers.")
        print("Enter Q to return to the menu.")

        source = input(
            "Move from tower (A/B/C): "
        ).strip().upper()

        if source == "Q":
            return

        destination = input(
            "Move to tower (A/B/C): "
        ).strip().upper()

        if destination == "Q":
            return

        if game.move_disk(source, destination):

            print("Move successful!")

        else:

            print("Invalid move! Try again.")

    game.display_towers()
    game.display_result()


# Automatic solver
def automatic_solver():

    disks = select_difficulty()
    game = TowerOfHanoi(disks)

    solution = game.get_solution()

    print("\n===== AUTOMATIC SOLVER =====")

    print(
        f"Solving puzzle with "
        f"{disks} disks..."
    )

    print(
        f"Minimum moves required: "
        f"{len(solution)}"
    )

    game.display_towers()

    for source, destination in solution:

        disk = game.towers[source][-1]

        game.move_disk(source, destination)

        print(
            f"\nMove {game.move_count}: "
            f"Disk {disk} from "
            f"{source} to {destination}"
        )

        game.display_towers()

        time.sleep(0.3)

    game.display_result()


# Display game rules
def show_rules():

    print("\n===== GAME RULES =====")

    print("1. Move one disk at a time.")

    print("2. Only move the top disk.")

    print(
        "3. Never place a larger disk "
        "on a smaller disk."
    )

    print(
        "4. Move all disks from "
        "Tower A to Tower C."
    )

    print("\nMinimum Moves Formula: 2^n - 1")


# Main terminal application
def main():

    while True:

        print("\n===== TOWER OF HANOI =====")
        print("1. Play Game")
        print("2. Automatic Solver")
        print("3. Game Rules")
        print("4. Exit")

        choice = input(
            "Enter choice: "
        ).strip()

        if choice == "1":

            manual_game()

        elif choice == "2":

            automatic_solver()

        elif choice == "3":

            show_rules()

        elif choice == "4":

            print("Thank you for playing!")
            break

        else:

            print("Invalid choice!")


# Prevent terminal menu from running
# when imported into gui.py
if __name__ == "__main__":
    main()

