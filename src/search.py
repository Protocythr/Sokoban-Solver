from utils import memoize, PriorityQueue

def astar_search(problem, h=None):
    """A* search is best-first graph search with f(n) = g(n) + h(n).
    You need to specify the h function when you call astar_search, or
    else in your Problem subclass."""

    #  __   __                  ____          _         _   _
    #  \ \ / /__  _   _ _ __   / ___|___   __| | ___   | | | | ___ _ __ ___
    #   \ V / _ \| | | | '__| | |   / _ \ / _` |/ _ \  | |_| |/ _ \ '__/ _ \
    #    | | (_) | |_| | |    | |__| (_) | (_| |  __/  |  _  |  __/ | |  __/
    #    |_|\___/ \__,_|_|     \____\___/ \__,_|\___|  |_| |_|\___|_|  \___|

    h = memoize(h or problem.h)
    # Be sure to read about hints in the IP 1 description.

    start = Node(problem.state)
    queue = PriorityQueue(
        id_of=lambda x: x[1].state
    )
    queue.put((h(start.state), start))
    added = set()
    best_cost = None
    best_cost_node = None
    node_expanded_counter = 0
    while queue.__len__() > 0:
        _, node = queue.pop()
        state = node.state
        if best_cost is not None:
            if (node.path_cost + h(state)) > best_cost:
                continue
        if problem.is_goal(state):
            if best_cost is None or best_cost > node.path_cost:
                best_cost = node.path_cost
                best_cost_node = node
        else:
            for action in problem.actions(state):
                new_node = node.child_node(problem, action)
                if best_cost is not None:
                    if (new_node.path_cost + h(new_node.state)) > best_cost:
                        continue
                if new_node.__hash__() in added:
                    continue
                else:
                    queue.put((new_node.path_cost + h(new_node.state), new_node))
                    added.add(new_node.__hash__())
                    node_expanded_counter += 1
    print(str(node_expanded_counter)+" nodes expanded.")
    if best_cost_node is not None:
        return best_cost_node
    return None

def ucs_heuristic(problem, state):
    if problem.is_goal(state):
        return 0
    else:
        return 1

def ucs_search(problem):
    """Uniform Cost Search (UCS) is a search algorithm that expands the least
    cost node in the search tree. It is a special case of A* search, so try to
    reuse the astar_search function."""

    #  __   __                  ____          _         _   _
    #  \ \ / /__  _   _ _ __   / ___|___   __| | ___   | | | | ___ _ __ ___
    #   \ V / _ \| | | | '__| | |   / _ \ / _` |/ _ \  | |_| |/ _ \ '__/ _ \
    #    | | (_) | |_| | |    | |__| (_) | (_| |  __/  |  _  |  __/ | |  __/
    #    |_|\___/ \__,_|_|     \____\___/ \__,_|\___|  |_| |_|\___|_|  \___|

    start = Node(problem.state)
    queue = PriorityQueue(
        id_of=lambda x: x[1].state
    )
    queue.put((ucs_heuristic(problem,start.state), start))
    added = set()
    node_expanded_counter = 0
    best_cost = None
    best_cost_node = None
    while queue.__len__() > 0:
        _, node = queue.pop()
        state = node.state
        if best_cost is not None:
            if (node.path_cost + ucs_heuristic(problem,state)) > best_cost:
                continue
        if problem.is_goal(state):
            if best_cost is None or best_cost > node.path_cost:
                best_cost = node.path_cost
                best_cost_node = node
        else:
            for action in problem.actions(state):
                new_node = node.child_node(problem, action)
                if best_cost is not None:
                    if (new_node.path_cost + ucs_heuristic(problem,new_node.state)) > best_cost:
                        continue
                if new_node.__hash__() in added:
                    continue
                else:
                    queue.put((new_node.path_cost + ucs_heuristic(problem,new_node.state), new_node))
                    added.add(new_node.__hash__())
                    node_expanded_counter += 1
    print(str(node_expanded_counter) + " nodes expanded.")
    if best_cost_node is not None:
        return best_cost_node
    return None

class Problem:
    """The abstract class for a formal problem. You should subclass
    this and implement the methods actions and result, and possibly
    __init__, goal_test, and path_cost. Then you will create instances
    of your subclass and solve them with the various search functions."""

    def __init__(self, initial, goal=None):
        """The constructor specifies the initial state, and possibly a goal
        state, if there is a unique goal. Your subclass's constructor can add
        other arguments."""
        self.initial = initial
        self.goal = goal

    def actions(self, state):
        """Return the actions that can be executed in the given
        state. The result would typically be a list, but if there are
        many actions, consider yielding them one at a time in an
        iterator, rather than building them all at once."""
        raise NotImplementedError

    def result(self, state, action):
        """Return the state that results from executing the given
        action in the given state. The action must be one of
        self.actions(state)."""
        raise NotImplementedError

    def is_goal(self, state):
        """Return True if the state is a goal. The default method compares the
        state to self.goal or checks for state in self.goal if it is a
        list, as specified in the constructor. Override this method if
        checking against a single self.goal is not enough."""
        raise NotImplementedError

    def path_cost(self, c, state1, action, state2):
        """Return the cost of a solution path that arrives at state2 from
        state1 via action, assuming cost c to get up to state1. If the problem
        is such that the path doesn't matter, this function will only look at
        state2. If the path does matter, it will consider c and maybe state1
        and action. The default method costs 1 for every step in the path."""
        return c + 1

    def h(self, state):
        """Heuristic function for the problem. This should return a
        non-negative estimate of the cost to reach the goal from the
        given state."""
        raise NotImplementedError


# ______________________________________________________________________________


class Node:
    """A node in a search tree. Contains a pointer to the parent (the node
    that this is a successor of) and to the actual state for this node. Note
    that if a state is arrived at by two paths, then there are two nodes with
    the same state. Also includes the action that got us to this state, and
    the total path_cost (also known as g) to reach the node. Other functions
    may add an f and h value; see best_first_graph_search and astar_search for
    an explanation of how the f and h values are handled. You will not need to
    subclass this class."""

    def __init__(self, state, parent=None, action=None, path_cost=0):
        """Create a search tree Node, derived from a parent by an action."""
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost
        self.depth = 0
        if parent:
            self.depth = parent.depth + 1

    def __repr__(self):
        return "<Node {}>".format(self.state)

    def __lt__(self, node):
        return self.state.h(self.state) < node.state.h(node.state)

    def expand(self, problem):
        """List the nodes reachable in one step from this node."""
        return [
            self.child_node(problem, action) for action in problem.actions(self.state)
        ]

    def child_node(self, problem, action):
        """[Figure 3.10]"""
        next_state = problem.result(self.state, action)
        next_node = Node(
            next_state,
            self,
            action,
            problem.path_cost(self.path_cost, self.state, action, next_state),
        )
        return next_node

    def solution(self):
        """Return the sequence of actions to go from the root to this node."""
        return [node.action for node in self.path()[1:]]

    def path(self):
        """Return a list of nodes forming the path from the root to this node."""
        node, path_back = self, []
        while node:
            path_back.append(node)
            node = node.parent
        return list(reversed(path_back))

    # We want for a queue of nodes in breadth_first_graph_search or
    # astar_search to have no duplicated states, so we treat nodes
    # with the same state as equal. [Problem: this may not be what you
    # want in other contexts.]

    def __eq__(self, other):
        return isinstance(other, Node) and self.state == other.state

    def __hash__(self):
        # We use the hash value of the state
        # stored in the node instead of the node
        # object itself to quickly search a node
        # with the same state in a Hash Table
        return hash(self.state)
