import subprocess
import time
import asyncio
from langdetect import detect_langs
import aioconsole
from fastapi import FastAPI
from contextlib import asynccontextmanager
import uvicorn

@asynccontextmanager
async def main(app: FastAPI):
    jsl = asyncio.create_task(java_server_loop())
    rl = asyncio.create_task(evaluate_loop())

    yield 

    await asyncio.to_thread(write, process, "stop")
    await asyncio.sleep(10)
    await jsl
    print("shutting down sussily")

    rl.cancel()

app = FastAPI(lifespan=main)

queue = asyncio.Queue()

async def add_to_queue(name, message):
    await queue.put((name, message))
    print(queue.qsize())

@app.get("/translate")
async def translate(username: str, text: str):
    await add_to_queue(username, text)
    return {"username": username, "text": text}

def start(executable_file):
    return subprocess.Popen(
        executable_file,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE)

def read(process):
    return process.stdout.readline().decode("utf-8").strip()


def write(process, message):
    process.stdin.write(f"{message.strip()}\n".encode("utf-8"))
    process.stdin.flush()


def terminate(process):
    process.stdin.close()
    process.terminate()
    process.wait(timeout=0.2)

async def read_loop(process: subprocess.Popen[bytes]):
    while process.poll() is None:
        try:
            content = await asyncio.to_thread(read, process)
            print(content)
            if content[33] == "<":
                important_context = content[34:]
                name, message = important_context.split("> ", 1)
                await add_to_queue(name, message)
                
        except Exception as e:
            print(e)

def processMessage(name, message):
    detected_any_spanish = False
    language_results = detect_langs(message)
    for language, percent in map(lambda e : str(e).split(":",1), language_results):
        if (language == "en" or language == "et") and float(percent) > 0.25:
            write(process, f"say ¡Detecté que {name} hablaba en inglés!")
            write(process, f"effect give {name} minecraft:instant_damage 1 0")
            break
        if language == "es":
            detected_any_spanish = True
            continue
    else:
        if not detected_any_spanish:
            write(process, f"msg {name} Tu mensaje es un poco sospechoso, {name}.")
    print(f"Language results for {name}: ", language_results)


# async def write_loop(process):
#     while True:
#         message = await aioconsole.ainput("test")
#         write(process, message)

async def java_server_loop():
    print("Starting java server...")
    global process
    process = start(["java", "-Xmx1024M", "-Xms1024M", "-jar", "minecraft_server.1.21.1.jar", "nogui"])
    await read_loop(process)
    # await asyncio.create_task(write_loop(process))

async def evaluate_loop():
    print("Starting evaluation loop...")
    while True:
        # name, message = await queue.get()
        # print(queue.qsize())
        try:
            name, message = queue.get_nowait()
            print("Evaluating message: ", (name, message))
            processMessage(name, message)
        except asyncio.queues.QueueEmpty:
            pass
        # print(name, message)
        # processMessage(name, message)
        await asyncio.sleep(0.1)



# asyncio.run(main())

if __name__ == '__main__':
    uvicorn.run(app, port=8000, host="0.0.0.0")
    