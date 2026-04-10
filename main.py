"""
Red-Black Tree Implementation
CSE227: Data Structures II - Assignment 3
Alexandria University - Spring 2026
"""

# ─────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────
RED   = True
BLACK = False


# ─────────────────────────────────────────────
#  Node
# ─────────────────────────────────────────────
class Node:
    def __init__(self, data):
        self.data   = data
        self.color  = RED          # New nodes are always red
        self.left   = None
        self.right  = None
        self.parent = None

    def __repr__(self):
        color = "RED" if self.color == RED else "BLACK"
        return f"Node({self.data}, {color})"


# ─────────────────────────────────────────────
#  Red-Black Tree
# ─────────────────────────────────────────────
class RedBlackTree:

    def __init__(self):
        # Sentinel NIL node (Black)
        self.NIL        = Node(None)
        self.NIL.color  = BLACK
        self.NIL.left   = None
        self.NIL.right  = None
        self.root       = self.NIL
        self._size      = 0

    # ── Rotations ────────────────────────────

    def _left_rotate(self, x: Node):
        """Rotate left around node x."""
        y         = x.right
        x.right   = y.left

        if y.left != self.NIL:
            y.left.parent = x

        y.parent = x.parent

        if x.parent is None:
            self.root = y
        elif x == x.parent.left:
            x.parent.left  = y
        else:
            x.parent.right = y

        y.left   = x
        x.parent = y

    def _right_rotate(self, y: Node):
        """Rotate right around node y."""
        x         = y.left
        y.left    = x.right

        if x.right != self.NIL:
            x.right.parent = y

        x.parent = y.parent

        if y.parent is None:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left  = x

        x.right  = y
        y.parent = x

    # ── Insertion ────────────────────────────

    def insert(self, data) -> bool:
        """
        Insert data into the tree.
        Returns True if inserted, False if duplicate.
        """
        new_node         = Node(data)
        new_node.left    = self.NIL
        new_node.right   = self.NIL
        new_node.parent  = None

        parent  = None
        current = self.root

        while current != self.NIL:
            parent = current
            if data < current.data:
                current = current.left
            elif data > current.data:
                current = current.right
            else:
                return False   # Duplicate

        new_node.parent = parent

        if parent is None:
            self.root = new_node
        elif data < parent.data:
            parent.left  = new_node
        else:
            parent.right = new_node

        self._size += 1

        # A lone root just becomes black
        if new_node.parent is None:
            new_node.color = BLACK
            return True

        # Grandparent must exist for a violation
        if new_node.parent.parent is None:
            return True

        self._fix_insert(new_node)
        return True

    def _fix_insert(self, z: Node):
        """Restore Red-Black properties after insertion."""
        while z.parent and z.parent.color == RED:
            if z.parent == z.parent.parent.left:
                uncle = z.parent.parent.right

                # Case 1 – Uncle is red (recolor)
                if uncle.color == RED:
                    z.parent.color         = BLACK
                    uncle.color            = BLACK
                    z.parent.parent.color  = RED
                    z = z.parent.parent

                else:
                    # Case 2 – z is a right child (left-rotate to case 3)
                    if z == z.parent.right:
                        z = z.parent
                        self._left_rotate(z)

                    # Case 3 – z is a left child (recolor + right-rotate)
                    z.parent.color        = BLACK
                    z.parent.parent.color = RED
                    self._right_rotate(z.parent.parent)
            else:
                uncle = z.parent.parent.left

                # Case 1 (mirror)
                if uncle.color == RED:
                    z.parent.color        = BLACK
                    uncle.color           = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent

                else:
                    # Case 2 (mirror)
                    if z == z.parent.left:
                        z = z.parent
                        self._right_rotate(z)

                    # Case 3 (mirror)
                    z.parent.color        = BLACK
                    z.parent.parent.color = RED
                    self._left_rotate(z.parent.parent)

            if z == self.root:
                break

        self.root.color = BLACK

    # ── Search ───────────────────────────────

    def search(self, data) -> bool:
        """Return True if data exists in the tree."""
        return self._search_node(self.root, data) != self.NIL

    def _search_node(self, node: Node, data) -> Node:
        if node == self.NIL or data == node.data:
            return node
        if data < node.data:
            return self._search_node(node.left, data)
        return self._search_node(node.right, data)

    # ── Tree Height ──────────────────────────

    def get_height(self) -> int:
        """
        Height = longest path (number of edges) from root to a leaf.
        Returns -1 for an empty tree.
        """
        return self._height(self.root)

    def _height(self, node: Node) -> int:
        if node == self.NIL:
            return -1
        return 1 + max(self._height(node.left), self._height(node.right))

    # ── Black Height ─────────────────────────

    def get_black_height(self) -> int:
        """
        Black-height = number of BLACK nodes on any path from root to a leaf
        (not counting the root itself, counting NIL as black per convention).
        Returns 0 for an empty tree.
        """
        count = 0
        node  = self.root
        while node != self.NIL:
            if node.color == BLACK:
                count += 1
            node = node.left
        return count

    # ── Tree Size ────────────────────────────

    def get_size(self) -> int:
        """Return the number of nodes in the tree."""
        return self._size

    # ── Pretty Print (bonus) ─────────────────

    def print_tree(self, node=None, indent="", last=True):
        """Visual in-console tree for debugging."""
        if node is None:
            node = self.root
        if node != self.NIL:
            print(indent, "`- " if last else "|- ", sep="", end="")
            color = "R" if node.color == RED else "B"
            print(f"[{node.data}:{color}]")
            indent += "   " if last else "|  "
            self.print_tree(node.left,  indent, False)
            self.print_tree(node.right, indent, True)


