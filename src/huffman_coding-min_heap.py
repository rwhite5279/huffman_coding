#!/usr/bin/env python3
"""
huffman_coding-min_heap.py
Demonstrates the use of Huffman Coding to compress and extract data.

Huffman coding takes a set of data--text in the example here--and encodes it
by doing a frequency analysis of the values in the data. Based on these
frequencies, data is placed into a binary tree, with more common values
placed closer to the root of the tree, and less common values farther down.
Each value is a leaf in the tree, and access to each leaf is given by
traversing down the tree--0 to the left child, 1 to the right child.

See the explanations below for further information.

Based in part on information found at 
    https://www.w3schools.com/dsa/dsa_ref_huffman_coding.php
... as well as this information from ChatGPT:

    Here's the key idea:
    Huffman coding is a greedy algorithm that always combines the two lowest-frequency 
    nodes at each step. So, it uses a MinHeap, where the lowest value (least frequent) 
    is at the top.
    
    At each step:
    1. Remove the two smallest nodes from the heap.
    2. Combine them into a new internal node whose value is the sum of the two.
    3. Insert the new node back into the heap.
    4. Repeat until there's only one node left — the root of the Huffman tree.

In development, the challenge for me was realizing that there are *two* trees in
the algorithm: an initial BinaryHeap (of nodes/trees) that is used as a utility to 
assemble a second BinaryTree (of key-value pairs) which is what is used to create 
the final Huffman table... and it's *that* table that is used to encode and decode 
data into binary.

This project has been sitting in my to-do queue for 363 days. Go me!

"""

__author__ = "Richard White"
__version__ = "2026-04-28"

import operator # used to sort dictionary of frequencies
# from binary_tree_class import BinaryHeap
import sys

class BinaryTree():
    """The BinaryTree class implements the Binary Tree Abstract 
    Data Type as a series of Binary Trees each with a key, a value, 
    and pointers to a left child, a right child, and a parent.
    """
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left_child = None
        self.right_child = None

    def get_key(self):
        return self.key
        
    def get_value(self):
        return self.value  
    
    def get_left_child(self):
        return self.left_child
        
    def get_right_child(self):
        return self.right_child
        
    def set_left_child(self, new_left):
        self.left_child = new_left
        
    def set_right_child(self, new_right):
        self.right_child = new_right

    def __repr__(self):
        return "BinaryTree[key=" + str(self.key) \
                       + ",value=" + str(self.value) \
                       + ",left=" + str(self.left_child) \
                       + ",right=" + str(self.right_child) + "]"

    def pretty_print(self, level=0, label="Root:"):
        """This is used to print a more visually appealing and intuitive
        representation of the tree.
        """
        print(" " * (4 * level) + label + ": " + str(self.key) + "; " + str(self.value))
        if self.left_child:
            self.left_child.pretty_print(level + 1, "L")
        # Modifications to print all L and R
        else:
            print(" " * 4 * (level + 1) + "L: None")
        if self.right_child:
            self.right_child.pretty_print(level + 1, "R")
        # Modifications to print all L and R
        else:
            print(" " * 4 * (level + 1) + "R: None")


