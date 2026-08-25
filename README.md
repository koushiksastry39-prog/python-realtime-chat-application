# Python Real-Time Chat Application

A real-time messaging application developed using Python socket programming, threading, Tkinter, and SQLite. The project demonstrates client-server communication and provides a graphical interface for multiple users to communicate through different chat rooms.

 Key Features

Real-time bidirectional communication between multiple clients using TCP sockets.
Multi-threaded server architecture for handling multiple users simultaneously.
Tkinter-based graphical user interface for an interactive chat experience.
User registration and login system with credentials stored securely in SQLite.
Password hashing using PBKDF2-HMAC-SHA256 instead of storing plain-text passwords.
Multiple chat rooms that allow users to create and join different conversations.
Persistent message history stored in an SQLite database and loaded when users join a room.
Timestamped messages for tracking when each message was sent.
Graceful handling of user connections and disconnections.
In-app notifications for new incoming messages.
Emoji shortcode support that converts commands such as `:smile:` and `:fire:` into Unicode characters.
Localhost support for running and testing multiple clients on the same computer.
Security transparency documentation explaining database storage and encryption limitations.

 Technologies

* Python
* Socket Programming
* Threading
* Tkinter
* SQLite
* JSON

Purpose

The project was developed as part of Task 5 to gain practical experience in network programming, concurrent communication, 
GUI development, database management, user authentication, and real-time application development.