# ─────────────────────────────────────────────
#  English Dictionary Application
# ─────────────────────────────────────────────

DICT_FILE = "dictionary.txt"


def load_dictionary(rbt: RedBlackTree, filename: str):
    """Load words from file into the RBT."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                word = line.strip().lower()
                if word:
                    rbt.insert(word)
        print(f"[INFO] Dictionary loaded from '{filename}'.")
        print(f"       Size={rbt.get_size()}  |  "
              f"Height={rbt.get_height()}  |  "
              f"Black-Height={rbt.get_black_height()}")
    except FileNotFoundError:
        print(f"[INFO] '{filename}' not found – starting with an empty dictionary.")


def save_dictionary(rbt: RedBlackTree, filename: str):
    """Write all words (in-order) back to the dictionary file."""
    words = []
    _inorder(rbt.root, rbt.NIL, words)
    with open(filename, "w", encoding="utf-8") as f:
        for w in words:
            f.write(w + "\n")


def _inorder(node: Node, nil: Node, result: list):
    if node != nil:
        _inorder(node.left,  nil, result)
        result.append(node.data)
        _inorder(node.right, nil, result)


def insert_word(rbt: RedBlackTree, word: str, filename: str):
    word = word.strip().lower()
    if not word:
        print("ERROR: Empty word.")
        return

    inserted = rbt.insert(word)
    if inserted:
        save_dictionary(rbt, filename)
        print(f"[OK] '{word}' inserted successfully.")
        print(f"     Size={rbt.get_size()}  |  "
              f"Height={rbt.get_height()}  |  "
              f"Black-Height={rbt.get_black_height()}")
    else:
        print(f"ERROR: Word already in the dictionary!")


def lookup_word(rbt: RedBlackTree, word: str):
    word = word.strip().lower()
    if rbt.search(word):
        print("YES")
    else:
        print("NO")


# ─────────────────────────────────────────────
#  Main Menu
# ─────────────────────────────────────────────

def print_menu():
    print("\n╔══════════════════════════════════╗")
    print("║   English Dictionary (RB-Tree)   ║")
    print("╠══════════════════════════════════╣")
    print("║  1. Load Dictionary              ║")
    print("║  2. Insert Word                  ║")
    print("║  3. Look-up a Word               ║")
    print("║  4. Print Tree Stats             ║")
    print("║  5. Exit                         ║")
    print("╚══════════════════════════════════╝")


def main():
    rbt = RedBlackTree()

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            fname = input(f"Enter filename (default: {DICT_FILE}): ").strip()
            if not fname:
                fname = DICT_FILE
            load_dictionary(rbt, fname)

        elif choice == "2":
            word = input("Enter word to insert: ")
            fname = input(f"Dictionary file to update (default: {DICT_FILE}): ").strip()
            if not fname:
                fname = DICT_FILE
            insert_word(rbt, word, fname)

        elif choice == "3":
            word = input("Enter word to look up: ")
            lookup_word(rbt, word)

        elif choice == "4":
            print(f"\n  Size         : {rbt.get_size()}")
            print(f"  Tree Height  : {rbt.get_height()}")
            print(f"  Black Height : {rbt.get_black_height()}")

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()