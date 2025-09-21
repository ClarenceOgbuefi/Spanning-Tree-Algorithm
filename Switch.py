"""
/*
 * Copyright © 2022 Georgia Institute of Technology (Georgia Tech). All Rights Reserved.
 * Template code for CS 6250 Computer Networks
 * Instructors: Maria Konte
 * Head TAs: Johann Lau and Ken Westdorp
 *
 * Georgia Tech asserts copyright ownership of this template and all derivative
 * works, including solutions to the projects assigned in this course. Students
 * and other users of this template code are advised not to share it with others
 * or to make it available on publicly viewable websites including repositories
 * such as GitHub and GitLab. This copyright statement should not be removed
 * or edited. Removing it will be considered an academic integrity issue.
 *
 * We do grant permission to share solutions privately with non-students such
 * as potential employers as long as this header remains in full. However,
 * sharing with other current or future students or using a medium to share
 * where the code is widely available on the internet is prohibited and
 * subject to being investigated as a GT honor code violation.
 * Please respect the intellectual ownership of the course materials
 * (including exam keys, project requirements, etc.) and do not distribute them
 * to anyone not enrolled in the class. Use of any previous semester course
 * materials, such as tests, quizzes, homework, projects, videos, and any other
 * coursework, is prohibited in this course.
 */
"""

# Spanning Tree Protocol project for GA Tech OMSCS CS-6250: Computer Networks
#
# Copyright 2023 Vincent Hu
#           Based on prior work by Sean Donovan, Jared Scott, James Lohse, and Michael Brown

from Message import Message
from StpSwitch import StpSwitch


class Switch(StpSwitch):
    """
    This class defines a Switch (node/bridge) that can send and receive messages
    to converge on a final, loop-free spanning tree. This class
    is a child class of the StpSwitch class. To remain within the spirit of
    the project, the only inherited members or functions a student is permitted
    to use are:

    switchID: int
        the ID number of this switch object)
    links: list
        the list of switch IDs connected to this switch object)
    send_message(msg: Message)
        Sends a Message object to another switch)

    Students should use the send_message function to implement the algorithm.
    Do NOT use the self.topology.send_message function. A non-distributed (centralized)
    algorithm will not receive credit. Do NOT use global variables.

    Student code should NOT access the following members, otherwise they may violate
    the spirit of the project:

    topolink: Topology
        a link to the greater Topology structure used for message passing
    self.topology: Topology
        a link to the greater Topology structure used for message passing
    """

    def __init__(self, idNum: int, topolink: object, neighbors: list):
        """
        Invokes the super class constructor (StpSwitch), which makes the following
        members available to this object:

        idNum: int
            the ID number of this switch object
        neighbors: list
            the list of switch IDs connected to this switch object
        """
        super(Switch, self).__init__(idNum, topolink, neighbors)
        # TODO: Define class members to keep track of which links are part of the spanning tree
        self.root_id = self.switchID  # assume self is root initially
        self.distance_to_root = 0  # 0 because self is root
        self.parent = None  # no parent initially
        self.active_links = set()  # active links in the spanning tree
        self.children = set()  # children in the spanning tree

    def active_links_count(self):
        """
        Returns number of active links in the spanning tree for this switch.
        """
        new_active = set(self.children)
        if self.parent is not None:
            new_active.add(self.parent)
        self.active_links = new_active
    
    def set_parent(self, new_parent: int | None):
        """
        Sets parent and rebuild active links.
        """
        self.parent = new_parent
        self.active_links_count()
    

    def is_better(self, msg):
        """
        Compares incoming message with the current best known info
        about the root and path to root.

        1 smaller root id wins
        2 if root ids are the same, smaller distance to root wins
        3 if distance to root is the same, smaller origin id wins

        true if the incoming message is better, false otherwise
        """
        if msg.root < self.root_id:
            return True
        if msg.root > self.root_id:
            return False
        
        my_new_dist = msg.distance + 1
        if my_new_dist < self.distance_to_root:
            return True
        if my_new_dist > self.distance_to_root:
            return False
        
        current_parent = self.parent if self.parent is not None else float('inf')
        return msg.origin < current_parent
    

    def adopt_from(self, msg: Message):
        """
        Adopts neighbor view as new best.
        """
        self.root_id = msg.root
        self.distance_to_root = msg.distance + 1
        self.set_parent(msg.origin)


    def child_flag(self, origin_id: int, path_through: bool):
        """
        Updates active links based on whether the path to root goes through this switch.
        """
        if path_through:
            self.children.add(origin_id)
        else:
            self.children.discard(origin_id)
        self.active_links_count()


    def broadcast(self, ttl_left: int):
        """
        Sends current view to all neighbors if ttl > 0.
        """
        if ttl_left > 0:
            ttl_left -= 1
            for neighbor in self.links:
                self.send_message(
                    Message(
                        claimedRoot = self.root_id,
                        distanceToRoot = self.distance_to_root,
                        originID = self.switchID,
                        destinationID = neighbor,
                        pathThrough = (neighbor == self.parent),
                        ttl = ttl_left
                    )
                )
        else:
            return


    def process_message(self, message: Message):
        """
        Processes the messages from other switches. Updates its own data (members),
        if necessary, and sends messages to its neighbors, as needed.

        message: Message
            the Message received from other Switches
        """
        # TODO: This function needs to accept an incoming message and process it accordingly.
        #      This function is called every time the switch receives a new message.
        #message.ttl -= 1 Moved to broadcast function so it would decrease with every broadcast instead of receive
        if self.is_better(message):
        
            self.adopt_from(message)

        self.child_flag(message.origin, message.pathThrough)

        self.broadcast(message.ttl)
        # print(message.ttl) Used to count ttl left at end
                
         

    def generate_logstring(self):
        """
        Logs this Switch's list of Active Links in a SORTED order

        returns a String of format:
            SwitchID - ActiveLink1, SwitchID - ActiveLink2, etc.
        """
        # TODO: This function needs to return a logstring for this particular switch.  The
        #      string represents the active forwarding links for this switch and is invoked
        #      only after the simulation is complete.  Output the links included in the
        #      spanning tree by INCREASING destination switch ID on a single line.
        #
        #      Print links as '(source switch id) - (destination switch id)', separating links
        #      with a comma - ','.
        #
        #      For example, given a spanning tree (1 ----- 2 ----- 3), a correct output string
        #      for switch 2 would have the following text:
        #      2 - 1, 2 - 3
        #
        #      A full example of a valid output file is included (Logs/) in the project skeleton.
        if not self.active_links:
            return ""
        sorted_links = [f"{self.switchID} - {link}" for link in sorted(self.active_links)]
        return ", ".join(sorted_links)
        # return "# - #, # - #, # - #"
