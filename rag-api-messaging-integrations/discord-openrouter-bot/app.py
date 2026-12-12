"""Discord OpenRouter Bot — desktop controller."""
import asyncio
import queue
import threading
from collections import defaultdict, deque
from datetime import datetime
from time import monotonic
import aiohttp
import customtkinter as ctk
import discord

API = 'https://openrouter.ai/api/v1'


class Controller:
    def __init__(self, events):
        self.events = events
        self.stop_flag = threading.Event()
        self.thread = None
        self.loop = self.stop_event = None

    def emit(self, kind, value):
        self.events.put((kind, value))

    def log(self, text, level='INFO'):
        self.emit('log', (datetime.now().strftime('%H:%M:%S'), level, text))

    def start(self, config):
        self.stop_flag.clear()
        self.thread = threading.Thread(target=self.worker, args=(config,), daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_flag.set()
        loop, event = self.loop, self.stop_event
        if loop and event:
            try:
                loop.call_soon_threadsafe(event.set)
            except RuntimeError:
                pass

    def worker(self, config):
        try:
            asyncio.run(self.run(config))
        except Exception as exc:
            self.log(f'Connection failed: {type(exc).__name__}. Check token, intents and network.', 'ERROR')
        finally:
            self.loop = self.stop_event = None
            self.emit('status', 'Offline')
            self.emit('finished', None)

    async def run(self, cfg):
        self.loop = asyncio.get_running_loop()
        self.stop_event = asyncio.Event()
        if self.stop_flag.is_set():
            return
        intents = discord.Intents.default()
        intents.message_content = True
        client = discord.Client(intents=intents)
        histories = defaultdict(lambda: deque(maxlen=cfg['memory'] * 2))
        locks = defaultdict(asyncio.Lock)
        active = set()
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
            async def ask(messages):
                try:
                    async with session.post(API + '/chat/completions', headers={'Authorization': 'Bearer ' + cfg['key']}, json={'model': cfg['model'], 'messages': messages, 'max_tokens': 512}) as resp:
                        if resp.status != 200:
                            hint = {401:'Check API key', 402:'Check credits or use a free model', 429:'Rate limit reached'}.get(resp.status, 'Request failed')
                            self.log(f'OpenRouter HTTP {resp.status}: {hint}', 'WARNING')
                            return None
                        data = await resp.json()
                        answer = data['choices'][0]['message']['content']
                        return answer if isinstance(answer, str) and answer.strip() else None
                except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, IndexError, TypeError, ValueError):
                    self.log('OpenRouter request failed or returned an unexpected response.', 'ERROR')
                    return None

            @client.event
            async def on_ready():
                self.emit('status', f'Online · {len(client.guilds)} server(s)')
                self.log(f'Connected to {len(client.guilds)} server(s).', 'SUCCESS')

            @client.event
            async def on_disconnect():
                if not self.stop_flag.is_set():
                    self.emit('status', 'Reconnecting')

            @client.event
            async def on_message(message):
                if message.author.bot or self.stop_flag.is_set():
                    return
                prompt = message.content.strip()
                if cfg['trigger'] == '@Mention':
                    if message.guild is not None and client.user not in message.mentions:
                        return
                    for marker in (f'<@{client.user.id}>', f'<@!{client.user.id}>'):
                        prompt = prompt.replace(marker, '').strip()
                elif cfg['trigger'] == 'Command prefix':
                    prefix = cfg['prefix']
                    if prompt != prefix and not prompt.startswith(prefix + ' '):
                        return
                    prompt = prompt[len(prefix):].strip()
                if not prompt:
                    return
                task = asyncio.current_task()
                active.add(task)
                try:
                    async with locks[message.channel.id]:
                        if self.stop_flag.is_set():
                            return
                        start = monotonic()
                        self.log('Eligible message received.')
                        async with message.channel.typing():
                            if prompt.lower() == 'hello':
                                reply = 'Hello, world!'
                            else:
                                history = histories[message.channel.id]
                                messages = ([{'role':'system','content':cfg['system']}] if cfg['system'] else []) + list(history) + [{'role':'user','content':prompt}]
                                answer = await ask(messages)
                                reply = answer or 'Sorry, the AI service is unavailable.'
                                if answer and not self.stop_flag.is_set():
                                    history.extend([{'role':'user','content':prompt}, {'role':'assistant','content':answer}])
                            for i in range(0, len(reply), 1900):
                                if self.stop_flag.is_set():
                                    return
                                await message.channel.send(reply[i:i+1900], allowed_mentions=discord.AllowedMentions.none())
                        self.log(f'Reply sent in {monotonic()-start:.2f}s.', 'SUCCESS')
                except discord.HTTPException:
                    self.log('Discord could not send a reply. Check channel permissions.', 'ERROR')
                finally:
                    active.discard(task)

            bot = asyncio.create_task(client.start(cfg['token']))
            stop = asyncio.create_task(self.stop_event.wait())
            try:
                done, _ = await asyncio.wait({bot, stop}, return_when=asyncio.FIRST_COMPLETED)
                if bot in done:
                    await bot
            finally:
                self.stop_flag.set()
                await client.close()
                tasks = [bot, stop, *active]
                for task in tasks:
                    if not task.done():
                        task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('Discord OpenRouter Bot')
        self.geometry('1080x760')
        self.minsize(820, 560)
        self.events = queue.Queue()
        self.controller = Controller(self.events)
        self.closing = False
        self.settings = []
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.grid(row=0, column=0, columnspan=2, sticky='ew', padx=20, pady=12)
        ctk.CTkLabel(header, text='Discord OpenRouter Bot', font=ctk.CTkFont(size=25, weight='bold')).pack(side='left')
        self.dark = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(header, text='Dark mode', command=self.theme, variable=self.dark).pack(side='right')
        left = ctk.CTkScrollableFrame(self, width=340)
        left.grid(row=1, column=0, sticky='nsew', padx=(16,8), pady=(0,16))
        def label(text):
            ctk.CTkLabel(left, text=text, anchor='w').pack(fill='x', padx=10, pady=(8,2))
        def heading(text):
            ctk.CTkLabel(left, text=text, font=ctk.CTkFont(size=18, weight='bold'), anchor='w').pack(fill='x', padx=10, pady=(14,4))
        def secret(text):
            label(text)
            row = ctk.CTkFrame(left, fg_color='transparent'); row.pack(fill='x', padx=10)
            entry = ctk.CTkEntry(row, show='*'); entry.pack(side='left', fill='x', expand=True)
            def toggle():
                hidden = entry.cget('show') != ''
                entry.configure(show='' if hidden else '*')
                button.configure(text='Hide' if hidden else 'Show')
            button = ctk.CTkButton(row, text='Show', width=58, command=toggle); button.pack(side='right', padx=(5,0))
            self.settings.extend([entry, button]); return entry
        heading('Credentials')
        self.token = secret('Discord bot token')
        self.key = secret('OpenRouter API key')
        self.test = ctk.CTkButton(left, text='Test OpenRouter key', command=self.test_key); self.test.pack(fill='x', padx=10, pady=10)
        heading('Model settings')
        label('OpenRouter model ID')
        self.model = ctk.CTkComboBox(left, values=['openrouter/free', 'openai/gpt-4o-mini']); self.model.set('openrouter/free'); self.model.pack(fill='x', padx=10)
        label('System prompt')
        self.system = ctk.CTkTextbox(left, height=100); self.system.pack(fill='x', padx=10); self.system.insert('1.0', 'You are a helpful Discord AI assistant. Respond in the same language as the user.')
        self.memory_label = ctk.CTkLabel(left, text='Conversation memory: 5 turns per channel'); self.memory_label.pack(anchor='w', padx=10, pady=(10,0))
        self.memory = ctk.CTkSlider(left, from_=0, to=20, number_of_steps=20, command=lambda v:self.memory_label.configure(text=f'Conversation memory: {int(v)} turns per channel')); self.memory.set(5); self.memory.pack(fill='x', padx=10, pady=8)
        heading('Message trigger')
        self.trigger = ctk.CTkSegmentedButton(left, values=['All messages','@Mention','Command prefix'], command=self.trigger_changed); self.trigger.set('@Mention'); self.trigger.pack(fill='x', padx=6)
        label('Command prefix')
        self.prefix = ctk.CTkEntry(left); self.prefix.insert(0,'!ask'); self.prefix.pack(fill='x', padx=10)
        self.settings.extend([self.model,self.system,self.memory,self.trigger,self.prefix])
        self.trigger_changed('@Mention')
        ctk.CTkLabel(left, text='Use a private test server. Eligible messages and recent AI history are sent to OpenRouter.', wraplength=300, justify='left').pack(padx=10,pady=12)
        right = ctk.CTkFrame(self); right.grid(row=1,column=1,sticky='nsew',padx=(8,16),pady=(0,16)); right.grid_columnconfigure(0,weight=1); right.grid_rowconfigure(2,weight=1)
        self.status = ctk.CTkLabel(right,text='● Offline',text_color='#94a3b8',font=ctk.CTkFont(size=17,weight='bold')); self.status.grid(row=0,column=0,sticky='w',padx=16,pady=12)
        bar=ctk.CTkFrame(right,fg_color='transparent'); bar.grid(row=1,column=0,sticky='ew',padx=16)
        ctk.CTkLabel(bar,text='Activity log',font=ctk.CTkFont(size=18,weight='bold')).pack(side='left')
        ctk.CTkButton(bar,text='Clear',width=65,command=self.clear_log).pack(side='right')
        self.logbox=ctk.CTkTextbox(right,state='disabled',wrap='word'); self.logbox.grid(row=2,column=0,sticky='nsew',padx=16,pady=10)
        controls=ctk.CTkFrame(right,fg_color='transparent'); controls.grid(row=3,column=0,sticky='ew',padx=16,pady=(0,16)); controls.grid_columnconfigure((0,1),weight=1)
        self.start=ctk.CTkButton(controls,text='Start bot',command=self.start_bot,height=42); self.start.grid(row=0,column=0,sticky='ew',padx=(0,5))
        self.stop=ctk.CTkButton(controls,text='Stop bot',command=self.stop_bot,state='disabled',fg_color='#b91c1c',height=42); self.stop.grid(row=0,column=1,sticky='ew',padx=(5,0))
        self.theme(); self.controller.log('Ready. Enter your credentials to connect.')
        self.protocol('WM_DELETE_WINDOW',self.close_app); self.after(100,self.poll)

    def theme(self):
        ctk.set_appearance_mode('dark' if self.dark.get() else 'light')
        if hasattr(self,'logbox'):
            colors = {'INFO':('#bfdbfe','#1e40af'),'SUCCESS':('#86efac','#166534'),'WARNING':('#fcd34d','#92400e'),'ERROR':('#fca5a5','#991b1b')}
            for tag, pair in colors.items(): self.logbox.tag_config(tag,foreground=pair[0 if self.dark.get() else 1])

    def trigger_changed(self, mode):
        self.prefix.configure(state='normal' if mode=='Command prefix' else 'disabled')

    def clear_log(self):
        self.logbox.configure(state='normal'); self.logbox.delete('1.0','end'); self.logbox.configure(state='disabled')

    def test_key(self):
        key=self.key.get().strip()
        if not key:
            self.controller.log('Enter an OpenRouter key first.','WARNING'); return
        self.test.configure(state='disabled')
        def worker():
            async def check():
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
                    async with session.get(API+'/key',headers={'Authorization':'Bearer '+key}) as resp:
                        if resp.status != 200:
                            self.controller.log(f'Key check failed: HTTP {resp.status}.','ERROR'); return
                        data=(await resp.json())['data']; usage=data.get('usage')
                        suffix=f' Reported usage: ${usage:.4f}.' if isinstance(usage,(int,float)) else ''
                        self.controller.log('OpenRouter key is valid.'+suffix+' Model access not tested.','SUCCESS')
            try: asyncio.run(check())
            except Exception as exc: self.controller.log(f'Key check failed: {type(exc).__name__}.','ERROR')
            finally: self.events.put(('test_finished',None))
        threading.Thread(target=worker,daemon=True).start()

    def start_bot(self):
        cfg=dict(token=self.token.get().strip(),key=self.key.get().strip(),model=self.model.get().strip(),system=self.system.get('1.0','end').strip(),memory=int(self.memory.get()),trigger=self.trigger.get(),prefix=self.prefix.get().strip())
        if not all(cfg[k] for k in ('token','key','model')) or (cfg['trigger']=='Command prefix' and not cfg['prefix']):
            self.controller.log('Fill in required credentials, model and prefix.','WARNING'); return
        for widget in self.settings: widget.configure(state='disabled')
        self.start.configure(state='disabled'); self.stop.configure(state='normal'); self.status.configure(text='● Connecting',text_color='#eab308')
        self.controller.log(f"Starting bot: {cfg['trigger']}; memory {cfg['memory']} turns.")
        self.controller.start(cfg)

    def stop_bot(self):
        self.stop.configure(state='disabled'); self.status.configure(text='● Stopping',text_color='#eab308'); self.controller.stop()

    def poll(self):
        try:
            while True:
                kind,value=self.events.get_nowait()
                if kind=='log':
                    stamp,level,text=value; self.logbox.configure(state='normal'); self.logbox.insert('end',f'[{stamp}] [{level}] {text}\n',level); self.logbox.see('end'); self.logbox.configure(state='disabled')
                elif kind=='status': self.status.configure(text='● '+value,text_color='#22c55e' if value.startswith('Online') else '#94a3b8' if value=='Offline' else '#eab308')
                elif kind=='test_finished': self.test.configure(state='normal')
                elif kind=='finished':
                    for widget in self.settings: widget.configure(state='normal')
                    self.trigger_changed(self.trigger.get()); self.start.configure(state='normal'); self.stop.configure(state='disabled'); self.controller.log('Bot stopped.')
        except queue.Empty: pass
        if self.closing and not (self.controller.thread and self.controller.thread.is_alive()): self.destroy(); return
        self.after(100,self.poll)

    def close_app(self):
        self.closing=True; self.stop_bot(); self.start.configure(state='disabled')


if __name__=='__main__':
    ctk.set_appearance_mode('dark'); ctk.set_default_color_theme('blue'); App().mainloop()
