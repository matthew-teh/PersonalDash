import reflex as rx
import uuid, json, copy, psutil, asyncio, time
from math import sqrt, ceil
from typing import TypedDict, Literal
from .FDauth import Auth
from .FDapi import *

class widgetData(TypedDict):
    id: str 
    name: str
    type: str
    data00: list[dict[str, str]]
    data01: str
    data02: str
    data03: float
    length: int

class widgetStore(TypedDict):
    name: str
    desc: str
    image: str
    available: bool
    designed_name: str
    designed_type: str
    designed_data00: list[dict[str, str]]
    designed_data01: str
    designed_data02: str
    designed_data03: float

class themeSetting(TypedDict):
    name: str
    text: str
    buttons: str
    widget: str
    page: str
    website: str

def load_json(json_path):
    try:
        with open(json_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(e)
        return []

class Setting(rx.State):
    basic: bool = False
    expanded: bool = False

    smoothness = "8px"
    widget_per_row: str = "4"
    interval = "60000"

    @rx.var
    def wprx(self) -> list[int]:
        return list(range(1, int(self.widget_per_row) + 1))
    
    appearance: Literal['dark', 'inherit', 'light'] = "dark"
    theme = ["gray", "mauve", "sage", "olive", "sand", "tomato", "red", "ruby", "crimson", "pink", "plum", "purple", "violet",
        "iris", "indigo", "blue", "cyan", "teal", "jade", "green", "grass", "bronze", "gold", "brown", "orange", "amber", "yellow", "lime",
        "mint","sky"]
    
    color_name = "gray"
    raw_color = {
        "texts" : 12,
        "buttons" : 7,
        "widgets" : 2,
        "pages" : 1,
    }

    color = {
        "texts" :   f"var(--gray-12)",
        "buttons" : f"var(--gray-7)",
        "widgets" : f"var(--gray-2)",
        "pages":    f"var(--gray-1)",
    }
    
    @rx.event
    def flip_expanded(self):
        self.expanded = not self.expanded
        yield type(self).sync_up_cloud

    @rx.event
    def toggle_setting(self):
        self.basic = not self.basic
        yield type(self).sync_up_cloud

    @rx.event
    def set_default_color(self):
        self.raw_color = {
            "texts" : 12,
            "buttons" : 7,
            "widgets" : 2,
            "pages" : 1,
        }
        yield type(self).sync_up_cloud
    
    @rx.event
    def refresh_color_list(self):
        self.color = {
            "texts" :   f"var(--{self.color_name}-{self.raw_color["texts"]})",
            "buttons" : f"var(--{self.color_name}-{self.raw_color["buttons"]})",
            "widgets" : f"var(--{self.color_name}-{self.raw_color["widgets"]})",
            "pages":    f"var(--{self.color_name}-{self.raw_color["pages"]})",\
        }
        yield type(self).sync_up_cloud

    @rx.event
    def set_color(self, category: str, value: int):
        self.raw_color[category.lower()] = value
        yield type(self).sync_up_cloud

    @rx.event
    def edit_appearance(self, value):
        self.appearance = value
        yield type(self).sync_up_cloud

    @rx.event
    def edit_theme(self, value):
        self.color_name = value
        print(self.color)
        self.color = {
            "texts" :   f"var(--{self.color_name}-{self.color["texts"].split("-")[3]}",
            "buttons" : f"var(--{self.color_name}-{self.color["buttons"].split("-")[3]}",
            "widgets" : f"var(--{self.color_name}-{self.color["widgets"].split("-")[3]}",
            "pages":    f"var(--{self.color_name}-{self.color["pages"].split("-")[3]}",\
        }
        print(self.color)
        
        yield type(self).sync_up_cloud

    @rx.event
    def set_smoothness(self, value):
        self.smoothness = value
        yield type(self).sync_up_cloud

    @rx.event
    def set_wpr(self, value):
        self.widget_per_row = value
        yield type(self).sync_up_cloud

    @rx.event
    def set_interval(self, value):
        self.interval = value
        yield type(self).sync_up_cloud

    @rx.event
    async def sync_up_cloud(self):
        auth = await self.get_state(Auth)
        data = [self.expanded, self.smoothness, self.widget_per_row, self.interval, self.basic, self.color_name, self.color, self.raw_color]
        auth.upload_setting(data)

    @rx.event
    async def sync_down_cloud(self):
        auth = await self.get_state(Auth)
        value = auth.download_setting()
        if auth.logged_username:
            self.expanded, self.smoothness, self.widget_per_row, self.interval, self.basic, self.color_name, self.color, self.raw_color = auth.download_setting()

class Dashboard(rx.State): # Handle sidebar and widgets adding, removing.
    sync_status = "Last sync 00:00:00 EST"
    widgets: list[widgetData] = []
    old: int = 0

        
    @rx.event
    async def sync_up_cloud(self):
        auth = await self.get_state(Auth)
        try:
            auth.upload_widgets(self.widgets)
            self.sync_status = f"Last sync {worldclock_get_time("America/New_York")[0]["time"]}"
        except Exception as e:
            print(e)

    @rx.event
    async def sync_down_cloud(self):
        auth = await self.get_state(Auth)
        try:
            value: list[widgetData] = auth.download_widgets()
            self.widgets = value

            yield type(self).sync_up_cloud
        except Exception as e:
            self.widgets = []
            print(e)

    # ---- SIDEBAR START
    hovering = False
    @rx.event
    def flip_hover(self):
        self.hovering = not self.hovering

    page: str = "home"
    parking: bool = False

    @rx.event
    def sidebar_parking(self, active: bool):
        self.parking = active
        

    @rx.event
    def set_page(self, value: str, redirect: bool):
        if redirect:
            self.page = value.lower()
            yield rx.redirect(self.page)

    @rx.event
    def redirect_to_home(self):
        yield rx.redirect("/home")

    @rx.event
    async def init_page(self, redirect=True):
        setting = await self.get_state(Setting)
        if redirect:
            auth = await self.get_state(Auth)
            if not auth.exist_acc: 
                yield rx.redirect("/signin")
        self.page = self.router.url.path.lower()
        yield type(setting).sync_down_cloud
    # ---- SIDEBAR ENDS

    # ---- WIDGETS MANAGEMENT START 
    
    widget_store_name: str = ""
    widgets_store: list[widgetStore] = load_json("FlexDash/FDwidgetsV1.json")
    widgets_storev2: list[widgetStore] = load_json("FlexDash/FDwidgetsV2.json")
    
    @rx.event
    def set_widget_store_name(self, value=""):
        self.widget_store_name = value

    @rx.event
    async def add_widget(self, name):
        for widget in self.widgets_store + self.widgets_storev2:
            if name == widget["designed_type"]:
                if widget["available"]:

                    widget_id = str(uuid.uuid4())
                    new_widget = copy.deepcopy(widget)
                    self.widgets.append({
                        "id":  widget_id,
                        "name": new_widget["designed_name"],
                        "type": new_widget["designed_type"],
                        "data00": new_widget["designed_data00"],
                        "data01": new_widget["designed_data01"],
                        "data02": new_widget["designed_data02"],
                        "data03": new_widget["designed_data03"],
                        "length" : 1
                    })
                    if "v1" in new_widget["designed_type"]:
                        v1 = await self.get_state(WidgetsV1)
                        yield type(v1).update_widget(widget_id)
                    if "v2" in new_widget["designed_type"]:
                        if new_widget["designed_type"] == "bookmarks_v2":
                            for widget in self.widgets:
                                if widget["id"] == widget_id:
                                    for _ in range(4):
                                        widget["data00"].append({
                                            "link": "https://example.com",
                                            "uuid": str(uuid.uuid4()),
                                        })
                        v2 = await self.get_state(WidgetsV2)
                        yield type(v2).update_widget(widget_id)
                    yield type(self).sync_up_cloud
                    yield rx.toast.success(f"New widget added: {name}")

                else:
                    yield rx.toast.warning(f"This widget is currently disabled.")
        yield type(self).sync_up_cloud

    @rx.event
    async def add_widget_from_link(self):
        name = self.router.url.query_parameters.get("name", "")
        print(f"Widget name: {name}")
        yield rx.redirect("/home")
        auth = await self.get_state(Auth)
        if auth.logged_username:
            yield type(self).add_widget(name)

    @rx.event
    def delete_widget(self, widget_id):
        for widget in self.widgets:
            if widget["id"] == widget_id:
                self.widgets.remove(widget)
        yield type(self).sync_up_cloud

    @rx.event
    def delete_all_widget(self):
        self.widgets = []
        yield type(self).sync_up_cloud

    @rx.event
    async def update_all_widget(self):
        for widget in self.widgets:
            if 'v1' in widget["type"]:
                v1 = await self.get_state(WidgetsV1)
                yield type(v1).update_widget(widget["id"])

            if 'v2' in widget["type"]:
                v2 = await self.get_state(WidgetsV2)
                yield type(v2).update_widget(widget["id"])
        

    @rx.event
    async def update_widget_type(self, t: str):
        for widget in self.widgets:
            if widget["type"] == t:
                if 'v1' in widget["type"]:
                    v1 = await self.get_state(WidgetsV1)
                    yield type(v1).update_widget(widget["id"])

                if 'v2' in widget["type"]:
                    v2 = await self.get_state(WidgetsV2)
                    yield type(v2).update_widget(widget["id"])

    # ---- All widget management.
class WidgetsV1(Dashboard):
    @rx.event
    async def update_widget(self, widget_id):
        for widget in self.widgets:
            if widget["id"] != widget_id:
                continue
            if 'v1' not in widget["type"]:
                continue # WRONG VERSION

            match widget["type"].lower():
                case "crypto_v1":
                    widget["data00"] = crypto_get_price(
                        symbol= widget["name"],
                        window= widget["data01"]
                    )
                    widget["data03"] = float(-round(((float(widget["data00"][0]["price"]) - float(widget["data00"][-1]["price"])) / float(widget["data00"][0]["price"])) * 100, 2))
                case "weather_v1":
                    name, data = weather_get_data(widget["name"])
                    if name:
                        widget["data00"] = data
                case "worldclock_v1":
                    widget["data00"] = worldclock_get_time(
                        widget["data00"][0]["timezone"].replace(", ", "").replace(" ", "_")
                    )
                case "terracd_v1":
                    widget["data00"][0]["time"] = terracd_get_countdown()
                case "pomodoro_v1":
                    if widget["data00"][0]["started"].lower() == "true":
                        sec = round(float(widget["data00"][0]["sec_left"])) - 1
                        widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["sec_left"]) - 1)
                        if sec == 0:
                            widget["data00"][0]["timing"] ="00:00"
                            intervals = int(widget["data00"][0]["intervals"])
                            mode = widget["data00"][0]["mode"]
                            if mode == "pomodoro":
                                if intervals >= 4:
                                    widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["long"])*60)
                                    widget["data00"][0]["mode"] = "long"
                                else:
                                    widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["short"])*60)
                                    widget["data00"][0]["intervals"] = str(intervals +1)
                                    widget["data00"][0]["mode"] = "short"
                            elif mode == "short":
                                widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["pomodoro"])*60)
                                widget["data00"][0]["mode"] = "pomodoro"

                            elif mode == "long":
                                widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["pomodoro"])*60)
                                widget["data00"][0]["intervals"] = "1"
                                widget["data00"][0]["mode"] = "pomodoro"
                        else:
                            minutes = round((sec % 3600) // 60)
                            seconds = round(sec % 60)
                            if len(str(minutes)) == 1:
                                minutes = f"0{minutes}"
                            if len(str(seconds)) == 1:
                                seconds = f"0{seconds}"
                            widget["data00"][0]["timing"] = f"{minutes}:{seconds}"
        yield type(self).sync_up_cloud

    widget_name: str = ""
    @rx.event
    def edit_widget_name(self, value: str, widget_id=""):
        self.widget_name = value
        for widget in self.widgets:
            if widget["id"] == widget_id:
                if widget["type"] == "weather_v1":
                    widget["data01"] = weather_get_name(value)

                if widget["type"] == "worldclock_v1":
                    widget["data01"] = worldclock_get_timezone(value).replace("_", " ")
        yield type(self).sync_up_cloud

    @rx.event
    def save_edit_widget(self, widget_id: str, val={}):
        for widget in self.widgets:
            if widget["id"] == widget_id:
                if widget["type"] == "crypto_v1":
                    if not isinstance(val, dict):
                        widget["data01"] = val
                    elif self.widget_name:
                        widget["name"] = self.widget_name
                        
                if widget["type"] == "weather_v1":
                    widget["name"] = widget["data01"]

                if widget["type"] == "worldclock_v1":
                    widget["name"] = widget["data01"].split("/")[1]
                    widget["data00"] = worldclock_get_time(widget["data01"].replace(" ", "/")) 

                self.widget_name = ""
                yield type(self).update_widget(widget_id)
        yield type(self).sync_up_cloud
                
    # POMODORO SPECIFIC
    pomodoro, short, long = "", "", ""

    @rx.event
    def edit_pomodoro(self, value): self.pomodoro = value
    @rx.event
    def edit_short(self, value): self.short = value
    @rx.event
    def edit_long(self, value): self.long = value

    @rx.event
    def save_edit_pomodoro(self, widget_id):
        
        for widget in self.widgets:
            if widget["id"] == widget_id:
                widget["data00"][0]["pomodoro"], widget["data00"][0]["short"], widget["data00"][0]["long"] = self.pomodoro, self.short, self.long
                print(widget)
                self.pomodoro, self.short, self.long = "25", "5", "15"
                yield type(self).command_pomodoro(widget_id, "reset")
        yield type(self).sync_up_cloud

    @rx.event
    def command_pomodoro(self, widget_id, command):
        
        for widget in self.widgets:
            if widget["id"] == widget_id:
                if command == "start":
                    widget["data00"][0]["started"] = "true"
                    if not float(widget["data00"][0]["sec_left"]) < float(widget["data00"][0]["pomodoro"])*60: # If below than settings, means it is going
                        widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["pomodoro"])*60)
                        widget["data00"][0]["mode"] = "pomodoro"
                        widget["data00"][0]["intervals"] = "1"
                elif command == "stop":
                    widget["data00"][0]["started"] = "false"
                elif command == "reset":
                    widget["data00"][0]["sec_left"] = str(float(widget["data00"][0]["pomodoro"])*60)
                    widget["data00"][0]["started"] = "false"
                    widget["data00"][0]["mode"] = "pomodoro"
                    widget["data00"][0]["intervals"] = "1"
                    sec = float(widget["data00"][0]["sec_left"])
                    minutes = round(( sec % 3600) // 60)
                    seconds = round(sec % 60)
                    if len(str(minutes)) == 1:
                        minutes = f"0{minutes}"
                    if len(str(seconds)) == 1:
                        seconds = f"0{seconds}"
                    widget["data00"][0]["timing"] = f"{minutes}:{seconds}"
        print(f"After command : {self.widgets}")
        yield type(self).sync_up_cloud
    # QUICKNOTES SPECIFIC
    notes: str = ""

    @rx.event
    def save_notes(self, widget_id: str, new_text: str):
        
        for widget in self.widgets:
            if widget["id"] == widget_id:
                widget["data00"][0]["text"] = new_text
        yield type(self).sync_up_cloud
                
class WidgetsV2(Dashboard): 

    @rx.event
    async def update_widget(self, widget_id: str):
        for widget in self.widgets:
            if widget["id"] != widget_id:
                continue
            if 'v2' not in widget["type"]:
                continue
            
            match widget["type"].lower():
                case "crypto_v2":
                    widget["data00"] = crypto_get_price(
                        symbol= widget["data01"],
                        window=widget["data02"]
                    )
                    widget["data03"] = float(-round(((float(widget["data00"][0]["price"]) - float(widget["data00"][-1]["price"])) / float(widget["data00"][0]["price"])) * 100, 2))
                    yield type(self).sync_up_cloud
                case "terracd_v2":
                    widget["data00"][0]["diff"] = terracd_get_countdown(False) 
                
                case "weather_v2":
                    widget["data00"] = widget["data00"][:1] # Slice to 3
                    widget["data00"].extend(cast(list, weather_v2_data(widget["data00"][0]["location"], widget["data00"][0]["timezone"])))
                    yield type(self).sync_up_cloud

                case "worldclock_v2":
                    x = worldclock_get_time(widget["data00"][0]["timezone"])

                    result = x[0]["time"].split(":")
                    hour, minute, second = float(result[0]), float(result[1]), float(result[2])
                    widget["data00"][1]["h"] = str(round(float(((hour % 12) + minute / 60 + second / 3600) * 30), 2))
                    widget["data00"][1]["m"] = str(round(minute * 6  + second / 60, 2))
                    widget["data00"][1]["s"] = str(round(second * 6, 2))
                    
                    widget["data00"][1]["info_time"] = x[0]["time"]
                    widget["data00"][1]["info_date"] = x[0]["date"].replace("-", "/")

                case "countdown_v2": 
                    target = widget["data00"][0]["target"]
                    name = widget["data00"][0]["name"]
                    widget["data00"] = countdown_v2(target, name)

                case "quote_v2":
                    widget["data00"] = get_daily_quote()
                    yield type(self).sync_up_cloud
# BUG FIXED: SYNCINGG every second.

    # Widget Global Editing
    wn: str = ""
    @rx.event
    def set_wn(self, value):
        self.wn = value

    @rx.event
    def apply_wn(self, id):
        for widget in self.widgets:
            if widget["id"] == id:
                if self.wn:
                    widget["name"] = self.wn
                    yield rx.toast.success("Name Changed")
                    yield type(self).clear_wn
    @rx.event
    def clear_wn(self):
        self.wn = ""

    @rx.event
    def set_length(self, id, value):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["length"] = int(value)

    # Crypto SPECIFIC
    currency: str = ""
    @rx.event
    def set_currency(self, value):
        self.currency = value

    @rx.event
    def apply_c(self, id):
        
        for widget in self.widgets:
            if widget["id"] == id:
                if self.currency:
                    widget["data01"] = self.currency

                if self.wn:
                    widget["name"] = self.wn
                self.currency, self.wn = "", ""
        yield rx.toast.success("Settings saved !")
        yield type(self).sync_up_cloud

    @rx.event
    def set_cinterval(self, id, val):
        for widget in self.widgets:
            if widget["id"] == id:
                if isinstance(val, str):
                    widget["data02"] = val
                    yield type(self).update_widget(id)
    # Checklist SPECIFIC
    task: str = ""
    @rx.event
    def set_task(self, value):
        self.task = value 

    @rx.event 
    def add_tasks(self, widget_id):
        
        for widget in self.widgets:
            if widget["id"] == widget_id:
                if self.task == "":
                    return rx.toast.warning("Tasks cannot be blank")
                widget["data00"].insert(0,{
                    "tasks": self.task,
                    "status": "incomplete",
                    "wid" : widget_id,
                    "uid" : str(uuid.uuid4())
                })  
                self.task = ""
        yield type(self).sync_up_cloud

    @rx.event
    def delete_tasks(self, uid, widget_id):
        
        for widget in self.widgets:
            if widget["id"] == widget_id:
                widget["data00"] = [task for task in widget["data00"] if task["uid"] != uid] # New technic learned from stackoverflow: one for loop
        yield type(self).sync_up_cloud
    
    @rx.event
    def mark_tasks(self, uid, wid):
        
        for widget in self.widgets:
            if widget["id"] == wid:
                for task in widget["data00"]:
                    if task["uid"] == uid:
                        if task["status"] == "completed":
                            task["status"] = "incomplete"
                        elif task["status"] == "incomplete":
                            task["status"] = "completed"
        yield type(self).sync_up_cloud

    # Kanban Specific
    ktask: str = ""
    def e_ktask(self, value):
        self.ktask = value

    def c_ktask(self):
        self.ktask = ""

    def a_ktask(self, section, id):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"].append({
                    "task" : self.ktask,
                    "section" : section,
                    "id" : id,
                    "uuid" : str(uuid.uuid4())
                })
                yield type(self).c_ktask
        yield type(self).sync_up_cloud

    k_hover = ""
    def s_hover(self, uuid = ""):
        self.k_hover = uuid

    def move_ktask(self, dest, uuid, id):
        for widget in self.widgets:
            if widget["id"] == id:
                for data in widget["data00"]:
                    if data["uuid"] == uuid:
                        data["section"] = dest
                        self.k_hover = ""
                        break
        yield type(self).sync_up_cloud

    def delete_ktask(self, uuid, id):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"] = [
                    data for data in widget["data00"] if data["uuid"] != uuid
                ]
                break
        yield type(self).sync_up_cloud

    weather_suggestion = ""
    
    def query_suggestions_weather(self, value, id):
        self.weather_suggestion = value
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"][0]["suggested_location"] = weather_v2_suggestions(self.weather_suggestion)

    def clear_suggestions(self):
        self.weather_suggestion = ""

    def save_weather(self, id: str ):
        for widget in self.widgets:
            if widget["id"] == id:
                if self.weather_suggestion: 
                    widget["data00"][0]["location"] = str(widget["data00"][0]["suggested_location"].split("_")[0])
                    widget["data00"][0]["suggested_location"] = ""
                    yield type(self).clear_suggestions
                    yield type(self).update_widget(id)


    pending_widget_id: str = ""

    def detect_timezone(self, widget_id):
        self.pending_widget_id = widget_id
        return rx.call_script(
            "new Date().getTimezoneOffset()",
            callback=WidgetsV2.apply_detected_timezone,
        )

    def apply_detected_timezone(self, js_minutes: int):
        for widget in self.widgets:
            if widget["id"] == self.pending_widget_id:
                total_mins = -js_minutes  # -(-480) = 480
                sign = "+" if total_mins >= 0 else "-"
                formatted = f"{sign}{abs(total_mins) // 60:02d}:{abs(total_mins) % 60:02d}"
                widget["data00"][0]["timezone"] = formatted

    @rx.event
    def toggle_weather(self, val, id):
        for widget in self.widgets:
            if widget["id"] == id:
                print(val)
                widget["data00"][0]["show_country"] = str(val)
                yield type(self).sync_up_cloud

                    
    # CLOCK SPECIFIC
    clock_suggestion = ""
    def query_suggestions_clock(self, value, id):
        self.clock_suggestion = value
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"][0]["suggested_timezones"] = clock_v2_suggestions(self.clock_suggestion)

    @rx.event
    def save_clock(self, id):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"][0]["timezone"] = self.clock_suggestion
                yield type(self).clear_clock_sugg

    @rx.event
    def clear_clock_sugg(self):
        self.clock_suggestion = ""

    @rx.event
    def toggle_clock(self, val, id):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"][0]["show_continents"] = str(val)
                yield type(self).sync_up_cloud

    @rx.event
    def change_nols(self, val, id):
        for widget in self.widgets:
            if widget["id"] == id:
                widget["data00"][0]["nols"] = val
                raw_nols = widget["data00"][0].get("nols", 0)
                try:
                    target = max(0, int(raw_nols))
                except (TypeError, ValueError):
                    target = 0
                
                while len(widget["data00"]) - 1 < target:
                    widget["data00"].append({
                        "link": "https://example.com",
                        "uuid": str(uuid.uuid4()),
                    })
                
                while len(widget["data00"]) - 1 > target:
                    widget["data00"].pop()

                widget["data00"][0]["nog"] = ceil(sqrt(len(widget["data00"]) - 1))
                yield type(self).sync_up_cloud
                

    @rx.event
    def edit_link(self, val, id):
        for widget in self.widgets:
            if widget["type"] == "bookmarks_v2":
                for x in widget["data00"][1:]:
                    if x["uuid"] == id:
                        x["link"] = val

    cd_field = ["", "", ""]
    cd_processed = ""
    cd_status = False
    cd_name = ""

    @rx.event
    def edit_name_cd(self, val):
        self.cd_name = val
        
    @rx.event
    def edit_field_cd(self, field_index, val):
        self.cd_field[int(field_index)] = val 
        self.cd_status, self.cd_processed = validate_cd(self.cd_field)
    
        
    @rx.event
    def save_countdown(self, id):
    
        if not self.cd_status:
            yield rx.toast.warning("Invalid date / time / timezone", position = "bottom-center")
        else:
            for widget in self.widgets:
                if widget["id"] == id:

                    widget["data00"][0]["target"] = self.cd_processed
                    if self.cd_name: 
                        widget["data00"][0]["name"] = self.cd_name
                    yield type(self).clear_cd_field
                    yield rx.toast.success("Saved", position = "bottom-center")
                    yield type(self).sync_up_cloud
    @rx.event
    def clear_cd_field(self):
        self.cd_field = ["", "", ""]
        self.cd_processed = ""
        self.cd_status = False
        self.cd_name = ""
                            
