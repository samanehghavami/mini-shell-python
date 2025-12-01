import sys
import os
import subprocess
import shlex
import readline
from collections import deque

HISTFILE = os.environ.get("HISTFILE")

BUILTINS = ["echo", "exit", "pwd", "cd", "type","history"]

def is_executable(file_path):
    return os.path.isfile(file_path) and os.access(file_path, os.X_OK)

def expand_path(path):
    return os.path.normpath(os.path.abspath(os.path.expanduser(path)))

def open_redirect_file(filename, mode):
    parent_dir = os.path.dirname(filename)
    if parent_dir and not os.path.exists(parent_dir):
        os.makedirs(parent_dir)
    return open(filename, mode)

def get_executables_in_path():
    executables = set()
    for dir_path in os.environ.get("PATH", "").split(os.pathsep):
        if os.path.isdir(dir_path):
            for f in os.listdir(dir_path):
                full_path = os.path.join(dir_path, f)
                if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                    executables.add(f)
    return executables

def longest_common_prefix(strings):
    if not strings:
        return ""
    prefix = strings[0]
    for s in strings[1:]:
        while not s.startswith(prefix):
            prefix = prefix[:-1]
            if not prefix:
                return ""
    return prefix
def read_file(file_path,history_list):
    try:
        with open(file_path,"r") as f:
            for line in f:
                line=line.rstrip("\n")
                if line.strip()!="":
                    history_list.append(line)
    except Exception as e:
        print(f"history: cannot read file: {e}")

def run_builtin(parts, stdin=None, stdout=None):
    global LAST_SAVED_INDEX
    old_stdin, old_stdout = sys.stdin, sys.stdout
    if stdin: sys.stdin = stdin
    if stdout: sys.stdout = stdout

    cmd = parts[0]
    args = parts[1:]

    if cmd == "echo":
        print(" ".join(args))
    elif cmd == "pwd":
        print(os.getcwd())
    elif cmd == "cd":
        path = os.path.expanduser("~") if not args else expand_path(args[0])
        if os.path.isdir(path):
            os.chdir(path)
        else:
            print(f"cd: {args[0]}: No such file or directory")
    
    elif cmd == "history":
        h_len = readline.get_current_history_length()
        if len(parts) == 2 and parts[1].isdigit():
            n = int(parts[1])
            start = max(1, h_len - n + 1)
            for i in range(start, h_len + 1):
                print(f"{i:5d}  {readline.get_history_item(i)}")
        elif len(parts) == 3 and parts[1] == "-r":
            file_path = parts[2]
            try:
                with open(file_path, "r") as f:
                    for line in f:
                        line = line.rstrip("\n")
                        if line.strip() != "":
                            readline.add_history(line)
                            HISTORY.append(line)
                LAST_SAVED_INDEX = len(HISTORY)
            except Exception as e:
                print(f"history: cannot read file: {e}")
            return
        elif len(parts) == 3 and parts[1] == "-w":
            file_path = parts[2]
            try:
                with open(file_path, "w") as f:
                    for i in range(1, h_len + 1):
                        f.write(readline.get_history_item(i) + "\n")
            except Exception as e:
                print(f"history: cannot write to file: {e}")
            return
        elif len(parts) == 3 and parts[1] == "-a":
            file_path = parts[2]
            try:
                h_len = readline.get_current_history_length()
                with open(file_path, "a") as f:
                    for i in range(LAST_SAVED_INDEX + 1, h_len + 1):
                        cmd = readline.get_history_item(i)
                        f.write(cmd + "\n")
                LAST_SAVED_INDEX = h_len
            except Exception as e:
                print(f"history: cannot append to file: {e}")
            return
        else:
            for i in range(1, h_len + 1):
                print(f"{i:5d}  {readline.get_history_item(i)}")


    elif cmd == "type":
        if not args:
            print("type: missing argument")
        else:
            arg = args[0]
            if arg in BUILTINS:
                print(f"{arg} is a shell builtin")
            else:
                found = None
                for d in os.environ.get("PATH", "").split(os.pathsep):
                    f = os.path.join(d, arg)
                    if os.path.exists(f) and is_executable(f):
                        found = f
                        break
                print(f"{arg} is {found}" if found else f"{arg}: not found")

    sys.stdin, sys.stdout = old_stdin, old_stdout

