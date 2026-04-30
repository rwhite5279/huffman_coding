#!/usr/bin/env python3
"""
huffman_coding-development.py
Demonstrates the use of Huffman Coding to compress and extract data.

Huffman coding takes a set of data--text in the example here--and encodes it
by doing a frequency analysis of the values in the data. Based on these
frequencies, data is placed into a binary tree, with more common values
placed closer to the root of the tree, and less common values farther down.
Each value is a leaf in the tree, and access to each leaf is given by
traversing down the tree--0 to the left child, 1 to the right child.

See the explanations below for further information.

Based in part on information found at https://www.w3schools.com/dsa/dsa_ref_huffman_coding.php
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

This early version of the program uses an overly complex BinaryTree implementation and
a non-MinHeap list solution for identifying the minimum values during creation of the 
final Huffman Tree.

This file is included here for historial reasons only. The preferred file to use is
huffman_coding-min_heap.py

"""

__author__ = "Richard White"
__version__ = "2025-05-04"

import operator # used to sort dictionary of frequencies
# from binary_tree_class import BinaryTree
import sys

class BinaryTree():
    """Implements a BinaryTree using BinaryTrees
    """
    def __init__(self, key=None, value=0):
        self.key = key
        self.value = value
        self.left_child = None
        self.right_child = None
        self.parent = None
    def get_key(self):
        return self.key
    def set_key(self, new_key):
        self.key = new_key
    def get_value(self):
        return self.value
    def set_value(self, new_value):
        self.value = new_value
    def get_parent(self):
        return self.parent
    def set_parent(self, new_parent):
        print("Checking set_parent: " + str(new_parent))
        self.parent = new_parent
    def get_left_child(self):
        return self.left_child
    def get_right_child(self):
        return self.right_child
    def set_left(self, btree):
        btree.set_parent(self)
        # print("Just set_left",btree,"parent",self)
        self.left_child = btree
    def set_right(self, btree):
        btree.set_parent(self)
        # print("Just set_right",btree,"parent",self)
        self.right_child = btree
    def insert_left(self, key, value):
        new_bt = BinaryTree(key, value)
        new_bt.set_parent(self)
        if self.left_child == None:
            self.left_child = new_bt
        else:
            new_bt.left_child = self.left_child
            self.left_child = new_bt
    def insert_right(self, key, value):
        new_bt = BinaryTree(key, value)
        new_bt.set_parent(self)
        if self.right_child == None:
            self.right_child = new_bt
        else:
            new_bt.right_child = self.right_child
            self.right_child = new_bt
    def __repr__(self):
        result = "BinaryTree[key=" + str(self.key) + \
                         ",value=" + str(self.value) + \
                         ",left_child=" + str(self.left_child) + \
                         ",right_child=" + str(self.right_child) + \
                         ",parent="
        # Note that we can't just print the parent, because the 
        # parent tree references the child tree, which references
        # the parent tree, which... infinite recursion!
        if self.parent == None:
            result += str(self.parent) + "]"
        else:
            result += str(self.parent.key) + "]"
        return result

    def pretty_print(self, level=0, label="Root:"):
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


def create_list_of_letters_and_freqs(string):
    """Create a frequency analysis of the data stored as a dictionary,
    and then create a list of individual BinaryTree objects that will
    be used to assemble the huffman tree.
    """
    letter_frequencies = {}
    for letter in string:
        if letter in letter_frequencies.keys():
            letter_frequencies[letter] += 1
        else:
            letter_frequencies[letter] = 1
    # Sort the dictionary by value, with lower frequency values at the beginning
    tree_list = []
    for key in letter_frequencies.keys():
        tree_list.append(BinaryTree(key, letter_frequencies[key]))
    tree_list.sort(key=lambda _ : _.value)
    return tree_list

def create_binary_tree(tree_list):
    # Uses the BinaryTree class imported.
    while len(tree_list) > 1:
        # Get two low scoring entries from the beginning of the list of values
        entry1 = tree_list.pop(0)
        entry2 = tree_list.pop(0)
        # Create a new "internal tree" with no key and a value that's
        # the sum of the values of the two previous popped trees
        internal_tree = BinaryTree(None, entry1.get_value() + entry2.get_value())
        # Make these two popped trees subtrees of the new internal tree
        internal_tree.set_left(entry1)
        internal_tree.set_right(entry2)
        # Put this tree back on the list and sort it again so that we
        # can continue creating internal trees until there's only one
        # root tree, and everything else descends from it.
        tree_list.append(internal_tree)
        tree_list.sort(key=lambda _ : _.value)
    # Send back the tree, which is just the only item on the list now
    return tree_list[0]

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

def example():
    # Identify the data to be encoded
    string = "abra cadabra"
    # string = "i am a banana"
    # string = "lossless"
    tree_list = create_list_of_letters_and_freqs(string) 
    print(tree_list)
    print("Letter frequencies tabulated...")
    btree = create_binary_tree(tree_list)
    btree.pretty_print()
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

def main():
    example() 


if __name__ == "__main__":
    main()