starttime = time.time()
class System(rx.State):
    cpu: float = 0
    ram: float = 0
    uptime: float = 0
    formatted_uptime: str = ""

    @rx.event
    async def update_server_status(self):
        self.uptime = time.time() - starttime
        self.cpu = await asyncio.to_thread(psutil.cpu_percent, interval=0.5)
        mem = await asyncio.to_thread(psutil.virtual_memory)
        self.ram = mem.percent
        days, remainder = divmod(self.uptime, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        seconds = round(seconds,1)
        self.formatted_uptime = f"{days}d, {hours}h, {minutes}m, {seconds}s"



class Landing(rx.State):
    on_page = ""

    @rx.event
    async def init(self):
        self.on_page = self.router.url.path.lower()
        setting = await self.get_state(Setting)
        setting.color_name = "gray"
        yield type(self).update_crypto()
        

    # Landing - Try It.
    time = terracd_get_countdown(False).split("|")
    @rx.event
    def update_time(self):
        self.time = terracd_get_countdown(False).split("|")
    
    crypto: widgetData =  {
        "id" : "",
        "name": "BITCOIN BTC",
        "type": "",
        "data00": [],
        "data01": "BTCUSDT",
        "data02": "15m",
        "data03": 0.00,
        "length": 1
    }

    crypto_name, crypto_currency = "", ""
    @rx.event
    def update_crypto(self):
        self.crypto["data00"] = crypto_get_price(
            symbol=self.crypto["data01"],
            window=self.crypto["data02"],
        )
        self.crypto["data03"] = float(-round(((float(self.crypto["data00"][0]["price"]) - float(self.crypto["data00"][-1]["price"])) / float(self.crypto["data00"][0]["price"])) * 100, 2))

    @rx.event
    def set_crypto(self):
        if self.crypto_name:
            self.crypto["name"] = self.crypto_name
        if self.crypto_currency:
            self.crypto["data01"] = self.crypto_currency
            yield type(self).update_crypto
        yield type(self).clear_crypto_fields

    @rx.event
    def edit_crypto_name(self, value):
        self.crypto_name = value

    @rx.event
    def edit_crypto_currency(self, value):
        self.crypto_currency = value

    @rx.event
    def clear_crypto_fields(self):
        self.crypto_name, self.crypto_currency = "", ""


    weather: widgetData= {
        "id" : "",
        "name" : "London",
        "type" : "",
        "data00" : [{'lat': 51.511470794677734, 'lng': -0.1307830810546875, 'relative_humid': 82, 'precip': 0.0, 'wetcode': 'Overcast', 'temp': 5, 'windspd': 13, 'feeltemp': 1, 'useimg': 'weather_icons/cloudy.svg', 'cloudcvr': 100}], # PRECODED PREVENT OVER REQUEST. 
        "data01" : "",
        "data02": "",
        "data03" : 0,
        "mergeable" : []
    } # type: ignore

    weather_name = ""

    @rx.event
    def edit_weather_name(self, value):
        self.weather_name = value
        self.weather["data01"] = weather_get_name(value)

    @rx.event
    def set_weather(self):
        if self.weather_name:
            self.weather["name"] = self.weather_name
            yield type(self).update_weather

    @rx.event
    def update_weather(self):
        name, data = weather_get_data(self.weather["name"])
        print(f"Received {name, data}")
        if name:
            self.weather["data00"] = data
            print(self.weather["data00"])
        else:
            yield rx.toast("Failed to update, city not fond.")
            
