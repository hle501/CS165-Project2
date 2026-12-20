# explanations for member functions are provided in requirements.py
# each file that uses a Zip Tree should import it from this file

from __future__ import annotations

from typing import TypeVar, Optional
from dataclasses import dataclass
import random
import math
import sys

sys.setrecursionlimit(300000)

KeyType = TypeVar('KeyType')
ValType = TypeVar('ValType')

@dataclass
class Node:
	key: KeyType
	val: ValType
	rank: Rank
	left: Optional[Node] = None
	right: Optional[Node] = None

@dataclass
class Rank:
	geometric_rank: int
	uniform_rank: int



class ZipZipTree:
	def __init__(self, capacity: int, is_first_fit: bool = False):
		self.capacity = capacity
		self.size = 0
		self.root: Optional[Node] = None
		self.is_first_fit = is_first_fit

	def get_random_rank(self) -> Rank:
		geo_rank = 0
		while random.random() < 0.5:
			geo_rank += 1
		uni_max = math.floor((math.log2(self.capacity)) ** 3) - 1
		uni_rank = random.randint(0, max(0, uni_max))
		return Rank(geo_rank, uni_rank)

	def insert(self, key: KeyType, val: ValType, rank: Rank = None):
		self.size += 1
		if rank is None:
			rank = self.get_random_rank()

		new_node = Node(key, val, rank)
		if self.is_first_fit:
			new_node.max_capacity = val #create max_capacity for first-fit
		if self.root is None:
			self.root = new_node
			if self.is_first_fit:
				#self.update_tree_max(self.root)
				self.update_max(self.root)
			return
		#else:

		curr = self.root
		prev = None
		path = []
		while (curr is not None and 
				(rank.geometric_rank < curr.rank.geometric_rank or 
				(rank.geometric_rank == curr.rank.geometric_rank and rank.uniform_rank < curr.rank.uniform_rank) or
				(rank.geometric_rank == curr.rank.geometric_rank and rank.uniform_rank == curr.rank.uniform_rank and key > curr.key))):
			prev = curr
			path.append(curr)
			# if key < curr.key:
			if self.is_less(key, val, curr.key, curr.val):
				curr = curr.left
			else:
				curr = curr.right
		
		if curr == self.root:
			self.root = new_node
		#elif key < prev.key:
		elif self.is_less(key, val, prev.key, prev.val):
			prev.left = new_node
		else:
			prev.right = new_node

		# if curr == None:
		# 	return
		if curr is not None:
			# if key < curr.key:
			if self.is_less(key, val, curr.key, curr.val):
				new_node.right = curr
			else:
				new_node.left = curr
			prev = new_node

			while curr is not None:
				fix = prev
				path.append(fix)
				# if curr.key < key:
				if self.is_less(curr.key, curr.val, key, val):
					# while curr is not None and curr.key < key:
					while curr is not None and self.is_less(curr.key, curr.val, key, val):
						prev = curr
						path.append(prev)
						curr = curr.right
				else:
					# while curr is not None and curr.key > key:
					while curr is not None and self.is_less(key, val, curr.key, curr.val):
						prev = curr
						path.append(prev)
						curr = curr.left

				# if fix.key > key or (fix == new_node and prev.key > key):
				if (self.is_less(key, val, fix.key, fix.val) or 
					(fix == new_node and self.is_less(key, val, prev.key, prev.val))):
					fix.left = curr
				else:
					fix.right = curr

		if self.is_first_fit:		
			#self.update_tree_max(self.root)
			self.update_max(new_node)
			for node in reversed(path):
				self.update_max(node)

	def remove(self, key: KeyType, val: ValType = None):
		curr = self.root
		prev = None
		path = []
		#while key != curr.key or (val is not None and curr.val != val):
		while curr is not None and (abs(curr.key - key) > 1e-9 or (val is not None and curr.val != val)):
			prev = curr
			path.append(prev)
			if val is not None:
				if self.is_less(key, val, curr.key, curr.val):
					curr = curr.left
				else:
					curr = curr.right
			elif key < curr.key:
				curr = curr.left
			else:
				curr = curr.right

		if curr is None:
			return
		self.size -= 1
		left = curr.left
		right = curr.right

		if left is None:
			curr = right
		elif right is None:
			curr = left
		elif (left.rank.geometric_rank > right.rank.geometric_rank or 
				(left.rank.geometric_rank == right.rank.geometric_rank and left.rank.uniform_rank >= right.rank.uniform_rank)):
			curr = left
		else:
			curr = right


		if val is not None:
			if self.root.key == key and self.root.val == val:
				self.root = curr
			elif self.is_less(key, val, prev.key, prev.val):
				prev.left = curr
			else:
				prev.right = curr
		elif self.root.key == key:
			self.root = curr
		elif key < prev.key:
			prev.left = curr
		else:
			prev.right = curr
		

		while left is not None and right is not None:
			if (left.rank.geometric_rank > right.rank.geometric_rank or 
					(left.rank.geometric_rank == right.rank.geometric_rank and left.rank.uniform_rank >= right.rank.uniform_rank)):
				while (left is not None and (left.rank.geometric_rank > right.rank.geometric_rank or 
						(left.rank.geometric_rank == right.rank.geometric_rank and left.rank.uniform_rank >= right.rank.uniform_rank))):
					prev = left
					path.append(prev)
					left = left.right
				prev.right = right
			else:
				while (right is not None and (left.rank.geometric_rank < right.rank.geometric_rank or 
						(left.rank.geometric_rank == right.rank.geometric_rank and left.rank.uniform_rank < right.rank.uniform_rank))):
					prev = right
					path.append(prev)
					right = right.left
				prev.left = left

		if self.is_first_fit:
			#self.update_tree_max(self.root)
			self.update_max(curr)
			for node in reversed(path):
				self.update_max(node)

	def find(self, key: KeyType) -> ValType:
		if self.root is not None:
			curr = self.root
			while curr is not None:
				if key < curr.key:
					curr = curr.left
				elif key > curr.key:
					curr = curr.right
				else:
					return curr.val
				

	def get_size(self) -> int:
		return self.size

	def get_height(self) -> int:
		current_level = [self.root]
		height = -1

		while current_level:
			next_level = []
			for node in current_level:
				if node.left is not None:
					next_level.append(node.left)
				if node.right is not None:
					next_level.append(node.right)
			
			current_level = next_level
			height += 1
		
		return height

	def get_depth(self, key: KeyType):
		if self.root is not None:
			depth = 0
			curr = self.root
			while curr is not None:
				if key < curr.key:
					curr = curr.left
					depth += 1
				elif key > curr.key:
					curr = curr.right
					depth += 1
				else:
					return depth

	def update_max(self, node: Optional[Node]):
		if node is not None:
			if isinstance(node.val, (int, float)):
				left_max = 0
				right_max = 0
				if node.left is not None:
					left_max = node.left.max_capacity
				if node.right is not None:
					right_max = node.right.max_capacity
				node.max_capacity = max(node.val, left_max, right_max)
			else: 
				node.max_capacity = node.val

	def update_tree_max(self, node: Optional[Node]):
		if node is not None:
			self.update_tree_max(node.left)
			self.update_tree_max(node.right)
			self.update_max(node)

	def find_first_fit(self, curr_node: Node, item: int):
		# if curr_node.left is None and curr_node.right is None:
		# 	if item <= curr_node.val:
		# 		curr_node.val = curr_node.val - item
		# 		return (curr_node.key, curr_node.val)
		# 	else:
		# 		return None
		# else:
		if curr_node is None:
			return None

		eps = 1e-9

		if curr_node.left is not None:
			if item <= curr_node.left.max_capacity + eps:
				key_val_tuple = self.find_first_fit(curr_node.left, item)
				if key_val_tuple is not None:
					self.update_max(curr_node)
					return key_val_tuple
		
		if item <= curr_node.val + eps:
			curr_node.val = curr_node.val - item
			self.update_max(curr_node)
			return (curr_node.key, curr_node.val)

		if curr_node.right is not None:
			if item <= curr_node.right.max_capacity + eps:
				key_val_tuple = self.find_first_fit(curr_node.right, item)
				if key_val_tuple is not None:
					self.update_max(curr_node)
					return key_val_tuple
			
		return None

	def find_best_fit(self, curr_node: Node, item: int):
		if curr_node is None:
			return None

		eps = 1e-9

		if item <= curr_node.key + eps:
			if curr_node.left is not None:
				key_val_tuple = self.find_best_fit(curr_node.left, item)
				if key_val_tuple is not None:
					return key_val_tuple

				else:
					return (curr_node.key, curr_node.val)
			else:
				return (curr_node.key, curr_node.val)

		else:
			if curr_node.right is not None:
				key_val_tuple = self.find_best_fit(curr_node.right, item)
				if key_val_tuple is not None:
					return key_val_tuple
		
		return None

	def is_less(self, key1, val1, key2, val2):
		if abs(key1 - key2) < 1e-9:
			return val1 < val2 
		return key1 < key2
		

	# feel free to define new methods in addition to the above
	# fill in the definitions of each required member function (above),
	# and for any additional member functions you define
