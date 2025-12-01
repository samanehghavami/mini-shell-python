# 🐚 Mini Shell in Python

A simple Unix-like shell written in Python that supports:

- Built-in commands
- Command history (with HISTFILE)
- Tab autocomplete
- Piping (`|`)
- Output redirection (`>`, `>>`, `2>`)
- External commands from `$PATH`

This project is for learning and practice purposes.

---

## 🚀 Features

✅ Built-in commands  
✅ Command history with file support  
✅ Autocomplete using Tab  
✅ Pipe execution (`|`)  
✅ File redirections (`>`, `>>`, `2>`, etc)  
✅ Custom implementation of `type` and `history`

---

## 📥 Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/mini-shell-python.git
cd mini-shell-python
```

Install dependencies (optional):

```bash
pip install -r requirements.txt
```
▶️ Usage

Run the shell like this:
```bash
HISTFILE=history.txt python3 shell.py
```
Then you can use commands such as:
```bash
$ echo hello
hello

$ pwd

$ ls | grep py

$ history

$ history -w saved_history.txt
```
Built-in commands
| Command   | Description                            |
| --------- | -------------------------------------- |
| `echo`    | Print text                             |
| `pwd`     | Show current directory                 |
| `cd`      | Change directory                       |
| `exit`    | Exit the shell                         |
| `history` | Show command history                   |
| `type`    | Show if command is builtin or external |


🎯 Educational Purpose

This project is created for learning how a shell works internally, including:

. Parsing commands

. Environment variables

. System calls

. Pipes and redirections

. Fork and exec

🤝 Author

Created by Samaneh Ghavami

If you like it, give it a⭐️
