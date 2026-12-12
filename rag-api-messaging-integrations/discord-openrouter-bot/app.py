"""Discord + OpenRouter desktop controller."""
import asyncio
import queue
import threading
import tkinter as tk

import aiohttp
import customtkinter as ctk
import discord


class BotController:
    def __init__(self, events):
        self.events = events
        self.stop_requested = threading.Event()
        self.thread = None
        self.loop = None
        self.stop_event = None

    def emit(self, kind, value):
        self.events.put((kind, value))

    def start(self, token, key, model):
        self.stop_requested.clear()
        self.thread = threading.Thread(target=self.worker, args=(token, key, model), daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_requested.set()
        loop, event = self.loop, self.stop_event
        if loop and event:
            try:
                loop.call_soon_threadsafe(event.set)
            except RuntimeError:
                pass

    def worker(self, token, key, model):
        try:
            asyncio.run(self.run(token, key, model))
        except Exception as exc:
            self.emit('log', f'Connection failed: {type(exc).__name__}. Check token, intents and network.')
        finally:
            self.loop = self.stop_event = None
            self.emit('status', 'Offline')
            self.emit('finished', '')

    async def run(self, token, key, model):
        self.loop = asyncio.get_running_loop()
        self.stop_event = asyncio.Event()
        if self.stop_requested.is_set():
            return
        intents = discord.Intents.default()
        intents.message_content = True
        client = discord.Client(intents=intents)
        timeout = aiohttp.ClientTimeout(total=60)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async def ask(prompt):
                try:
                    async with session.post(
                        'https://openrouter.ai/api/v1/chat/completions',
                        headers={'Authorization': f'Bearer {key}'},
                        json={'model': model, 'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 512},
                    ) as response:
                        if response.status != 200:
                            hints = {401: 'Check API key', 402: 'Check credits or use openrouter/free', 429: 'Rate limit reached'}
                            self.emit('log', f'OpenRouter HTTP {response.status}: {hints.get(response.status, "Request failed")}')
                            return 'Sorry, the AI service is unavailable. Please try again later.'
                        data = await response.json()
                        return data['choices'][0]['message']['content'] or 'No text response received.'
                except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, IndexError, TypeError, ValueError):
                    self.emit('log', 'OpenRouter request failed or returned an unexpected response.')
                    return 'Sorry, the AI service is unavailable.'

            @client.event
            async def on_ready():
                self.emit('status', 'Online')
                self.emit('log', f'Connected as {client.user}')

            @client.event
            async def on_disconnect():
                if not self.stop_requested.is_set():
                    self.emit('status', 'Reconnecting')

            @client.event
            async def on_message(message):
                if message.author.bot or not message.content.strip() or self.stop_requested.is_set():
                    return
                self.emit('log', 'Received a text message.')
                try:
                    async with message.channel.typing():
                        reply = 'Hello, world!' if message.content.strip().lower() == 'hello' else await ask(message.content)
                        for i in range(0, len(reply), 1900):
                            if self.stop_requested.is_set():
                                break
                            await message.channel.send(reply[i:i+1900], allowed_mentions=discord.AllowedMentions.none())
                    self.emit('log', 'Reply processed.')
                except discord.HTTPException:
                    self.emit('log', 'Discord could not send a reply. Check channel permissions.')

            bot_task = asyncio.create_task(client.start(token))
            stop_task = asyncio.create_task(self.stop_event.wait())
            try:
                done, _ = await asyncio.wait({bot_task, stop_task}, return_when=asyncio.FIRST_COMPLETED)
                if bot_task in done:
                    await bot_task
            finally:
                await client.close()
                for task in (bot_task, stop_task):
                    if not task.done():
                        task.cancel()
                await asyncio.gather(bot_task, stop_task, return_exceptions=True)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('AthieBot | Discord AI Assistant')
        self.geometry('820x700')
        self.minsize(650, 650)
        self.events = queue.Queue()
        self.controller = BotController(self.events)
        self.closing = False
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.grid(row=0, column=0, sticky='ew', padx=26, pady=(22, 12))
        ctk.CTkLabel(header, text='AthieBot', font=ctk.CTkFont(size=30, weight='bold')).pack(side='left')
        self.status = ctk.CTkLabel(header, text='● Offline', text_color='#94a3b8')
        self.status.pack(side='right')
        config = ctk.CTkFrame(self, corner_radius=14)
        config.grid(row=1, column=0, sticky='ew', padx=26, pady=8)
        config.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(config, text='Connection settings', font=ctk.CTkFont(size=19, weight='bold')).grid(row=0, column=0, sticky='w', padx=20, pady=(15, 6))
        self.entries = []
        for index, (label, default, secret) in enumerate([('Discord bot token', '', True), ('OpenRouter API key', '', True), ('OpenRouter model', 'openrouter/free', False)]):
            row = index * 2 + 1
            ctk.CTkLabel(config, text=label).grid(row=row, column=0, sticky='w', padx=20)
            entry = ctk.CTkEntry(config, height=36, show='*' if secret else '')
            entry.grid(row=row+1, column=0, sticky='ew', padx=20, pady=(0, 8))
            if default:
                entry.insert(0, default)
            self.entries.append(entry)
        ctk.CTkLabel(config, text='Use a private test server. Other text messages are sent to OpenRouter.', wraplength=560, justify='left', text_color=('gray35', 'gray70')).grid(row=7, column=0, sticky='w', padx=20, pady=(0, 8))
        controls = ctk.CTkFrame(config, fg_color='transparent')
        controls.grid(row=8, column=0, sticky='ew', padx=20, pady=(0, 15))
        self.start_button = ctk.CTkButton(controls, text='Start bot', command=self.start_bot, height=38)
        self.start_button.pack(side='left', padx=(0, 10))
        self.stop_button = ctk.CTkButton(controls, text='Stop bot', command=self.stop_bot, state='disabled', fg_color='#475569', height=38)
        self.stop_button.pack(side='left')
        panel = ctk.CTkFrame(self, corner_radius=14)
        panel.grid(row=2, column=0, sticky='nsew', padx=26, pady=(8, 22))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(panel, text='Activity log', font=ctk.CTkFont(size=18, weight='bold')).grid(row=0, column=0, sticky='w', padx=20, pady=10)
        self.log = ctk.CTkTextbox(panel, state='disabled', font=ctk.CTkFont(size=13))
        self.log.grid(row=1, column=0, sticky='nsew', padx=20, pady=(0, 15))
        self.write_log('Ready. Enter your credentials to connect.')
        self.protocol('WM_DELETE_WINDOW', self.close_app)
        self.after(100, self.poll)

    def write_log(self, message):
        self.log.configure(state='normal')
        self.log.insert('end', message + '\n')
        self.log.see('end')
        self.log.configure(state='disabled')

    def set_status(self, status):
        self.status.configure(text=f'● {status}', text_color={'Online': '#22c55e', 'Offline': '#94a3b8'}.get(status, '#eab308'))

    def start_bot(self):
        values = [entry.get().strip() for entry in self.entries]
        if not all(values):
            self.write_log('Please fill in all three fields.')
            return
        for entry in self.entries:
            entry.configure(state='disabled')
        self.start_button.configure(state='disabled')
        self.stop_button.configure(state='normal')
        self.set_status('Connecting')
        self.controller.start(*values)

    def stop_bot(self):
        self.stop_button.configure(state='disabled')
        self.set_status('Stopping')
        self.controller.stop()

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == 'log':
                    self.write_log(value)
                elif kind == 'status':
                    self.set_status(value)
                elif kind == 'finished':
                    for entry in self.entries:
                        entry.configure(state='normal')
                    self.start_button.configure(state='normal')
                    self.stop_button.configure(state='disabled')
                    self.write_log('Bot stopped.')
        except queue.Empty:
            pass
        if self.closing and not (self.controller.thread and self.controller.thread.is_alive()):
            self.destroy()
            return
        self.after(100, self.poll)

    def close_app(self):
        self.closing = True
        self.stop_bot()
        self.start_button.configure(state='disabled')


if __name__ == '__main__':
    ctk.set_appearance_mode('dark')
    ctk.set_default_color_theme('blue')
    App().mainloop()
