from search import Problem

#  __   __                  ____          _         _   _
#  \ \ / /__  _   _ _ __   / ___|___   __| | ___   | | | | ___ _ __ ___
#   \ V / _ \| | | | '__| | |   / _ \ / _` |/ _ \  | |_| |/ _ \ '__/ _ \
#    | | (_) | |_| | |    | |__| (_) | (_| |  __/  |  _  |  __/ | |  __/
#    |_|\___/ \__,_|_|     \____\___/ \__,_|\___|  |_| |_|\___|_|  \___|
class Sokoban(Problem):
    """
    A Sokoban problem instance for search algorithms.
    Come up with your own representation for the state.
    """

    def __init__(self, board):
        """
        Initializes the Sokoban problem.
        :param board: List of strings, each string represent a row of the game board
        """
        super().__init__(self, board)
        worker = None
        boxes = set()
        goals = set()
        walls = set()

        self.height = len(board)
        self.width = len(board[0])-1

        for r, row in enumerate(board):
            for c, cell in enumerate(board[r]):
                pos = (r, c)
                if cell == 'P':  # Player
                    worker = pos
                elif cell == 'b':  # Box
                    boxes.add(pos)
                elif cell == '.':  # Goal
                    goals.add(pos)
                elif cell == 'B':  # Box on goal
                    boxes.add(pos)
                    goals.add(pos)
                elif cell == '%':  # Wall
                    walls.add(pos)

        # State representation
        self.state = (worker, frozenset(boxes))
        self.static = (frozenset(walls), frozenset(goals))  # Walls and goals don't change

        return
        # Remember to call the parent constructor with initial state
        # super().__init__(...)

    def state_to_grid(self, state):
        worker, boxes = state
        walls, goals = self.static
        grid = []

        for r in range(self.height):
            row = []
            for c in range(self.width):
                pos = (r, c)
                if pos == worker and pos in goals:
                    row.append('+')
                elif pos == worker:
                    row.append('P')
                elif pos in boxes and pos in goals:
                    row.append('B')
                elif pos in boxes:
                    row.append('b')
                elif pos in goals:
                    row.append('.')
                elif pos in walls:
                    row.append('%')
                else:
                    row.append(' ')
            grid.append(''.join(row))

        return grid

    def actions(self, state):
        """Returns the list of valid actions from the current state.
        Actions can be U,D,L,R for Up Down Left Right."""
        if self.dead_end(state):
            return []
        worker,boxes = state
        walls, goals = self.static
        r,c = worker
        actions = ['U', 'D', 'L', 'R']
        available_actions = []
        action_map = {
            'U': (-1, 0),
            'D': (1, 0),
            'L': (0, -1),
            'R': (0, 1),
        }
        for i in range(4):
            #getting the delta values
            dr,dc = action_map[actions[i]]
            new_worker = (r+dr, c+dc)
            if new_worker not in walls and new_worker not in boxes:
                available_actions.append(actions[i])
            elif new_worker in boxes:
                nbr,nbc = new_worker
                new_box = (nbr+dr, nbc+dc)
                if new_box not in walls and new_box not in boxes:
                    available_actions.append(actions[i])
        return available_actions

    def result(self, state, action):
        """Returns the resulting state after applying the action."""
        worker,boxes = state
        r, c = worker
        move_map = {
            'U': (-1, 0),
            'D': (1, 0),
            'L': (0, -1),
            'R': (0, 1),
        }
        dr, dc = move_map[action]
        new_worker = (r + dr, c + dc)
        if new_worker in boxes:
            new_box_pos = (new_worker[0] + dr, new_worker[1] + dc)
            new_boxes = set(boxes)
            new_boxes.remove(new_worker)
            new_boxes.add(new_box_pos)
            return (new_worker, frozenset(new_boxes))
        else:
            return (new_worker, boxes)

    def manhattan(self, pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def is_goal(self, state):
        """Checks if all boxes are on goal positions."""
        _,boxes = state
        _, goals = self.static
        return boxes == goals

    def dead_end(self, state):
        """Checks if any box is 'dead' or stuck in a corner that is not the goal position."""
        _,boxes = state
        walls, goals = self.static

        for box in boxes:
            if box in goals:
                continue
            #DR
            if (box[0]+1,box[1]) in walls and (box[0],box[1]+1) in walls:
                return True
            #TR
            elif (box[0]-1,box[1]) in walls and (box[0],box[1]+1) in walls:
                return True
            #DL
            elif (box[0]+1,box[1]) in walls and (box[0],box[1]-1) in walls:
                return True
            #TL
            elif (box[0]-1,box[1]) in walls and (box[0],box[1]-1) in walls:
                return True
        return False

    def h(self, state):
        """Heuristic function for the problem. This should return a
        non-negative estimate of the cost to reach the goal from the
        given state."""

        #calulates the manhattan distance between the boxes and the nearest goal and adds to it the distance from
        #the player to the nearest box that isn't already in a goal
        player,boxes = state
        _, goals = self.static
        total_distance = 0
        for box in boxes:
            md = []
            for goal in goals:
                md.append(self.manhattan(box, goal))
            total_distance += min(md)
        md = []
        for box in boxes:
            if box in goals:
                continue
            md.append(self.manhattan(box,player))
        if md:
            total_distance += min(md)-1
        return total_distance
