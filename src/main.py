
import asyncio
from enum import Enum
import sys
import json
from window import init

class job_status(Enum):
    ERROR = -1
    RUNNING = 0
    SUCCESS = 1

class commands(Enum):
    UPDATE_STATUS = "update_status"
    DEBUG = "debug"
    JOB_UPDATE = "job_update"

window_task = None

def send(command, args):
    payload = json.dumps({
        "command": command,
        "args": args,
    }) + "\n"

    sys.stdout.write(payload)
    sys.stdout.flush()

async def handle_command(cmd):
    global window_task
    if "command" not in cmd or "args" not in cmd:
        return
    match cmd["command"]:
        case "start":
            if window_task is None or window_task.done():
                window_task = asyncio.create_task(init())
            send(commands.UPDATE_STATUS.value, ["running", cmd["args"][0]])
            send(commands.DEBUG.value, ["started"])
        case "stop":
            if window_task and not window_task.done():
                window_task.cancel()
                try:
                    await window_task
                except asyncio.CancelledError:
                    pass
                window_task = None
            send(commands.UPDATE_STATUS.value, ["stopped", cmd["args"][0]])
            send(commands.DEBUG.value, ["stopped"])
        case "capability_change":
            pass
        case _:
            send(commands.JOB_UPDATE.value, [
                job_status.SUCCESS.value,
                cmd["args"][-1]
            ])
            send(commands.DEBUG.value, [
                cmd["command"],
                cmd["args"][-1]
            ])

async def main():
    send(commands.UPDATE_STATUS.value, ["initialized"])
    while True:
        line = await asyncio.to_thread(sys.stdin.readline)
        if not line:
            break
        try:
            command = json.loads(line)
            await handle_command(command)
        except json.JSONDecodeError:
            pass

    # Clean up the window if the module exits
    if window_task and not window_task.done():
        window_task.cancel()
        try:
            await window_task
        except asyncio.CancelledError:
            pass

if __name__ == "__main__":
    asyncio.run(main())
