import requests
import json

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput


SERVER_URL = "http://omidjavad.ir/"

USERNAME = "javad"

header = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}


class RelayRow(BoxLayout):

    def __init__(self, relay_number, relay_name, relay_condition, app_ref, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = 60
        self.spacing = 10

        self.app_ref = app_ref

        self.relay_number = relay_number
        self.relay_name = relay_name
        self.relay_condition = relay_condition

        self.status = 0

        self.info_label = Label(
            text=f"{relay_number}. {relay_name}",
            size_hint_x=0.7
        )

        self.button = Button(
            text="OFF",
            background_color=(0.5,0.5,0.5,1),
            size_hint_x=0.3
        )

        self.button.bind(on_press=self.button_pressed)

        self.add_widget(self.info_label)
        self.add_widget(self.button)

    def set_status(self, status):

        self.status = status

        if status == 1:

            self.button.text = "ON"
            self.button.background_color = (0,1,0,1)

        else:

            self.button.text = "OFF"
            self.button.background_color = (0.5,0.5,0.5,1)

    def button_pressed(self, instance):

        if self.status == 0:
            cmd = f"{self.relay_number:02d}_1"
        else:
            cmd = f"{self.relay_number:02d}_0"

        try:

            requests.post(
                SERVER_URL + "set_command.php",
                data={"command": cmd},
                headers=header,
                timeout=5
            )

            self.app_ref.log(f"Command Sent: {cmd}")

            self.app_ref.refresh_status()

        except Exception as e:

            self.app_ref.log(str(e))


class RelayApp(App):

    def build(self):

        self.rows = []

        root = BoxLayout(
            orientation='vertical',
            spacing=10,
            padding=10
        )

        # نوار بالا
        top_bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=60,
            spacing=10
        )

        self.refresh_btn = Button(
            text="Refresh",
            size_hint_x=0.3
        )

        self.refresh_btn.bind(on_press=self.refresh_button)

        self.log_display = TextInput(
            text="Ready...",
            readonly=True,
            multiline=False,
            size_hint_x=0.7
        )

        top_bar.add_widget(self.refresh_btn)
        top_bar.add_widget(self.log_display)

        root.add_widget(top_bar)

        # اسکرول
        scroll = ScrollView()

        self.grid = GridLayout(
            cols=1,
            spacing=10,
            size_hint_y=None
        )

        self.grid.bind(minimum_height=self.grid.setter('height'))

        scroll.add_widget(self.grid)

        root.add_widget(scroll)

        self.load_relays()

        return root

    def log(self, txt):

        self.log_display.text = txt

    def load_relays(self):

        try:

            response = requests.post(
                SERVER_URL + "access.php",
                data={"username": USERNAME},
                headers=header,
                timeout=5
            )

            data = response.json()

            if not data["success"]:

                self.log("Access Error")
                return

            for relay in data["relays"]:

                row = RelayRow(
                    relay["relay_number"],
                    relay["relay_name"],
                    relay["relay_condition"],
                    self
                )

                self.rows.append(row)

                self.grid.add_widget(row)

            self.refresh_status()

        except Exception as e:

            self.log(str(e))

    def refresh_button(self, instance):

        self.refresh_status()

    def refresh_status(self):

        try:

            response = requests.get(
                SERVER_URL + "inquiry.php",
                headers=header,
                timeout=5
            )

            data = response.json()

            leds = data["LEDs"]

            for row in self.rows:

                relay_index = row.relay_number - 1

                row.set_status(leds[relay_index])

            self.log("Status Updated")

        except Exception as e:

            self.log(str(e))


RelayApp().run()
