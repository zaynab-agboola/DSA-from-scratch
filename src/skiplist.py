"""Probabilistic skip list with expected O(log n) search, insert and delete.

Each inserted key is promoted to the next level with probability 1/2
(a fair coin toss), so the expected total number of nodes is 2n = O(n)
and the expected number of levels is O(log n).
"""
import random

class Skiplist:
    # --- (b) Inner Class for the Nodes ---
    class Node:
        def __init__(self, key: int, value, level: int):
            self.key = key
            self.value = value
            # Array/list of forward pointers pointing to the next node at each level
            self.forward = [None] * level

    # --- (a) Class Variables ---
    def __init__(self):
        self.max_level = 16  # A practical cap for the maximum number of lists
        self.current_levels = 1  # Tracks the current highest non-empty list level
        
        # Sentinel nodes bounding our search space (replacing -inf and +inf)
        self.head = self.Node(float('-inf'), None, self.max_level)
        self.tail = self.Node(float('inf'), None, self.max_level)
        
        # Initially, point all levels of head directly to tail
        for i in range(self.max_level):
            self.head.forward[i] = self.tail

    # --- Helper: Coin toss to determine node height allocation ---
    def _random_level(self) -> int:
        lvl = 1
        # random.getrandbits(1) returns 0 or 1, simulating a fair coin toss
        while random.getrandbits(1) and lvl < self.max_level:
            lvl += 1
        return lvl

    # --- (c) Minimum and Maximum Key Methods ---
    def min(self):
        """Returns the value with the smallest key, or None if empty."""
        first_node = self.head.forward[0]
        if first_node != self.tail:
            return first_node.value
        return None

    def max(self):
        """Returns the value with the largest key, or None if empty."""
        curr = self.head
        # Traverse from the top level down to find the rightmost element before tail
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i] != self.tail:
                curr = curr.forward[i]
        
        if curr != self.head:
            return curr.value
        return None

    # --- (d) Put, Get, and Remove Methods ---
    def get(self, k: int):
        """Retrieves the value associated with key k, or None if not found."""
        curr = self.head
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i].key < k:
                curr = curr.forward[i]
                
        curr = curr.forward[0]
        if curr.key == k:
            return curr.value
        return None

    def put(self, k: int, v) -> None:
        """Inserts or updates a key-value pair."""
        update = [None] * self.max_level
        curr = self.head
        
        # Traverse to find the insertion position while tracking update vectors
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i].key < k:
                curr = curr.forward[i]
            update[i] = curr
            
        curr = curr.forward[0]

        if curr.key == k:
            curr.value = v  # Key already exists; update its value
        else:
            lvl = self._random_level()
            
            # If the generated level is higher than current tracking, pad the update vector
            if lvl > self.current_levels:
                for i in range(self.current_levels, lvl):
                    update[i] = self.head
                self.current_levels = lvl
            
            # Create the new node and splice it into the forward references
            new_node = self.Node(k, v, lvl)
            for i in range(lvl):
                new_node.forward[i] = update[i].forward[i]
                update[i].forward[i] = new_node

    def remove(self, k: int) -> bool:
        """Removes the key k from the skip list. Returns True if successful."""
        update = [None] * self.max_level
        curr = self.head
        
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i].key < k:
                curr = curr.forward[i]
            update[i] = curr
            
        curr = curr.forward[0]

        if curr.key == k:
            # Shift pointers around the removed node across all affected levels
            for i in range(self.current_levels):
                if update[i].forward[i] == curr:
                    update[i].forward[i] = curr.forward[i]
            
            # Recalculate global maximum operating level if top rows became empty
            while self.current_levels > 1 and self.head.forward[self.current_levels - 1] == self.tail:
                self.current_levels -= 1
            return True
            
        return False  # Key was not present

    # --- (e) Predecessor and Successor Methods (Bonus) ---
    def pred(self, k: int):
        """Returns the value of the largest key strictly smaller than k."""
        curr = self.head
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i].key < k:
                curr = curr.forward[i]
        
        if curr != self.head:
            return curr.value
        return None

    def succ(self, k: int):
        """Returns the value of the smallest key strictly greater than k."""
        curr = self.head
        for i in range(self.current_levels - 1, -1, -1):
            while curr.forward[i].key <= k:
                curr = curr.forward[i]
                
        next_node = curr.forward[0]
        if next_node != self.tail:
            return next_node.value
        return None