def run_pipeline_stages(commands):
    n = len(commands)
    pipes = []

    for _ in range(n - 1):
        pipes.append(os.pipe())

    pids = []

    for i, cmd in enumerate(commands):
        pid = os.fork()
        if pid == 0:
            # --- child ---
            if i > 0:
                prev_r, prev_w = pipes[i - 1]
                os.dup2(prev_r, 0)
            if i < n - 1:
                next_r, next_w = pipes[i]
                os.dup2(next_w, 1)

            for r, w in pipes:
                try: os.close(r); os.close(w)
                except OSError: pass

            if cmd[0] in BUILTINS:
                run_builtin(cmd)
                os._exit(0)
            os.execvp(cmd[0], cmd)
            os._exit(1)
        else:
            pids.append(pid)

    # --- parent ---
    for r, w in pipes:
        try: os.close(r); os.close(w)
        except OSError: pass

    for pid in pids:
        os.waitpid(pid, 0)

def completer(text, state):
    executables_in_path = get_executables_in_path()
    all_cmds = executables_in_path | set(BUILTINS)
    matches = [cmd for cmd in all_cmds if cmd.startswith(text)]

    if not matches:
        return None

    if len(matches) == 1:
        if state == 0:
            full = matches[0]
            suffix = full[len(text):]
            readline.insert_text(suffix + " ")
            readline.redisplay()
        return None

    if state == 0:
        lcp = longest_common_prefix(matches)
        if len(lcp) > len(text):
            suffix = lcp[len(text):]
            readline.insert_text(suffix)
            readline.redisplay()
            return None
        print("\n" + "  ".join(sorted(matches)))
        sys.stdout.write("$ " + text)
        sys.stdout.flush()
    return None

if sys.stdin.isatty():
    readline.set_completer(completer)
    readline.parse_and_bind("tab: complete")
    readline.parse_and_bind("set editing-mode emacs")  # فعال کردن history navigation با ↑ و ↓

HISTORY = []
LAST_SAVED_INDEX = 0
def load_history():
    global LAST_SAVED_INDEX
    if HISTFILE and os.path.isfile(HISTFILE):
        try:
            with open(HISTFILE, "r") as f:
                for line in f:
                    line = line.rstrip("\n")
                    if line.strip() != "":
                        readline.add_history(line)
                        HISTORY.append(line)
            LAST_SAVED_INDEX = len(HISTORY)
        except Exception as e:
            print(f"history: cannot read HISTFILE: {e}")

def save_history():
    if HISTFILE:
        try:
            with open(HISTFILE, "w") as f:
                for i in range(1, readline.get_current_history_length() + 1):
                    cmd = readline.get_history_item(i)
                    if cmd:
                        f.write(cmd + "\n")
        except Exception as e:
            print(f"history: cannot write to HISTFILE: {e}")
def main():
    while True:
        try:
            line = input("$ ").strip()
            if not line:
                continue

            parts_for_history = shlex.split(line)
            if parts_for_history :
                h_len = readline.get_current_history_length()
                if h_len == 0 or readline.get_history_item(h_len) != line:
                    readline.add_history(line)
                    HISTORY.append(line)

            # --- pipeline ---
            if "|" in line:
                segments = [shlex.split(seg) for seg in line.split("|")]
                run_pipeline_stages(segments)
                continue

            parts = shlex.split(line)
            if not parts:
                continue

            stdout_target = None
            stderr_target = None
            i = 0
            while i < len(parts):
                if parts[i] in {">", "1>"}:
                    stdout_target = open_redirect_file(parts[i+1], "w")
                    parts = parts[:i]
                    break
                elif parts[i] in {">>", "1>>"}:
                    stdout_target = open_redirect_file(parts[i+1], "a")
                    parts = parts[:i]
                    break
                elif parts[i] == "2>":
                    stderr_target = open_redirect_file(parts[i+1], "w")
                    parts = parts[:i]
                    break
                elif parts[i] == "2>>":
                    stderr_target = open_redirect_file(parts[i+1], "a")
                    parts = parts[:i]
                    break
                i += 1

            if not parts: continue
            cmd = parts[0]

            if cmd == "exit":
                if stdout_target: stdout_target.close()
                if stderr_target: stderr_target.close()
                sys.exit(int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0)

            elif cmd in BUILTINS:
                run_builtin(parts, stdout=stdout_target)
                if stdout_target: stdout_target.close()
                if stderr_target: stderr_target.close()
                continue

            found = False
            for d in os.environ.get("PATH","").split(os.pathsep):
                f = os.path.join(d, cmd)
                if os.path.exists(f) and is_executable(f):
                    subprocess.run([cmd] + parts[1:], stdout=stdout_target, stderr=stderr_target)
                    found = True
                    break
            if not found:
                print(f"{cmd}: command not found")

            if stdout_target: stdout_target.close()
            if stderr_target: stderr_target.close()

        except (EOFError, KeyboardInterrupt):
            print()
            break

if __name__ == "__main__":
    load_history()
    try:
        main()
    finally:
        save_history()