class BinaryHeap():
    """The BinaryHeap class implements the Binary Heap Abstract 
    Data Type as a list of values, where the index p of a parent
    can be calculated from the index c of a child as c // 2.
    This Heap is storing Binary Tree objects, and sorting them
    based on `value`.
    """
    def __init__(self):
        self.heap_list = [0]  # not used. Here just to make parent-
                             # child calculations work nicely.
        # Note that current size of heap = len(self.heapList) - 1

    def insert(self,btree):
        """Inserts a btree into the heap by:
        a. adding it to the end of the list, and then
        b. "percolating" it up to an appropriate position
        """
        self.heap_list.append(btree) 
        self.percolate_up(len(self.heap_list) - 1)

    def percolate_up(self, i):
        """Beginning at i, check to see if parent above is greater than
        value at i. If so, percolate i upwards to parent's position.
        """
        while (i // 2 > 0 and self.heap_list[i // 2].get_value() > self.heap_list[i].get_value()):
            self.heap_list[i], self.heap_list[i // 2] = \
            self.heap_list[i // 2], self.heap_list[i]
            i = i // 2

    def del_min(self):
        """This is a bit trickier. It's easy to return the minimum item,
        the first item on the list, but how do we readjust the heap then?
        """
        if len(self.heap_list) > 1:
            top = self.heap_list[1]
            self.heap_list[1] = self.heap_list[len(self.heap_list) - 1]
            self.heap_list.pop()
            self.percolate_down(1)
            return top
        else:
            return None

    def percolate_down(self,i):
        """Moves the item at i down to a correct level in the heap. To
        work correctly, needs to identify the minimum child for parent i.
        """
        while i * 2 < len(self.heap_list):
            min_child_index = i * 2
            if i * 2 + 1 < len(self.heap_list) and self.heap_list[i * 2 + 1].get_value() < self.heap_list[min_child_index].get_value():
                min_child_index = i * 2 + 1
            if self.heap_list[i].get_value() > self.heap_list[min_child_index].get_value():
                self.heap_list[i], self.heap_list[min_child_index] = \
                self.heap_list[min_child_index], self.heap_list[i]
            i = min_child_index

    def find_min(self):
        """Returns the minimum item in the heap, without removing it.
        """
        return self.heap_list[1]

    def is_empty(self):
        return len(self.heap_list) - 1 == 0

    def size(self):
        return len(self.heap_list) - 1

    def build_heap(self, list_of_keys):
        """Returns a new heap based on a pre-existing list of key 
        values."""
        self.heap_list = [0]
        for key in list_of_keys:
            self.insert(key)


    def __repr__(self):
        return "BinaryHeap" + str(self.heap_list)

def create_list_of_letters_and_freqs(string):
    """Create a frequency analysis of the data stored as a dictionary,
    and then create a list of tuples that will
    be used to assemble the huffman tree.
    """
    letter_frequencies = {}
    for letter in string:
        if letter in letter_frequencies.keys():
            letter_frequencies[letter] += 1
        else:
            letter_frequencies[letter] = 1
    # Sort the dictionary by value
    tree_list = []
    for key in letter_frequencies.keys():
        tree_list.append(BinaryTree(key, letter_frequencies[key]))
    tree_list.sort(key=lambda _ : _.value)
    # print(tree_list)
    return tree_list

def create_binary_tree(tree_list):
    """Places all the elements from the tree_list into a Binary Heap,
    and then process them one at a time, always placing the two lowest-
    ranking items into a new subtree, until there is only one subtree
    left. That tree is the root of our Binary (Huffman) tree, which
    will subsequently be used to create the encoding table.
    """

    # Put all trees from the tree_list into a BinaryHeap so we can
    # easily remove the two smallest and put the new subtree back 
    # into the ordered heap
    binary_heap = BinaryHeap()
    binary_heap.build_heap(tree_list)

    while binary_heap.size() > 1:
        # Get two low scoring entries from the heap
        entry1 = binary_heap.del_min()
        entry2 = binary_heap.del_min()
        # Create a new "internal tree" with no key and a value that's
        # the sum of the values of the two previous popped trees
        internal_tree = BinaryTree(None, entry1.get_value() + entry2.get_value())
        # Make these two popped trees subtrees of the new internal tree
        internal_tree.set_left_child(entry1)
        internal_tree.set_right_child(entry2)
        # Put this internal tree back on the heap
        binary_heap.insert(internal_tree)
    # Send back the tree, which is just the only item on the list now
    return binary_heap.find_min()

def create_huffman_table(binary_tree, current_code, huffman_dict):
    """Go through the binary tree (recursively!) and create a dict 
    of letters and their corresponding codes. Following a 
    left_child is a '0' and a right_child is a '1'.
    """
    if binary_tree.get_left_child() == None and \
       binary_tree.get_right_child() == None and \
       binary_tree.get_key() != None: # we're at a leaf
        huffman_dict[binary_tree.get_key()] = current_code
        return
    else:
        if binary_tree.get_left_child() != None:
            create_huffman_table(binary_tree.get_left_child(), current_code + '0', huffman_dict)
        if binary_tree.get_right_child() != None:
            create_huffman_table(binary_tree.get_right_child(),
            current_code + '1', huffman_dict)
    return 

def huffman_encode(string, huffman_dict):
    result = ''
    for ch in string:
        result += huffman_dict[ch]
        # result += ' ' # Optional space to distinguish variable sizes
    return result

def huffman_decode(compressed_string, huffman_dict):
    """Reverse the dictionary to create a secondary lookup table.
    """
    reversed_dict = {v : k for k, v in huffman_dict.items()}
    plaintext = ''
    current_code = ''
    for bit in compressed_string:
        if bit == ' ':
            pass
        else:
            current_code += bit
            if current_code in reversed_dict.keys():
                plaintext += reversed_dict[current_code]
                current_code = ''
    return plaintext

def analyze_effectiveness(string, compressed_string):
    # next line takes each character, converts it to ascii, converts it to
    # binary, strips out the '0b', zfills it to create leading zeroes, gets 
    # the length of that byte, and then sums the list of all those bytes
    original_binary_length = sum([len(bin(ord(ch))[2:].zfill(8)) for ch in string])
    print("Original binary length of " + string + " was: " + str(original_binary_length))
    print("Compressed length of string after Huffman encoding was: " + str(len(compressed_string)))
    compression_savings = (original_binary_length - len(compressed_string)) / (original_binary_length) * 100
    print(f"Length of data was compressed by {compression_savings:0.2f}%")

def example1():
    # Identify the data to be encoded
    # string = "i am a banana"
    string = "abra cadabra"
    # string = "lossless"
    tree_list = create_list_of_letters_and_freqs(string) 
    print(tree_list)
    print("Letter frequencies tabulated...")
    btree = create_binary_tree(tree_list)
    print(btree)
    # Let's take a pause here to admire our work to this point
    huffman_dict = {}
    create_huffman_table(btree, '', huffman_dict)
    print(huffman_dict)
    print("Huffman lookup dictionary created...")
    compressed_string = huffman_encode(string, huffman_dict)
    print("String compressed...")
    print(compressed_string)
    recovered_string = huffman_decode(compressed_string, huffman_dict)
    print("Recovered original string after decoding...")
    print(recovered_string)
    analyze_effectiveness(string, compressed_string)
    
def example2():
    # Identify the data to be encoded
    with open('../textfiles/down_the_rabbit_hole.txt', 'r', encoding='utf-8') as infile:
        lines = [line for line in infile.readlines()]
    string = ' '.join(lines)
    # print(string)
    tree_list = create_list_of_letters_and_freqs(string) 
    # print(tree_list)
    # print("Letter frequencies tabulated...")
    btree = create_binary_tree(tree_list)
    # print(btree)
    # Let's take a pause here to admire our work to this point
    huffman_dict = {}
    create_huffman_table(btree, '', huffman_dict)
    # print(len(huffman_dict))
    # print(huffman_dict)
    print("Huffman lookup dictionary created...")
    compressed_string = huffman_encode(string, huffman_dict)
    print("String compressed...")
    print(compressed_string)
    input("Press enter to show recovered string...")
    recovered_string = huffman_decode(compressed_string, huffman_dict)
    print("Recovered original string after decoding...")
    print(recovered_string)
    analyze_effectiveness(string, compressed_string)
 
def main():
    # example1() 
    example2()


if __name__ == "__main__":
    main()
